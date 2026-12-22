# Updating IAM documentation

For each endpoint include the method, path, required scopes and dashboard
permissions, supported parameters, media type, sample request, response
and failure cases. Label features present only on IAM main. Check examples
against the corresponding controller tests and avoid real credentials.

Run `npm ci` and `hugo --buildFuture` with extended Hugo 0.165.0.
With PyYAML installed, run `python3 scripts/docs_report.py` to find JSON
and YAML examples that need review. Use text fences for fragments.

Run `python3 scripts/docs_report.py ../iam` with a local IAM checkout for
a non-blocking inventory. It searches literal route strings and environment
variables. Review aliases, composed paths and internal endpoints manually.
A textual match cannot validate HTTP methods, authorization or defaults.
The weekly workflow uses IAM main. Review the report when preparing a
release and update the version menu and edit branch in `hugo.toml`.
