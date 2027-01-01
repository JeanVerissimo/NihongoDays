"""Stop personal or sensitive data from entering Git. See docs/production-standards.md, section 11.

Usage:
  python tools/validate/privacy.py               all commits on this branch, plus staged files
  python tools/validate/privacy.py commit        staged files and the commit identity (pre-commit hook)
  python tools/validate/privacy.py message FILE  a commit message (commit-msg hook)
  python tools/validate/privacy.py push REMOTE   everything about to be pushed (pre-push hook)
Exit code 1 means something was found. Found values are never printed.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

EMAIL = re.compile(r"[\w.+-]+@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}")
SAFE_EMAIL = re.compile(
    r".+@users\.noreply\.github\.com|noreply@(?:github|anthropic)\.com|git@github\.com|.+@example\.(?:com|org)", re.I)
PATTERNS = {
    "personal folder path": re.compile(
        r"(?<![\w.])(?:[A-Za-z]:|/[a-z])?[\\/]+Users[\\/]+\w|(?<![\w.])/home/\w", re.I),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY"),
    "access token": re.compile(
        r"\b(?:gh[opsur]_\w{20,}|github_pat_\w{20,}|glpat-[\w-]{20,}|sk-[\w-]{20,}|AKIA[0-9A-Z]{16}"
        r"|AIza[\w-]{30,}|xox[abprs]-[\w-]{10,}|eyJ[\w-]{10,}\.eyJ[\w-]{10,})"),
    "password or key value": re.compile(
        r"(?:password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token)[\"']?\s*[:=]\s*[\"'][^\"'\s]{6,}[\"']"
        r"|^\s*\w*(?:password|secret|api_?key|token)\w*\s*[:=][ \t]*[^\s\"'({\[]{8,}\s*$", re.I),
    "Unity account ID": re.compile(r"\b(?:cloudProjectId|organizationId):[ \t]*[^\s\"']"),
}
SECRET_FILE = re.compile(
    r"(?:^|/)(?:\.env(?:\..*)?|id_(?:rsa|ed25519|ecdsa)|credentials[^/]*\.json|[^/]+\.(?:pem|key|pfx|p12|jks|keystore|ulf))$",
    re.I)


def git(*args: str, ok_codes: tuple[int, ...] = (0,), data: bytes | None = None) -> bytes:
    result = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, input=data)
    if result.returncode not in ok_codes:
        raise RuntimeError(f"git {args[0]} failed: {result.stderr.decode(errors='replace').strip()}")
    return result.stdout


def private_terms() -> list[str]:
    """Words that only this computer knows: privacy.term settings and the owner's normal Git email."""
    terms = git("config", "--get-all", "privacy.term", ok_codes=(0, 1)).decode("utf-8").splitlines()
    email = git("config", "--global", "--get", "user.email", ok_codes=(0, 1)).decode("utf-8").strip()
    if email and not SAFE_EMAIL.fullmatch(email):
        terms += [email, email.split("@")[0]]
    return [term.strip().lower() for term in terms if len(term.strip()) >= 4]


def scan_text(where: str, text: str, terms: list[str]) -> list[str]:
    errors = []
    for number, line in enumerate(text.splitlines(), 1):
        found = [kind for kind, pattern in PATTERNS.items() if pattern.search(line)]
        if any(not SAFE_EMAIL.fullmatch(email) for email in EMAIL.findall(line)):
            found.append("email address")
        if any(term in line.lower() for term in terms):
            found.append("private term")
        errors += [f"{where}:{number}: {kind}" for kind in found]
    return errors


def scan_file(path: str, content: bytes, terms: list[str]) -> list[str]:
    errors = [f"{path}: file type that usually holds secrets"] if SECRET_FILE.search(path) else []
    errors += [f"file name {error}" for error in scan_text(path, path, terms)]
    if b"\0" in content:
        return errors + [f"{path}: binary file, cannot be checked"]
    return errors + scan_text(path, content.decode("utf-8", errors="replace"), terms)


def scan_blobs(blobs: set[tuple[str, str]], terms: list[str]) -> list[str]:
    """blobs holds (object id, path) pairs."""
    ordered = sorted(blobs, key=lambda blob: blob[1])
    output = git("cat-file", "--batch", data="".join(f"{sha}\n" for sha, _ in ordered).encode())
    errors, position = [], 0
    for _, path in ordered:
        end = output.index(b"\n", position)
        size = int(output[position:end].split()[2])
        errors += scan_file(path, output[end + 1:end + 1 + size], terms)
        position = end + 1 + size + 1
    return errors


def scan_staged(terms: list[str]) -> list[str]:
    blobs = set()
    for entry in git("ls-files", "-s", "-z").decode("utf-8").split("\0"):
        if entry:
            info, path = entry.split("\t", 1)
            blobs.add((info.split()[1], path))
    return scan_blobs(blobs, terms)


def scan_commits(revisions: list[str], terms: list[str]) -> list[str]:
    """Names, emails, messages and every file version in the given commits."""
    errors, blobs = [], set()
    for commit in git("rev-list", *revisions, "--").decode().split():
        details = git("show", "-s", "--format=%an <%ae>%n%cn <%ce>%n%B", commit).decode("utf-8", errors="replace")
        errors += scan_text(f"commit {commit[:8]}", details, terms)
        changes = git("diff-tree", "-r", "-m", "--root", "--no-commit-id", "--no-renames", "-z", commit)
        fields = changes.decode("utf-8", errors="replace").split("\0")
        for info, path in zip(fields[::2], fields[1::2]):
            _, mode, _, sha, _ = info.split()
            if mode not in ("000000", "160000"):  # Deleted files and submodules have no content here.
                blobs.add((sha, path))
    return errors + scan_blobs(blobs, terms)


def scan_push(remote: str, lines: list[str], terms: list[str]) -> list[str]:
    """lines come from Git: <local ref> <local id> <remote ref> <remote id>."""
    errors = []
    for line in lines:
        _, local, target, _ = line.split()
        if set(local) == {"0"}:
            continue  # Deleting a remote branch sends no content.
        errors += scan_text(f"ref {target}", target, terms)
        if git("cat-file", "-t", local).strip() == b"tag":
            errors += scan_text(f"tag {target}", git("cat-file", "tag", local).decode("utf-8", "replace"), terms)
        errors += scan_commits([local, "--not", f"--remotes={remote}"], terms)
    return errors


def main(argv: list[str]) -> int:
    terms = private_terms()
    match argv:
        case []:
            errors = scan_commits(["HEAD"], terms) + scan_staged(terms)
        case ["commit"]:
            identity = git("var", "GIT_AUTHOR_IDENT") + git("var", "GIT_COMMITTER_IDENT")
            errors = scan_text("commit identity", identity.decode("utf-8"), terms) + scan_staged(terms)
        case ["message", file]:
            errors = scan_text("commit message", Path(file).read_text(encoding="utf-8", errors="replace"), terms)
        case ["push", remote]:
            errors = scan_push(remote, sys.stdin.read().splitlines(), terms)
        case _:
            print(__doc__)
            return 2
    errors = list(dict.fromkeys(errors))
    for error in errors:
        print(f"PRIVACY {error}", file=sys.stderr)
    print(f"privacy: {len(errors)} problem(s)", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
