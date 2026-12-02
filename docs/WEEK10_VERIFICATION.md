# Week 10: testing, debugging, and verification

Technical work date: **December 2, 2026**. Prepared with OpenAI Codex assistance for Career Intelligence. All new examples are synthetic; the results describe software behavior, not the real job market. Kyle previously reported three hours per weekly update; task allocations are approximate, and automated runtime is separate from student hours.

## Reproduce a real CSV import failure

The same two job records were encoded with LF, CRLF, and CR record separators. Before the fix, the LF and CRLF versions loaded, but the valid CR version was rejected with a misleading malformed-CSV error. Three regression cases reproduced the failure: a quoted/Unicode record, multiline fields with logical audit numbering, and dashboard upload.

- [Unmodified-loader reproduction and hashes](../evidence/week10-before-fix/results.json)
- [Actual failing test output: 3 failed, 15 passed](../evidence/week10-before-fix/pytest.txt)
- [Regression tests](../tests/test_csv_reliability.py)

The loader used the default newline handling in `StringIO`. Both the strict CSV preflight and pandas input stream now use `newline=""`, recognizing all three record separators without translating line breaks inside quoted fields. This follows [Python's CSV newline guidance](https://docs.python.org/3/library/csv.html#csv.reader). The existing malformed-quoting, schema, width, byte-limit, and row-limit checks remain active.

## Verify the correction and surrounding behavior

| Input | Before fix | After fix |
| --- | --- | --- |
| LF-separated valid CSV | Accepted | Accepted |
| CRLF-separated valid CSV | Accepted | Accepted |
| CR-separated valid CSV | Incorrectly rejected | Accepted |
| Unterminated quoted field | Rejected | Rejected |

Each valid fixture yields **2 jobs, a $90,000 median annual salary midpoint, and 50% salary coverage**. The quoted title, Unicode company name, and embedded title newline remain intact. Before/after input hashes match, so the observed improvement is attributable to the code change rather than changed example data. Git attributes preserve the evidence CSV bytes across checkouts.

[After-fix results and original CSV inputs](../evidence/week10-after-fix/results.json) record the actual loader hash and outcomes. Reproduce with `python scripts/record_csv_compatibility.py --output evidence/local-runs/week10-csv`; use a new output directory for each run.

Eighteen new regression cases cover record separators, multiline logical record numbers, quoted values, Unicode, literal `NA`, duplicate normalized headers, ignored extra columns, BOM/no-final-newline files, inclusive byte limits, logical row limits, and dashboard recovery from malformed quotes, ragged rows, invalid encoding, and null bytes. Recovery checks ensure stale metrics, charts, and the view-download button disappear after failure and return after a valid upload.

## Actual browser verification

The assistant operated the in-app browser against the local Streamlit server, using its real file chooser and download control:

1. Loaded the normal 300-record sample.
2. Uploaded the malformed CSV and observed a readable error with no stale dashboard results.
3. Replaced it with the CR-separated CSV without restarting; the dashboard displayed 2 jobs, $90,000 median, and 50% salary coverage.
4. Opened Explore data and checked the two records, quoted title, Unicode company, and multiline title.
5. Downloaded the filtered CSV. Reloading it reproduced every cleaned field from the input fixture.
6. Switched back to Sample data and recovered all 300 records.

- [Browser check record](../evidence/week10-browser/browser-checks.json)
- [Malformed upload screenshot](../evidence/week10-browser/malformed-upload.jpg)
- [Recovered records screenshot](../evidence/week10-browser/recovered-records.jpg)
- [Actual browser-downloaded CSV](../evidence/week10-browser/downloaded_jobs.csv)
- [Download comparison and SHA-256 hashes](../evidence/week10-browser/download-check.json)

## Final automated results and limits

The complete local Windows suite passed **129 tests**, with **0 failures, errors, or skips**, on Python **3.12.16**. Combined statement/branch coverage was **99.4%**, and `pip check` passed. The 111-test Week 9 baseline plus 18 new cases accounts for the total.

[Raw console output](../evidence/week10-verification/pytest.txt), [coverage](../evidence/week10-verification/coverage.json), and [verification metadata](../evidence/week10-verification/verification.json) preserve the actual commands, environment, timestamps, results, and source hashes. GitHub Actions runs separately on Python 3.11–3.13; its current result is linked from the pull request and submission.

Unit tests check parsing/calculations; Streamlit AppTest checks app state and rendered elements with a simulated uploader return value; actual browser checks verify file selection, error presentation, recovery, and download delivery. These are distinct evidence types. The checks do not establish mobile/accessibility coverage, every possible CSV edge case, or successful execution of the Windows batch launcher. Streamlit still emits existing `use_container_width` deprecation notices under the pinned version; modernization is separate future maintenance.
