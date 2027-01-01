# Rules for agents

## Privacy: check before every commit and push

This repository is public. Anything pushed can be copied forever, even if it is deleted later.

1. Never commit personal or sensitive data: real email addresses, phone numbers, addresses, account names, personal folder paths, details of the owner's private life, passwords, tokens or keys.
2. Before every commit, read the full staged diff yourself. The script cannot recognize personal details written in plain words.
3. Run `python tools/validate/privacy.py` before every push. Do not push if it reports a problem.
4. Keep the Git hooks on with `git config core.hooksPath tools/githooks`. Never use `--no-verify`.
5. Commit with a GitHub noreply address.
6. If you are unsure whether something is private, leave it out and ask the owner.

Details are in section 11 of the [production standards](docs/production-standards.md).

## Reviews: open the screenshots

When work needs the owner's review, save the screenshots in one folder under `renders/` and open that folder on the owner's screen, for example:

```sh
explorer.exe "renders\home-furniture"
```

Open it once, when the work is ready, just before asking for the review. `explorer.exe` returns exit code 1 even when it works.
