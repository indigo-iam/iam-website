"""Report documentation gaps without treating illustrative snippets as failures."""
import json
from pathlib import Path
import re
import sys

import yaml


def examples(pages):
    fence = re.compile(r"^```(json|ya?ml)[ \t]*\n(.*?)^```[ \t]*$", re.M | re.S)
    for path, body in pages.items():
        for match in fence.finditer(body):
            parse = json.loads if match[1] == "json" else yaml.safe_load
            try:
                parse(match[2])
            except (ValueError, yaml.YAMLError):
                line = body.count("\n", 0, match.start()) + 1
                print(f"{path}:{line} Check {match[1]} example or mark as partial")


def coverage(repo, docs):
    root = repo / "iam-login-service/src/main"
    if not root.is_dir():
        raise SystemExit(f"Missing IAM source directory: {root}")
    variables, routes = set(), set()
    for path in (root / "resources").glob("application*.yml"):
        variables.update(re.findall(r"\$\{(IAM_[A-Z0-9_]+)", path.read_text()))
    # Only literal base paths. Composed paths require manual review.
    for path in (root / "java").rglob("*Controller.java"):
        body = path.read_text()
        routes.update(re.findall(r'"(/(?:iam|scim|api|registration)/[\w/-]+)"', body))
    for label, values in (("Variable", variables), ("Route", routes)):
        print(f"{label} candidates scanned: {len(values)}")
        for value in sorted(values):
            if value not in docs:
                print(f"{label} missing from reference text: {value}")


if __name__ == "__main__":
    pages = {p: p.read_text() for p in Path("content/en/docs").rglob("*.md")}
    if len(sys.argv) > 1:
        coverage(Path(sys.argv[1]), "\n".join(pages.values()))
    else:
        examples(pages)
