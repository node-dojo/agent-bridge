# Agent Bridge

Agent Bridge is a standalone MCP server that routes an agent's Blender tool
calls to whichever live Blender instance has a given `.blend` file open. It
wraps the upstream [blmcp](https://projects.blender.org/lab/blender_mcp)
(`blender-mcp`) tool set unmodified — every one of its ~30 tools is inherited
as-is — and adds a registry-backed resolver so a target is picked by filename
stem (e.g. `"resin"` for `resin.blend`) instead of always hitting whichever
Blender the socket happens to connect to first. The chosen target is sticky
per session and can be changed at any time with `use_instance(...)`.

This solves a real multi-instance problem: when several Blenders are running
at once, plain `blender-mcp` has no way to distinguish them. Agent Bridge adds
that layer without forking or patching blmcp itself.

## Direction and command ownership

Agent Bridge is evolving into the development and control plane for named live
creative-application sessions, beginning with Blender. Blender's native CLI
continues to own new-process and durable-file/package execution; SOLVET owns
durable product identity, release, and publication consequences.

- [CLI roles: Blender, Agent Bridge, and SOLVET](docs/architecture/CLI_ROLES.md)
- [Agent Bridge CLI v0 shape](docs/architecture/AGENT_BRIDGE_CLI_V0.md)
- [Blender 5.2 VSE and nodes working reference](agent_bridge/references/BLENDER_5_2_VSE_AND_NODES.md)

The initial CLI v0 contract is implemented. Node writes, supervised restarts,
extension reinstall, workflow execution, and non-Blender adapters remain
explicitly deferred.

For Geometry Nodes work, the canonical local agent protocol is maintained in
`/Users/joebowers/Library/Mobile Documents/iCloud~md~obsidian/Documents/Vault_001/Agent/Blender Geometry Nodes Instructions.md`.
It governs node naming, frame-based annotation, and durable learning updates.

## Install

Agent Bridge is a standalone repo (not a subdirectory of another project).
From the repo root:

```bash
uv tool install --from . agent-bridge
```

or, into a local virtualenv:

```bash
pip install -e .
```

Either way, upstream `blender-mcp` is pulled in automatically — it's pinned
to a specific git commit in `pyproject.toml` (see Maintenance below), not a
released version, so no separate blmcp install step is needed.

Installing produces an `agent-bridge` console script (entry point
`agent_bridge.cli:main`). Calling it with no arguments preserves the original
MCP stdio server behavior. Confirm it resolved:

```bash
which agent-bridge          # uv tool install
# or, for a local venv:
ls .venv/bin/agent-bridge
```

Inspect the CLI without starting the MCP server:

```bash
agent-bridge --help
agent-bridge adapters
agent-bridge instances --json
agent-bridge doctor --json
```

### MCP SDK compatibility

Agent Bridge currently supports MCP Python SDK 1.x and directly constrains it
to `mcp>=1.29,<2`. This is intentional: the pinned `blender-mcp` source still
imports the SDK 1.x `FastMCP` API, while an unconstrained fresh installation
can otherwise select MCP 2.x and fail before the server starts.

SDK-specific Agent Bridge construction lives in `agent_bridge/mcp_compat.py`.
Do not remove the `<2` bound or add scattered 1.x/2.x fallbacks. Migrate that
boundary only together with a compatible `blender-mcp` pin and successful
tool-registration, stdio handshake, representative tool-return, live routing,
and reconnection tests.

## Use

1. **In each Blender instance:** enable Agent Bridge. It automatically starts
   the official Blender MCP add-on's socket server and registers its PID, port,
   and `.blend` filename stem at `~/.blender-pairs/<pid>.json`. Use **N-panel >
   Agent > Agent Bridge** to inspect its status, manually restart it, or click
   **Stop Serving** to unregister and pause auto-serve for that Blender session.

2. **Point your MCP-capable coding agent's `blender` server at Agent Bridge
   instead of blender-mcp.** In that client's MCP configuration, change the
   server command to the `agent-bridge` executable path (the one printed by
   `which agent-bridge`, or your venv's `.venv/bin/agent-bridge`):

   ```jsonc
   {
     "mcpServers": {
       "blender": {
         "command": "/path/to/agent-bridge",
         "args": []
       }
     }
   }
   ```

   Restart or reconnect the client's MCP server after editing. Configuration
   file locations vary by client; Agent Bridge itself is client-agnostic.

3. **In chat:**
   - `list_instances` — list the live Blenders currently registered (stem,
     pid, port, blend path).
   - `use_instance("resin")` — target the Blender editing `resin.blend`.
     All subsequent Blender tool calls in this session go there until you
     switch again. Pass `pid=...` to disambiguate if the same filename is
     open in more than one instance.

## How it works

Agent Bridge doesn't fork blmcp — it depends on it as a library and
monkeypatches one seam: `blmcp.tools_helpers.connection.get_connection_params`
is replaced with a function that resolves the current sticky target from the
registry (`~/.blender-pairs/<pid>.json`) instead of blmcp's normal fixed
host/port lookup. Because blmcp's tools call `get_connection_params()`
unqualified at call time, patching the module attribute once, at startup,
is enough to redirect every one of blmcp's ~30 auto-discovered tools —
nothing else about them changes.

On top of that, Agent Bridge registers two of its own tools:
`use_instance` (pick/switch the sticky target) and `list_instances` (list
what's currently registered and reachable). The Blender-side panel/operator
in `agent_bridge/__init__.py` is what writes an instance into the registry
in the first place.

## Maintenance

`blender-mcp` is pinned to a specific git commit SHA in `pyproject.toml`
(not a tag or branch), because Agent Bridge depends on an internal seam
(`get_connection_params`) that upstream could relocate or rename without
warning:

```
blender-mcp @ git+https://projects.blender.org/lab/blender_mcp.git@<SHA>#subdirectory=mcp
```

Bump this pin deliberately, not automatically. After bumping, run the
coupling smoke test — it fails loudly if the upstream seam moved or its
tool-discovery shape changed:

```bash
.venv/bin/python -m pytest tests/test_coupling_smoke.py
```

Run the full suite the same way:

```bash
.venv/bin/python -m pytest
```
