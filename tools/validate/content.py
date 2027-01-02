"""Checks the texts and conversations of the game without Unity.

Usage: python tools/validate/content.py
"""
import json
import re
import sys
from pathlib import Path

CONTENT = Path(__file__).parents[2] / "unity/AssetLab/Assets/Game/Resources/Content"
FACES = {"neutral", "happy", "relaxed", "surprised", "sad", "angry"}
GENDERS = {"girl", "boy", "neutral"}
PLACEHOLDER = re.compile(r"\{\w+\}")


def unique(pairs: list[tuple]) -> dict:
    keys = [key for key, _ in pairs]
    doubles = {key for key in keys if keys.count(key) > 1}
    if doubles:
        raise ValueError(f"used twice: {', '.join(sorted(doubles))}")
    return dict(pairs)


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def merge(folder: Path, errors: list[str]) -> dict:
    """All entries of the files in a folder. An ID may appear only once in all of them."""
    entries = {}
    for path in sorted(folder.glob("*.json")):
        for key, value in read(path).items():
            if key in entries:
                errors.append(f"{path.name}: {key} also exists in another file")
            entries[key] = value
    return entries


def versions(text) -> list[str]:
    return list(text.values()) if isinstance(text, dict) else [text]


def check_language(name: str, texts: dict, english: dict) -> list[str]:
    errors = [f"{name}: {key} is missing" for key in english.keys() - texts.keys()]
    errors += [f"{name}: {key} does not exist in English" for key in texts.keys() - english.keys()]
    for key, text in texts.items():
        if isinstance(text, dict) and ("neutral" not in text or text.keys() - GENDERS):
            errors.append(f"{name}: {key} needs a neutral version, and only girl and boy beside it")
        if any(not isinstance(version, str) or not version.strip() for version in versions(text)):
            errors.append(f"{name}: {key} is empty")
        elif key in english:
            wanted = set(PLACEHOLDER.findall(versions(english[key])[0]))
            if any(set(PLACEHOLDER.findall(version)) != wanted for version in versions(text)):
                errors.append(f"{name}: {key} needs the same {{names}} as the English text")
    return sorted(errors)


def check_line(step: dict, people: dict, japanese: dict, english: dict) -> list[str]:
    line, person = step["line"], people.get(step.get("who"))
    errors = []
    if line not in japanese:
        errors.append(f"{line} has no Japanese text")
    elif (step.get("kind") == "learning") != ("romaji" in japanese[line]):
        errors.append(f"{line}: learning lines have romaji, explanations have none")
    if line not in english:
        errors.append(f"{line} has no English text")
    if step.get("kind") not in ("learning", "explanation"):
        errors.append(f"{line} has the unknown kind {step.get('kind')}")
    if step.get("face", "neutral") not in FACES:
        errors.append(f"{line} has the unknown face {step['face']}")
    if person is None:
        errors.append(f"{line} is said by the unknown person {step.get('who')}")
    elif step.get("move") and step["move"] not in person["moves"]:
        errors.append(f"{line}: {step['who']} has no movement {step['move']}")
    return errors


def check_question(step: dict, expressions: dict, english: dict) -> list[str]:
    answers = step.get("answers", [])
    errors = []
    if not 1 <= len(answers) <= 4 or len(set(answers)) != len(answers):
        errors.append("a question has one to four different answers")
    if step.get("right") not in answers:
        errors.append(f"{step.get('right')} is not one of the answers")
    errors += [f"{answer} is not an expression" for answer in answers if answer not in expressions]
    if step.get("situation") and step["situation"] not in english:
        errors.append(f"{step['situation']} has no English text")
    return errors


def check_day(day: dict, people: dict, places: dict, expressions: dict, japanese: dict, english: dict) -> list[str]:
    errors, used = [], []
    for spot in day["people"]:
        if spot["who"] not in people:
            errors.append(f"unknown person {spot['who']}")
        if spot["place"] not in places:
            errors.append(f"unknown place {spot['place']}")
        if spot["conversation"] not in day["conversations"]:
            errors.append(f"{spot['who']} needs the missing conversation {spot['conversation']}")
    for goal in day.get("goals", []):
        if goal["goal"] not in english:
            errors.append(f"{goal['goal']} has no English text")
        if goal["place"] not in places:
            errors.append(f"{goal['goal']} needs the unknown place {goal['place']}")
        if "talk" in goal and not any(spot["conversation"] == goal["talk"] and spot["place"] == goal["place"] for spot in day["people"]):
            errors.append(f"{goal['goal']}: nobody in {goal['place']} has the conversation {goal['talk']}")
    for name, steps in day["conversations"].items():
        if not steps or "line" not in steps[0]:
            errors.append(f"{name} must start with a line")
        for step in steps:
            if "line" in step:
                used.append(step["line"])
                found = check_line(step, people, japanese, english)
            else:
                found = check_question(step, expressions, english)
            errors += [f"{name}: {error}" for error in found]
    errors += [f"{line} is used twice" for line in sorted({line for line in used if used.count(line) > 1})]
    errors += [f"{line} is never used" for line in sorted(japanese.keys() - expressions.keys() - set(used))]
    return errors


def check_content(root: Path) -> list[str]:
    errors = []
    people, places = read(root / "people.json"), read(root / "places.json")["places"]
    expressions = read(root / "japanese/expressions.json")
    japanese = merge(root / "japanese", errors)
    english = merge(root / "languages/en", errors)

    for name in read(root / "languages/languages.json"):
        errors += check_language(name, merge(root / "languages" / name, errors) if name != "en" else english, english)
    for entry in expressions:
        errors += [f"{entry} has no English {kind}" for kind in ("expression", "hint") if f"{kind}.{entry}" not in english]
    errors += [f"{person} has no English name" for person in people if f"person.{person}" not in english]
    days = [read(path) for path in sorted((root / "days").glob("*.json"))]
    together = {"people": sum((day["people"] for day in days), []), "goals": sum((day.get("goals", []) for day in days), []), "conversations": {}}
    for day in days:
        for name in day["conversations"].keys() & together["conversations"].keys():
            errors.append(f"the conversation {name} exists twice")
        together["conversations"] |= day["conversations"]
    return errors + check_day(together, people, places, expressions, japanese, english)


def main() -> int:
    if not CONTENT.exists():
        print("content: this repository has no game content")
        return 0
    try:
        errors = check_content(CONTENT)
    except (OSError, ValueError, KeyError) as error:
        errors = [f"unreadable: {error}"]
    for error in errors:
        print(error)
    print(f"content: {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
