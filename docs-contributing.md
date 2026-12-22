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

## GitHub Actions

- **Build IAM website** runs once per pull request and can be started
  manually. It builds the production preview, parses fenced JSON and YAML
  examples and checks internal links offline.
- **Check documentation** runs every Monday at 06:20 UTC or on manual
  dispatch. It reuses the website build and runs the IAM comparison in
  a separate job. External URLs are checked only on the scheduled run.

Read the job summaries for example counts, link reports and the IAM revision.
For examples, “Matched” means the parser accepted the block. For the IAM
inventory it means the variable name or route text occurs in the docs.
A route prefix can match a longer path. These counts do not measure API
coverage. The first 20 script findings appear in each summary and the
full list is in the job log. Findings are advisory. A failed build or
missing input directory still fails the corresponding job.
