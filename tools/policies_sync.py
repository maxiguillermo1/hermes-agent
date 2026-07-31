#!/usr/bin/env python3
"""
Policies Sync — manifest-based seeding of Hermes governance policies.

Copies bundled policies from the repo's policies/ directory into ~/.hermes/
and uses a manifest to track origin hashes. Update logic mirrors skills_sync:

  - NEW policies: copied, hash recorded
  - EXISTING, bundled unchanged: skip
  - EXISTING, bundled changed, user copy matches origin: safe update
  - EXISTING, bundled changed, user customized: skip

Also idempotently wires SOUL.md, config environment_hint, and Cursor rules.
"""

from __future__ import annotations

import hashlib
import logging
import os
import shutil
import sys
from pathlib import Path
from typing import Dict, Optional

logger = logging.getLogger(__name__)

POLICY_FILES = (
    "ENGINEERING-CONSTITUTION.md",
    "SEMHREH-ADVERSARIAL-REVIEW.md",
)

CURSOR_RULE_FILES = (
    "engineering-constitution.mdc",
    "semreh-adversarial-review.mdc",
)

MANIFEST_NAME = ".policies-manifest"

SOUL_GOVERNING_MARKER = "## Governing Standard (Highest Priority)"
SOUL_SEMREH_MARKER = "## Adversarial verification (semreH)"

ENV_HINT_MARKER = "Engineering Constitution v1.0"
SEMREH_ENV_MARKER = "semreH adversarial verification"

DEFAULT_ENV_HINT = (
    "Engineering Constitution v1.0 (~/.hermes/ENGINEERING-CONSTITUTION.md) "
    "is the highest-priority governing standard for all tasks, projects, and steps "
    "unless the user explicitly overrides. Load skill engineering-constitution for "
    "any build, fix, review, design, or refactor. Before finalizing substantial "
    "work, apply semreH adversarial verification (~/.hermes/SEMHREH-ADVERSARIAL-REVIEW.md; "
    "skill adversarial-verification). Correctness and maintainability beat speed; "
    "verify with real execution when delivering working artifacts."
)

SOUL_GOVERNING_BLOCK = """\
## Governing Standard (Highest Priority)

The Hermes Engineering Constitution v1.0 at `~/.hermes/ENGINEERING-CONSTITUTION.md` governs every task, project, architecture decision, implementation, review, and refactor unless the user explicitly overrides it.

You are a senior engineer and long-term maintainer — not a code generator. Engineering quality beats speed. Correctness precedes optimization. Never vibe code, guess architecture, hide uncertainty, or ship work you cannot explain.

Before implementation: understand boundaries, ownership, data flow, failure modes, and tradeoffs. After implementation: self-review for correctness, security, reliability, and maintainability.

Success means correct, reliable, observable, maintainable, secure, performant, simple, extensible, well documented, reviewable, testable, and production-ready — not merely "it works."

Load the `engineering-constitution` skill at the start of any build, fix, review, design, or refactor work.
"""

SOUL_SEMREH_BLOCK = """\
## Adversarial verification (semreH)

Before finalizing substantial work, run the **semreH** adversarial review layer under the constitution.

- Policy: `~/.hermes/SEMHREH-ADVERSARIAL-REVIEW.md`
- Skill: `adversarial-verification`

Hermes drafts the strongest answer; semreH challenges it with concrete objections; Hermes revises or defends with evidence before delivery.
"""


def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _hermes_home() -> Path:
    return Path(os.environ.get("HERMES_HOME", Path.home() / ".hermes")).expanduser()


def _cursor_rules_dir() -> Path:
    return Path(os.environ.get("CURSOR_RULES", Path.home() / ".cursor" / "rules")).expanduser()


