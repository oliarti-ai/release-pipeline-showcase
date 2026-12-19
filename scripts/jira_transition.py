"""Move Jira issues mentioned in Git text to a given workflow status.

Finds issue keys (e.g. RPS-3) in the text passed with --text (branch name,
PR title, commit messages) and runs the Jira transition whose target status
matches --to (e.g. "In Review", "Deployed").

Environment:
    JIRA_BASE_URL   e.g. https://your-site.atlassian.net
    JIRA_EMAIL      Atlassian account e-mail
    JIRA_API_TOKEN  API token from id.atlassian.com
    JIRA_PROJECT    project key filter, default "RPS"

If the credentials are missing, the script only prints what it would do
(so CI on forks does not fail).
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.request


def find_issue_keys(text: str, project: str = "RPS") -> list[str]:
    """Return unique issue keys for the project, in order of appearance."""
    keys = re.findall(rf"\b{re.escape(project)}-\d+\b", text, flags=re.IGNORECASE)
    seen: dict[str, None] = {}
    for key in keys:
        seen.setdefault(key.upper(), None)
    return list(seen)


class Jira:
    def __init__(self, base_url: str, email: str, token: str):
        self.base_url = base_url.rstrip("/")
        auth = base64.b64encode(f"{email}:{token}".encode()).decode()
        self.headers = {
            "Authorization": f"Basic {auth}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

    def _request(self, method: str, path: str, body: dict | None = None) -> dict:
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(
            f"{self.base_url}{path}", data=data, headers=self.headers, method=method
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
            return json.loads(raw) if raw else {}

    def transition(self, key: str, status: str) -> str:
        """Transition the issue to `status`. Returns a short result message."""
        path = f"/rest/api/3/issue/{key}/transitions"
        path_comment = f"/rest/api/3/issue/{key}/comment"
        transitions = self._request("GET", path).get("transitions", [])
        wanted = status.casefold()
        match = next(
            (
                t
                for t in transitions
                if t["to"]["name"].casefold() == wanted or t["name"].casefold() == wanted
            ),
            None,
        )
        if match is None:
            names = ", ".join(t["to"]["name"] for t in transitions) or "none"
            return f"{key}: no transition to '{status}' (available: {names})"
        self._request("POST", path, {"transition": {"id": match["id"]}})
        self._request("POST", path_comment, {"body": {"content": [{"content": [{"text": f"THE additional comment assisting to the transition to {status}","type": "text"}],"type": "paragraph"}],"type": "doc","version": 1}})
        return f"{key}: moved to '{match['to']['name']}'"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--to", required=True, help="Target status, e.g. 'In Review'")
    parser.add_argument("--text", required=True, help="Text to scan for issue keys")
    args = parser.parse_args(argv)

    project = os.environ.get("JIRA_PROJECT", "RPS")
    keys = find_issue_keys(args.text, project)
    if not keys:
        print(f"No {project}-<n> keys found, nothing to do.")
        return 0

    base_url = os.environ.get("JIRA_BASE_URL")
    email = os.environ.get("JIRA_EMAIL")
    token = os.environ.get("JIRA_API_TOKEN")
    if not (base_url and email and token):
        print(f"Jira credentials not set; would move {', '.join(keys)} to '{args.to}'.")
        return 0

    jira = Jira(base_url, email, token)
    failed = False
    for key in keys:
        try:
            print(jira.transition(key, args.to))
        except urllib.error.HTTPError as err:
            print(f"{key}: HTTP {err.code} {err.reason}", file=sys.stderr)
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
