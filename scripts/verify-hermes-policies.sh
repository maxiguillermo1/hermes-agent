#!/usr/bin/env bash
# verify-hermes-policies.sh — deterministic checks for constitution + semreH wiring.
set -euo pipefail

HERMES_HOME="${HERMES_HOME:-$HOME/.hermes}"
CURSOR_RULES="${CURSOR_RULES:-$HOME/.cursor/rules}"
FAIL=0

check_file() {
  local path="$1"
  local label="$2"
  if [[ -f "$path" ]]; then
    echo "OK  $label: $path"
  else
    echo "FAIL $label missing: $path" >&2
    FAIL=1
  fi
}

check_grep() {
  local path="$1"
  local pattern="$2"
  local label="$3"
  if [[ -f "$path" ]] && grep -q "$pattern" "$path"; then
    echo "OK  $label references found in $path"
  else
    echo "FAIL $label reference not found in $path" >&2
    FAIL=1
  fi
}

echo "Hermes policy verification (HERMES_HOME=$HERMES_HOME)"
echo ""

# Canonical policy documents
check_file "$HERMES_HOME/ENGINEERING-CONSTITUTION.md" "engineering constitution"
check_file "$HERMES_HOME/SEMHREH-ADVERSARIAL-REVIEW.md" "semreH policy"

# Skills
check_file "$HERMES_HOME/skills/software-development/engineering-constitution/SKILL.md" "engineering-constitution skill"
check_file "$HERMES_HOME/skills/software-development/adversarial-verification/SKILL.md" "adversarial-verification skill"

# Cursor always-apply rules
check_file "$CURSOR_RULES/engineering-constitution.mdc" "Cursor engineering-constitution rule"
check_file "$CURSOR_RULES/semreh-adversarial-review.mdc" "Cursor semreH rule"

# Cross-wiring
check_grep "$HERMES_HOME/ENGINEERING-CONSTITUTION.md" "semreH" "constitution → semreH"
check_grep "$HERMES_HOME/SOUL.md" "semreH" "SOUL → semreH"
check_grep "$HERMES_HOME/SOUL.md" "Engineering Constitution" "SOUL → constitution"
check_grep "$HERMES_HOME/skills/software-development/engineering-constitution/SKILL.md" "adversarial-verification" "engineering-constitution skill → adversarial-verification"

if [[ -f "$HERMES_HOME/config.yaml" ]]; then
  check_grep "$HERMES_HOME/config.yaml" "semreH" "config environment_hint → semreH"
  check_grep "$HERMES_HOME/config.yaml" "ENGINEERING-CONSTITUTION" "config environment_hint → constitution"
fi

echo ""
if [[ "$FAIL" -eq 0 ]]; then
  echo "All Hermes policy checks passed."
  exit 0
else
  echo "One or more Hermes policy checks failed." >&2
  echo "Run: scripts/bootstrap-hermes-policies.sh" >&2
  exit 1
fi
