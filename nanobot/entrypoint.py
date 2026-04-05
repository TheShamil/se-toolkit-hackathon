#!/usr/bin/env python3
"""Resolve environment variables into nanobot config and launch the gateway."""

import json
import os
import sys
import tempfile
from pathlib import Path


def main():
    base_dir = Path(__file__).parent
    config_path = base_dir / "config.json"
    resolved_path = Path(tempfile.gettempdir()) / "nanobot.config.resolved.json"
    workspace_dir = base_dir / "workspace"

    with open(config_path) as f:
        config = json.load(f)

    # Override provider config from env vars
    if os.environ.get("LLM_API_KEY"):
        config["providers"]["custom"]["apiKey"] = os.environ["LLM_API_KEY"]
    if os.environ.get("LLM_API_BASE_URL"):
        config["providers"]["custom"]["apiBase"] = os.environ["LLM_API_BASE_URL"]
    if os.environ.get("LLM_API_MODEL"):
        config["providers"]["custom"]["model"] = os.environ["LLM_API_MODEL"]
        config["agents"]["defaults"]["model"] = os.environ["LLM_API_MODEL"]

    # Override gateway config from env vars
    if os.environ.get("NANOBOT_GATEWAY_CONTAINER_ADDRESS"):
        config["gateway"]["host"] = os.environ["NANOBOT_GATEWAY_CONTAINER_ADDRESS"]
    if os.environ.get("NANOBOT_GATEWAY_CONTAINER_PORT"):
        config["gateway"]["port"] = int(os.environ["NANOBOT_GATEWAY_CONTAINER_PORT"])

    # Configure webchat channel from env vars
    if os.environ.get("NANOBOT_WEBCHAT_CONTAINER_ADDRESS"):
        config["channels"]["webchat"]["enabled"] = True
        config["channels"]["webchat"]["host"] = os.environ["NANOBOT_WEBCHAT_CONTAINER_ADDRESS"]
    if os.environ.get("NANOBOT_WEBCHAT_CONTAINER_PORT"):
        config["channels"]["webchat"]["enabled"] = True
        config["channels"]["webchat"]["port"] = int(os.environ["NANOBOT_WEBCHAT_CONTAINER_PORT"])

    # Configure MCP servers from env vars
    if "mcpServers" not in config["tools"]:
        config["tools"]["mcpServers"] = {}

    venv_python = "/app/nanobot/.venv/bin/python"

    # Nutrition MCP server
    if os.environ.get("NUTRITION_BACKEND_URL") or os.environ.get("NUTRITION_API_KEY"):
        if "nutrition" not in config["tools"]["mcpServers"]:
            config["tools"]["mcpServers"]["nutrition"] = {
                "command": venv_python,
                "args": ["-m", "mcp_nutrition"],
                "env": {}
            }
        else:
            config["tools"]["mcpServers"]["nutrition"]["command"] = venv_python
        if "env" not in config["tools"]["mcpServers"]["nutrition"]:
            config["tools"]["mcpServers"]["nutrition"]["env"] = {}
        if os.environ.get("NUTRITION_BACKEND_URL"):
            config["tools"]["mcpServers"]["nutrition"]["env"]["NUTRITION_BACKEND_URL"] = os.environ["NUTRITION_BACKEND_URL"]
        if os.environ.get("NUTRITION_API_KEY"):
            config["tools"]["mcpServers"]["nutrition"]["env"]["NUTRITION_API_KEY"] = os.environ["NUTRITION_API_KEY"]

    # Write resolved config
    with open(resolved_path, "w") as f:
        json.dump(config, f, indent=2)

    print(f"Using config: {resolved_path}", file=sys.stderr)

    # Launch nanobot gateway
    nanobot_path = "/app/nanobot/.venv/bin/nanobot"
    os.execvp(nanobot_path, [nanobot_path, "gateway", "--config", str(resolved_path), "--workspace", str(workspace_dir)])


if __name__ == "__main__":
    main()