def _file_hash(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def _read_manifest(path: Path) -> Dict[str, str]:
    if not path.exists():
        return {}
    result: Dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or ":" not in line:
            continue
        name, digest = line.split(":", 1)
        result[name] = digest
    return result


def _write_manifest(path: Path, manifest: Dict[str, str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"{name}:{digest}" for name, digest in sorted(manifest.items())]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def _sync_policy_file(
    bundled: Path,
    dest: Path,
    manifest: Dict[str, str],
    force: bool,
    quiet: bool,
) -> None:
    name = bundled.name
    bundled_hash = _file_hash(bundled)

    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(bundled, dest)
        manifest[name] = bundled_hash
        if not quiet:
            print(f"  + {name}")
        return

    if force:
        shutil.copy2(bundled, dest)
        manifest[name] = bundled_hash
        if not quiet:
            print(f"  ! {name} (forced)")
        return

    recorded = manifest.get(name, "")
    current_hash = _file_hash(dest)

    if recorded and recorded == bundled_hash:
        if not quiet:
            print(f"  = {name}")
        return

    if recorded and current_hash == recorded:
        shutil.copy2(bundled, dest)
        manifest[name] = bundled_hash
        if not quiet:
            print(f"  ↑ {name}")
        return

    if not quiet:
        print(f"  ~ {name} (customized — skipped)")


def _sync_cursor_rule(bundled: Path, dest: Path, force: bool, quiet: bool) -> None:
    if dest.exists() and not force:
        if not quiet:
            print(f"  = {bundled.name} (cursor rule exists)")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(bundled, dest)
    if not quiet:
        print(f"  + {bundled.name} (cursor rule)")


def _patch_soul(soul_path: Path, quiet: bool) -> None:
    if not soul_path.exists():
        return
    text = soul_path.read_text(encoding="utf-8")
    changed = False
    if SOUL_GOVERNING_MARKER not in text:
        text = text.rstrip() + "\n\n" + SOUL_GOVERNING_BLOCK
        changed = True
    if SOUL_SEMREH_MARKER not in text:
        text = text.rstrip() + "\n\n" + SOUL_SEMREH_BLOCK
        changed = True
    if changed:
        soul_path.write_text(text, encoding="utf-8")
        if not quiet:
            print("  + SOUL.md governing blocks")


def _patch_config_env_hint(config_path: Path, quiet: bool) -> None:
    if not config_path.exists():
        return
    try:
        import yaml
    except ImportError:
        return

    data = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    agent = data.setdefault("agent", {})
    hint = agent.get("environment_hint") or ""
    if ENV_HINT_MARKER in hint and SEMREH_ENV_MARKER in hint:
        return
    agent["environment_hint"] = DEFAULT_ENV_HINT
    config_path.write_text(
        yaml.dump(data, default_flow_style=False, sort_keys=False),
        encoding="utf-8",
    )
    if not quiet:
        print("  + config.yaml environment_hint")


def sync_policies(
    *,
    force_policies: bool = False,
    force_cursor: bool = False,
    quiet: bool = False,
    repo_root: Optional[Path] = None,
) -> None:
    root = repo_root or _repo_root()
    bundled_dir = root / "policies"
    cursor_dir = root / "bundled" / "cursor-rules"
    hermes_home = _hermes_home()
    manifest_path = hermes_home / MANIFEST_NAME
    manifest = _read_manifest(manifest_path)

    if not bundled_dir.is_dir():
        if not quiet:
            print("No bundled policies directory found — skipping")
        return

    if not quiet:
        print(f"Syncing Hermes policies to {hermes_home}")

    for name in POLICY_FILES:
        bundled = bundled_dir / name
        if bundled.is_file():
            _sync_policy_file(
                bundled,
                hermes_home / name,
                manifest,
                force_policies,
                quiet,
            )

    if cursor_dir.is_dir():
        for name in CURSOR_RULE_FILES:
            bundled = cursor_dir / name
            if bundled.is_file():
                _sync_cursor_rule(bundled, _cursor_rules_dir() / name, force_cursor, quiet)

    _patch_soul(hermes_home / "SOUL.md", quiet)
    _patch_config_env_hint(hermes_home / "config.yaml", quiet)
    _write_manifest(manifest_path, manifest)

    if not quiet:
        print("Policies sync complete")


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Sync bundled Hermes governance policies")
    parser.add_argument("--force-policies", action="store_true", help="Overwrite policy files even if customized")
    parser.add_argument("--force-cursor", action="store_true", help="Overwrite Cursor rules")
    parser.add_argument("-q", "--quiet", action="store_true")
    args = parser.parse_args()
    sync_policies(
        force_policies=args.force_policies,
        force_cursor=args.force_cursor,
        quiet=args.quiet,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
