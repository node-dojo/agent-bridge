# SPDX-License-Identifier: GPL-3.0-or-later
"""Regression guards for the currently supported MCP dependency line."""

import importlib.metadata
from pathlib import Path
import tomllib


ROOT = Path(__file__).resolve().parents[1]


def test_project_directly_constrains_mcp_to_supported_major():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    dependencies = project["project"]["dependencies"]
    assert "mcp>=1.29,<2" in dependencies


def test_test_environment_uses_supported_mcp_major():
    major = int(importlib.metadata.version("mcp").split(".", 1)[0])
    assert major == 1


def test_owned_mcp_boundary_constructs_server():
    from agent_bridge.mcp_compat import MCP_SDK_VERSION, new_server

    server = new_server("dependency-contract-probe", instructions="probe")
    assert server.name == "dependency-contract-probe"
    assert MCP_SDK_VERSION.startswith("1.")
