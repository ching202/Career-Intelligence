# Week 11: documentation, repository, and demonstration

Actual technical work date: **December 2, 2026**, prepared ahead of the Week 11 deadline. Work was completed with OpenAI Codex assistance. Kyle previously reported three hours per weekly update; those reported hours and approximate task allocations are distinct from automated execution time. No student rehearsal, Canvas submission, grade, or instructor acceptance is claimed here.

## Current setup and handoff documentation

Replaced the historical unpublished-project instructions with current [GitHub clone and ZIP setup instructions](GITHUB_SETUP.md). The final milestone branch is `week11-release`, which includes the previous milestones while the stacked pull requests are under review. Updated the README, [publication history](PUBLICATION.md), [release checklist](RELEASE_CHECKLIST.md), and [test plan](TEST_PLAN.md).

The [demo guide](DEMO_GUIDE.md) now provides a repeatable walkthrough with exact expected counts and metrics, a supplied fixture, an explanation of missing salary values and filtered denominators, and the four-file view export. It retains blank fields for the student's own rehearsal and reflection.

## Release packaging improvement

The previous packager walked local files and excluded every ZIP, including published browser-download evidence referenced by the reports. The revised [packager](../scripts/package_project.py) exports a selected Git commit under a stable `Career-Intelligence/` folder, preserving committed ZIPs and hidden configuration directories. Local untracked files and uncommitted edits are not exported.

The root `RELEASE.json` records the full commit ID and SHA-256 hashes for the source files. The packager validates the ZIP and refuses to overwrite an existing output. Five new [packaging tests](../tests/test_release_package.py) exercise retained evidence and metadata, exclusion of local files/edits, explicit earlier revisions, overwrite protection, invalid revisions without partial output, and creation of a new destination directory. These tests use isolated synthetic Git repositories.

Git is required for packaging and its tests. Running the application from an extracted ZIP only needs Python and its dependencies. The package is a source snapshot, not a Git history bundle or deployed service.

## Fresh-folder installation and automated verification

A separate source folder was created with no copied virtual environment or Git metadata. A new Python **3.12.16** environment was created there, the declared development dependencies installed successfully, and `pip check` passed. The bundled interpreter was used in place of Windows' `py` launcher; the package download cache could be reused. This verifies a fresh environment on the existing computer, not a newly provisioned computer or an offline installation.

The complete suite ran from that fresh folder and passed **134 tests**, with **0 failures, errors, or skips**. Application combined statement/branch coverage remained **99.4%**. That percentage covers `app.py` and `career_intelligence`; the five release-packager tests are separate from its coverage scope.

One Windows pytest cache-write warning was recorded; tests and evidence generation still completed successfully. The raw log is preserved. Documentation was finalized after the rehearsal; the verification record's code, fixture, and dependency hashes are used to check the published package against the tested source.

- [Setup commands, source snapshot hashes, and exit codes](../evidence/week11-setup/setup.json)
- [Dependency installation log](../evidence/week11-setup/install-dependencies.txt)
- [Complete test output](../evidence/week11-verification/pytest.txt)
- [Verification metadata and tested source hashes](../evidence/week11-verification/verification.json)

## Actual browser demonstration

The assistant operated the in-app browser against the app running from the fresh folder and new environment. The actual file chooser and download control were used.

| Step | Observed result |
| --- | --- |
| Sample startup | 300 jobs; $122,500 median; 87.3% salary coverage |
| Upload the seven-job fixture | 7 jobs; $100,000 median; 71.4% salary coverage |
| Seattle + Remote | 2 jobs; $90,000 median; 50.0% salary coverage; 100.0% remote share |
| Explore data | ANNUAL and MISSING rows show usable versus missing salary |
| Download view ZIP | Four files; records, input hash, filters, and metrics match the displayed view |
| Reset filters | All 7 fixture jobs restored and selections cleared |
| Return to sample | All 300 sample jobs restored |

- [Browser demonstration record](../evidence/week11-browser/demo-checks.json)
- [Initial sample screenshot](../evidence/week11-browser/sample-start.jpg)
- [Filtered demonstration screenshot](../evidence/week11-browser/filtered-demo.jpg)
- [Actual downloaded view](../evidence/week11-browser/downloaded_view.zip)
- [Download integrity and content checks](../evidence/week11-browser/download-check.json)

All datasets in this demonstration are synthetic. This rehearsal verifies software behavior and the documented walkthrough; it does not establish market findings or replace the student's own preparation. Mobile/accessibility checks, the Windows batch launcher, and hosted deployment remain outside this verification. Current GitHub Actions results are linked from the milestone pull request and submission.
