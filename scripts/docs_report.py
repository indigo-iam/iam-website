"""Report potential documentation gaps. Findings are advisory."""
from collections import Counter
import json
import os
from pathlib import Path
import re
import sys


def report(title, rows, findings):
    lines = [
        f"## {title}", "",
        "| Category | Scanned | Matched | Review |",
        "| --- | ---: | ---: | ---: |",
    ]
    for label, total, issues in rows:
        lines.append(f"| {label} | {total} | {total - issues} | {issues} |")
    if findings:
        lines.extend(["", "First 20 findings (see the log for the full list):", ""])
        lines.extend(f"- `{item}`" for item in findings[:20])
    summary = "\n".join(lines) + "\n"
    if target := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(target, "a", encoding="utf-8") as stream:
            stream.write(summary)
    print(summary)
    for item in findings[20:]:
        print(item)


def examples(pages):
    import yaml

    fence = re.compile(r"^```(json|ya?ml)[ \t]*\n(.*?)^```[ \t]*$", re.M | re.S)
    totals, invalid = Counter(), Counter()
    findings = []
    for path, body in pages.items():
        for match in fence.finditer(body):
            kind = "JSON" if match[1] == "json" else "YAML"
            totals[kind] += 1
            parse = json.loads if kind == "JSON" else yaml.safe_load
            try:
                parse(match[2])
            except (ValueError, yaml.YAMLError):
                invalid[kind] += 1
                line = body.count("\n", 0, match.start()) + 1
                findings.append(f"{path}:{line} Check {kind} example or mark as partial")
    report("Example syntax", [(k, totals[k], invalid[k]) for k in ("JSON", "YAML")],
           findings)


def coverage(repo, docs):
    root = repo / "iam-login-service/src/main"
    variables, routes = set(), set()
    for path in (root / "resources").glob("application*.yml"):
        variables.update(re.findall(r"\$\{(IAM_[A-Z0-9_]+)", path.read_text()))
    # Only literal base paths. Composed paths require manual review.
    for path in (root / "java").rglob("*Controller.java"):
        routes.update(re.findall(r'"(/(?:iam|scim|api|registration)/[\w/-]+)"',
                                 path.read_text()))
    if not variables or not routes:
        raise SystemExit(f"Empty IAM inventory. Check the source layout under {root}")
    mentioned = set(re.findall(r"\bIAM_[A-Z0-9_]+\b", docs))
    rows, findings = [], []
    for label, values, missing in (
        ("Environment variables", variables, variables - mentioned),
        ("Literal route candidates", routes, {v for v in routes if v not in docs}),
    ):
        rows.append((label, len(values), len(missing)))
        findings.extend(sorted(missing))
    report("IAM source comparison (text matches only)", rows, findings)


if __name__ == "__main__":
    pages = {p: p.read_text() for p in sorted(Path("content/en/docs").rglob("*.md"))}
    if not pages:
        raise SystemExit("No Markdown pages found under content/en/docs")
    if len(sys.argv) > 1:
        coverage(Path(sys.argv[1]), "\n".join(pages.values()))
    else:
        examples(pages)
