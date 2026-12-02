# Release and handoff

## Build a traceable source package

1. Review the change, tests, documentation, and evidence intended for publication.
2. Follow the fresh-folder setup in [GITHUB_SETUP.md](GITHUB_SETUP.md). Run `python scripts/verify.py` with the project interpreter and retain its results.
3. Follow the relevant browser checks and [demonstration guide](DEMO_GUIDE.md). Record what was actually checked and distinguish assistant verification from personal rehearsal.
4. Commit the files and inspect the current GitHub Actions results.
5. From a Git checkout, run:

```powershell
.\.venv\Scripts\python.exe scripts/package_project.py --ref HEAD --output ..\Career-Intelligence-release.zip
```

Use an exact commit SHA instead of `HEAD` to reproduce an earlier published version. The output filename must not already exist; use a new filename for each release.

The packager uses [Git archive](https://git-scm.com/docs/git-archive) to export committed source under the stable `Career-Intelligence/` folder. It preserves committed screenshots, hidden configuration directories, and ZIP evidence. Uncommitted edits and untracked files are excluded, including local environments and personal files that were never committed. Review the selected commit: anything already committed and included by Git archive is part of the release.

`RELEASE.json` records the resolved commit and SHA-256 of every source file in the archive. It identifies the source snapshot and permits integrity comparisons; it is not a digital signature. No Git history bundle is included. The output is built in a temporary directory, checked as a ZIP, and copied to a newly created destination without replacing an existing artifact.

## Verify the handoff

- Extract the archive into a new folder and open `Career-Intelligence`.
- Create a new Python 3.12 virtual environment and install the declared dependencies.
- Run the app and follow the demo's expected observations.
- Confirm `app.py`, sample data, tests, docs, `.github`, `.streamlit`, and intended evidence are present.
- Compare source hashes with the verification record; inspect the current CI result.
- Review the submission's actual dates, personal hours, and assistance disclosure before submitting.

The [Week 11 report](WEEK11_HANDOFF.md) records the fresh-folder setup and demonstration performed for this milestone. No paid hosting, API subscription, production deployment, student rehearsal, or instructor acceptance is implied by the release package.
