# Agent Bridge CLI v0 shape

Status: implemented initial v0 contract. Commands explicitly listed under
"Deferred beyond v0" remain directions rather than implemented behavior.

## Purpose

Agent Bridge CLI v0 establishes a stable command surface for discovering and
controlling named live Blender sessions. It is the first adapter-backed slice of
a future live creative-application bridge.

V0 proves the target, capability, operation, and receipt contracts with Blender.
It does not attempt to become a universal automation system, a product manager,
or a replacement for Blender's native batch CLI.

## Compatibility requirement

The installed `agent-bridge` executable currently starts the MCP stdio server
when called with no arguments. V0 must preserve that behavior so existing MCP
configurations continue to work.

The explicit equivalent becomes:

```bash
agent-bridge serve
```

Therefore both forms must start the same server:

```bash
agent-bridge
agent-bridge serve
```

## V0 command surface

```text
agent-bridge serve
agent-bridge adapters
agent-bridge instances [--adapter blender]
agent-bridge describe <target> [--pid <pid>]
agent-bridge capabilities <target> [--pid <pid>]
agent-bridge doctor [--adapter blender]
agent-bridge blender python run <target> <script.py> [--pid <pid>]
agent-bridge blender addon inspect <target> <addon-id> [--pid <pid>]
agent-bridge blender addon reload <target> <addon-id> [--pid <pid>]
agent-bridge blender nodes inspect <target> <tree> [--pid <pid>]
```

Every non-server command supports `--json`. Human-readable output is a terminal
projection of the same structured result, not a separate source of truth.

### Implemented v0 commands

`serve`, `adapters`, `instances`, `describe`, `capabilities`, and `doctor` form
the foundation. The Blender `python run`, `addon inspect`, `addon reload`, and
`nodes inspect` commands are the first bounded capability families.

The initial node command is read-only. Node mutation requires a reviewed
operation schema and remains intentionally deferred.

## Target rules

A target is a logical live document/session name, currently the normalized
`.blend` filename stem. V0 retains the existing safe resolution behavior:

- one matching live instance resolves automatically;
- zero matches returns a structured not-live error;
- multiple matches refuse unless `--pid` disambiguates them;
- no target is guessed when several instances are live; and
- PID and port are runtime coordinates, not durable identity.

Unsaved Blenders require an explicit address supplied by the Blender adapter.
V0 must not silently merge multiple unsaved sessions under one name.

## Result and receipt rules

All structured results include at least:

```json
{
  "schema_version": "agent-bridge.operation-result/v0.1",
  "operation": "blender.addon.reload",
  "status": "succeeded",
  "adapter": {
    "id": "blender",
    "version": "0.1.0"
  },
  "target": {
    "logical_name": "site-thumbnail",
    "pid": 12345,
    "application_version": "5.2.1",
    "document_path": "/path/to/site-thumbnail.blend"
  },
  "started_at": "2026-08-31T00:00:00Z",
  "finished_at": "2026-08-31T00:00:01Z",
  "changed": true,
  "observations": {},
  "warnings": []
}
```

Mutating operations additionally report:

- the declared mutation scope;
- relevant before and after observations;
- verification performed after mutation;
- whether reconnection occurred;
- any rollback attempted and its result; and
- the exact application adapter/capability version used.

Raw arbitrary Python may return a less constrained value internally, but the CLI
must wrap it in a stable operation result and distinguish transport success from
the script's claimed outcome.

## Exit behavior

V0 reserves these exit classes:

| Exit | Meaning |
|---:|---|
| 0 | Operation completed and its declared verification passed |
| 1 | Execution, transport, or unexpected application failure |
| 2 | Operation completed but declared verification failed |
| 64 | Invalid command or arguments |
| 69 | Adapter, target, or required capability unavailable |
| 75 | Temporary failure such as restart/reconnection timeout |

JSON error output uses stable reason codes and must not require parsing prose.

## Blender capability families

### Live session control

V0 establishes discovery and description. Later compatible additions may include:

```text
blender.file.save
blender.file.save_copy
blender.file.reopen
blender.file.revert
blender.instance.restart
```

Dirty-state commands must refuse ambiguous save/discard behavior. Reopen and
restart require an explicit `--save`, `--save-copy`, or `--discard` boundary.

### Blender Python development

`blender python run` executes a named local script against the resolved live
instance. It must record the script path and content digest. Inline arbitrary
code is retained through MCP as an expert escape hatch but is not the primary
CLI workflow.

`blender addon reload` is intended for Python-source changes with an unchanged
manifest/package contract. A safe reload performs:

1. target and add-on preflight;
2. before-state observation;
3. unregister or disable;
4. removal of exactly the package and its submodules from `sys.modules`;
5. import-cache invalidation;
6. fresh import and register or enable; and
7. live registration and module-origin read-back.

It must not save user preferences. Manifest, permission, or packaged-file changes
require a later `extension reinstall` capability rather than pretending a module
reload applied them.

### Node-graph read/write

V0 begins with stable read-only inspection. The result must distinguish node
identity, display name, label, type, sockets, links, frames, interface, and the
owning datablock.

Future writes must use explicit operation documents rather than arbitrary code:

```text
nodes.create
nodes.remove
nodes.connect
nodes.disconnect
nodes.set_input
nodes.set_property
nodes.frame
nodes.layout
```

Node writes must declare their scope, refuse ambiguous datablocks or sockets,
return before/after topology, and support evaluated-output and save/reload
persistence verification. Workflow-specific conduct, such as Geometry Nodes
naming or annotation rules, belongs in policy/workflow packs rather than Bridge
Core.

## Expansion boundaries

Agent Bridge grows through four explicit layers:

1. **Core** — targets, adapters, capability discovery, operations, errors,
   receipts, timeouts, and reconnection.
2. **Application adapters** — Blender today; future applications only after a
   real integration proves the shared contract.
3. **Capabilities** — small typed operations implemented by an adapter.
4. **Workflow or policy packs** — compositions and domain rules such as Geometry
   Nodes conduct, NO3D development checks, or SOLVET integration.

Rules for future commands:

- Do not add product, entitlement, pricing, or publication policy to Agent Bridge.
- Do not duplicate a stable native Blender CLI operation; invoke it and record it.
- Prefer named capabilities over repeating arbitrary Python snippets.
- Keep application-specific nouns under the application namespace.
- Keep Core independent of Joe-specific paths and NO3D-specific rules.
- Require structured results before exposing a capability as a CLI command.
- Treat a UI observation, source check, live read-back, and evaluated result as
  distinct evidence.
- Preserve existing no-argument MCP serving until a deliberate breaking release.

## Deferred beyond v0

The following are intentionally not part of the initial implementation:

- general workflow execution;
- node-graph mutation;
- supervised Blender process restart and reconnection;
- extension package reinstall and rollback;
- live registration repair policies;
- non-Blender adapters; and
- SOLVET-specific commands or product judgment.

These are expected directions, not promised v0 behavior. Each should enter only
with a typed capability, focused documentation, tests, and acceptance evidence.
