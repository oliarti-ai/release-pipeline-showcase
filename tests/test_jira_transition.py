from scripts.jira_transition import find_issue_keys, main


def test_finds_keys_in_branch_and_commits():
    text = "feature/RPS-3-footer\nRPS-3 add footer\nfix rps-4 typo\nABC-1 other"
    assert find_issue_keys(text) == ["RPS-3", "RPS-4"]


def test_no_keys_is_not_an_error(capsys):
    assert main(["--to", "In Review", "--text", "no keys here"]) == 0
    assert "nothing to do" in capsys.readouterr().out


def test_dry_run_without_credentials(monkeypatch, capsys):
    for var in ("JIRA_BASE_URL", "JIRA_EMAIL", "JIRA_API_TOKEN"):
        monkeypatch.delenv(var, raising=False)
    assert main(["--to", "Deployed", "--text", "RPS-1"]) == 0
    assert "would move RPS-1" in capsys.readouterr().out
