"""Cursor provider profile — runs through the ``cursor-agent`` CLI.

Cursor doesn't expose a chat completions endpoint; it ships an agent. We
spawn ``cursor-agent -p --output-format stream-json`` per request and translate
the line-delimited events into an OpenAI chat-completion response. Auth
piggybacks on the user's existing ``cursor-agent login`` (or ``CURSOR_API_KEY``)
so every Cursor tier can use Hermes through their existing subscription.

See ``agent/cursor_agent_client.py`` for the runtime client.
"""

from __future__ import annotations

import shutil
import subprocess
from typing import Any

from providers import register_provider
from providers.base import ProviderProfile


class CursorProfile(ProviderProfile):
    """Cursor — external process via ``cursor-agent`` CLI."""

    def create_client(self, **client_kwargs: Any) -> Any:
        """Build the cursor-agent subprocess shim."""
        from agent.cursor_agent_client import CursorAgentClient

        api_key = client_kwargs.get("api_key")
        if api_key in ("", "cursor-agent-login"):
            client_kwargs = {**client_kwargs, "api_key": None}

        def _bump_compressor_estimate(tokens: int, reset: bool = False) -> None:
            cb = client_kwargs.get("context_estimate_callback")
            if cb is not None:
                cb(tokens, reset=reset)

        if "context_estimate_callback" not in client_kwargs:
            client_kwargs = {
                **client_kwargs,
                "context_estimate_callback": _bump_compressor_estimate,
            }

        return CursorAgentClient(**client_kwargs)

    def fetch_models(
        self,
        *,
        api_key: str | None = None,
        timeout: float = 8.0,
    ) -> list[str] | None:
        """Shell out to ``cursor-agent --list-models`` for the live catalog."""
        from hermes_cli.models import resolve_cursor_agent_command

        command = resolve_cursor_agent_command() or "cursor-agent"
        try:
            out = subprocess.check_output(
                [command, "--list-models"],
                text=True,
                timeout=timeout,
            )
        except Exception:
            return None
        ids: list[str] = []
        for raw in out.splitlines():
            line = raw.strip()
            if not line:
                continue
            if " - " in line:
                model_id = line.split(" - ", 1)[0].strip()
                model_id = model_id.split()[0]
                if model_id:
                    ids.append(model_id)
        return ids or None


cursor = CursorProfile(
    name="cursor",
    aliases=("cursor-agent", "cursor-cli", "cursor-sub", "cursor-subscription", "anysphere"),
    display_name="Cursor",
    description="Cursor (100+ models, subscription)",
    signup_url="https://cursor.com/dashboard/integrations",
    api_mode="chat_completions",
    env_vars=("CURSOR_API_KEY",),
    base_url="cursor://agent",
    auth_type="external_process",
    process_command="cursor-agent",
    process_args=(),
    process_command_env_vars=("HERMES_CURSOR_COMMAND", "CURSOR_AGENT_PATH"),
    process_args_env_var="HERMES_CURSOR_ARGS",
    fallback_models=(
        "auto",
        "composer-2.5",
        "composer-2.5-fast",
        "composer-2",
        "composer-2-fast",
    ),
    supports_health_check=False,
)

register_provider(cursor)
