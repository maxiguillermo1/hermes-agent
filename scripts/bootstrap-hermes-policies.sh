#!/usr/bin/env bash
# bootstrap-hermes-policies.sh — seed governance policies into HERMES_HOME.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
HERMES_HOME="${HERMES_HOME:-$HOME/.hermes}"

PYTHON="${INSTALL_DIR}/.venv/bin/python"
if [[ ! -x "$PYTHON" ]]; then
  PYTHON="${INSTALL_DIR}/venv/bin/python"
fi
if [[ ! -x "$PYTHON" ]]; then
  PYTHON="$(command -v python3)"
fi

FORCE_POLICIES=false
FORCE_CURSOR=false
QUIET=false

for arg in "$@"; do
  case "$arg" in
    --force-policies) FORCE_POLICIES=true ;;
    --force-cursor) FORCE_CURSOR=true ;;
    -q|--quiet) QUIET=true ;;
  esac
done

ARGS=()
[[ "$FORCE_POLICIES" == true ]] && ARGS+=(--force-policies)
[[ "$FORCE_CURSOR" == true ]] && ARGS+=(--force-cursor)
[[ "$QUIET" == true ]] && ARGS+=(-q)

if ((${#ARGS[@]})); then
  "$PYTHON" "$INSTALL_DIR/tools/policies_sync.py" "${ARGS[@]}"
else
  "$PYTHON" "$INSTALL_DIR/tools/policies_sync.py"
fi
