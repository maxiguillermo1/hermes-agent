"""Tests for tools/policies_sync.py"""

from pathlib import Path

from tools.policies_sync import (
    POLICY_FILES,
    sync_policies,
)


def test_bundled_policy_files_exist():
    root = Path(__file__).resolve().parents[2]
    policies = root / "policies"
    for name in POLICY_FILES:
        assert (policies / name).is_file(), f"missing bundled policy: {name}"


def test_sync_policies_seeds_missing_files(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[2]
    hermes_home = tmp_path / "hermes"
    hermes_home.mkdir()
    cursor_rules = tmp_path / "cursor" / "rules"
    cursor_rules.mkdir(parents=True)

    monkeypatch.setenv("HERMES_HOME", str(hermes_home))
    monkeypatch.setenv("CURSOR_RULES", str(cursor_rules))

    sync_policies(quiet=True, repo_root=root)

    for name in POLICY_FILES:
        assert (hermes_home / name).is_file()

    assert (hermes_home / ".policies-manifest").is_file()
    assert (cursor_rules / "engineering-constitution.mdc").is_file()
    assert (cursor_rules / "semreh-adversarial-review.mdc").is_file()
