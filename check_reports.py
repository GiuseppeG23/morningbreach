"""Check every report, then rebuild reports/index.json (newest first).

Run this before publishing. If any report breaks a rule, it prints the problem,
leaves the index unchanged and exits with an error, so nothing should be published.
"""

import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

REPORTS = Path(__file__).resolve().parent / "reports"
STATUSES = {"Confirmed", "Reported"}  # attacker-only claims are never published
REPORT_FIELDS = {"date", "notice", "top", "organizations", "software", "actions", "source_check"}
STORY_FIELDS = {"title", "status", "update", "summary", "source", "url"}
MAX_STORIES = 8


def text_problem(value, limit):
    if not isinstance(value, str) or not value.strip():
        return "must be non-empty text"
    if len(value) > limit:
        return f"is longer than {limit} characters"
    return None


def is_https_link(value):
    if not isinstance(value, str):
        return False
    try:
        parts = urlsplit(value)
    except ValueError:
        return False
    return parts.scheme == "https" and bool(parts.hostname)


def check_story(story, where):
    if not isinstance(story, dict) or set(story) != STORY_FIELDS:
        return [f"{where}: needs exactly these fields: {sorted(STORY_FIELDS)}"]
    problems = []
    for field, limit in (("title", 120), ("summary", 600), ("source", 60)):
        problem = text_problem(story[field], limit)
        if problem:
            problems.append(f"{where}: {field} {problem}")
    if not isinstance(story["status"], str) or story["status"] not in STATUSES:
        problems.append(f"{where}: status must be one of {sorted(STATUSES)}")
    if not isinstance(story["update"], bool):
        problems.append(f"{where}: update must be true or false")
    if not is_https_link(story["url"]):
        problems.append(f"{where}: url must be a full https link")
    return problems


def check_report(path):
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        return [f"not valid JSON: {error}"]
    if not isinstance(report, dict) or set(report) != REPORT_FIELDS:
        return [f"needs exactly these fields: {sorted(REPORT_FIELDS)}"]

    problems = []
    if report["date"] != path.stem:
        problems.append("date doesn't match the file name")
    if not isinstance(report["notice"], str) or len(report["notice"]) > 400:
        problems.append("notice must be text of at most 400 characters")
    if report["top"] is None:
        if not report["notice"]:
            problems.append("a report without a top story needs a notice")
    else:
        problems += check_story(report["top"], "top")

    count = 0 if report["top"] is None else 1
    for section in ("organizations", "software"):
        if not isinstance(report[section], list):
            problems.append(f"{section} must be a list")
            continue
        count += len(report[section])
        for number, story in enumerate(report[section], 1):
            problems += check_story(story, f"{section} {number}")
    if count > MAX_STORIES:
        problems.append(f"has {count} stories; the limit is {MAX_STORIES}")

    if not isinstance(report["actions"], list):
        problems.append("actions must be a list")
    else:
        for number, action in enumerate(report["actions"], 1):
            if not isinstance(action, dict) or set(action) != {"who", "what"}:
                problems.append(f"actions {number}: needs exactly who and what")
                continue
            for field in ("who", "what"):
                problem = text_problem(action[field], 300)
                if problem:
                    problems.append(f"actions {number}: {field} {problem}")

    problem = text_problem(report["source_check"], 400)
    if problem:
        problems.append(f"source_check {problem}")
    return problems


def main():
    dates, failed = [], False
    for path in sorted(REPORTS.glob("*.json"), reverse=True):
        if path.name == "index.json":
            continue
        try:
            valid_name = re.fullmatch(r"\d{4}-\d{2}-\d{2}", path.stem) and date.fromisoformat(path.stem)
        except ValueError:
            valid_name = False
        problems = check_report(path) if valid_name else ["file name must be a real date, like 2026-12-16.json"]
        for problem in problems:
            print(f"{path.name}: {problem}")
        failed = failed or bool(problems)
        dates.append(path.stem)

    if failed or not dates:
        print("Not ready to publish. The index was not changed.")
        return 1
    (REPORTS / "index.json").write_text(json.dumps(dates, indent=2) + "\n", encoding="utf-8")
    print(f"OK: {len(dates)} report(s) checked, index rebuilt.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
