# release-pipeline-showcase
Atlassian automations presentation

Minimal "Release Status" app used to demo CI/CD with GitHub Actions and Jira automation.

## How it works

- `releases.json` holds releases (version, date, list of `RPS-x` issue keys).
- `app/build.py` turns it into `site/index.html`.
- `tests/` checks the page contains the versions and issue keys (pytest).
- `.github/workflows/ci.yml`:
  - **pull_request** → tests → Jira issues from branch name / PR title move to **In Review**
  - **push to main** → tests → build → deploy to GitHub Pages → Jira issues from commit messages move to **Deployed**
- `scripts/jira_transition.py` performs the Jira transitions via REST API.

## Run locally

```powershell
pip install -r requirements-dev.txt
python -m pytest -q
python -m app.build      # writes site/index.html
```

In Visual Studio: open `PyApp.slnx`, press F5 (builds the site), tests appear in Test Explorer.

## Setup

1. GitHub → Settings → Pages → Source: **GitHub Actions**.
2. GitHub → Settings → Secrets and variables → Actions: add `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN`.
   Without them the Jira step only prints what it would do.
3. Name branches / PRs / commits with the issue key, e.g. `RPS-2-footer`, `RPS-2 add footer`.
