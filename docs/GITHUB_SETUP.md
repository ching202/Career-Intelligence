# Get the published Career Intelligence project

Source is available at [ching202/Career-Intelligence](https://github.com/ching202/Career-Intelligence). The Week 11 handoff is on `week11-release`; use that branch to include the later milestones while their pull requests are under review.

## Clone for development

With Git installed, open PowerShell in your chosen parent directory:

```powershell
git clone --branch week11-release https://github.com/ching202/Career-Intelligence.git
cd Career-Intelligence
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501). The published source is a local application, not a hosted dashboard. The first dependency installation requires internet access. Existing virtual environments should be recreated on a new computer rather than copied.

## Use the release ZIP

Extract the ZIP, enter its `Career-Intelligence` folder, and run the three Python commands above. Git is not required to run the app. Git is required to run the release-packager tests or create a new committed-snapshot ZIP. Install only `requirements.txt` if you only need to use the app; `requirements-dev.txt` adds verification tools.

The generated ZIP has a top-level `RELEASE.json` containing the source commit and per-file SHA-256 hashes. It contains source and evidence, including saved ZIP downloads, but not the repository's `.git` directory or development environment. It does not contain a Git history bundle. Clone GitHub to obtain the hosted history.

## Review and contribute

Read [PUBLICATION.md](PUBLICATION.md) for the milestone commit/PR links and original history provenance. Use the PR's **Files changed** tab to inspect a milestone; source permalinks identify an exact commit. GitHub Actions results belong to the specific commit they checked.

Create a new branch for changes, follow [CONTRIBUTING.md](../CONTRIBUTING.md), run the affected tests, and publish a pull request. Commit local changes before running the release packager; it deliberately exports the selected committed snapshot.
