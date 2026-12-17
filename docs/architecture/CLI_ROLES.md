# CLI roles: Blender, Agent Bridge, and SOLVET

Status: accepted high-level ownership decision.

This document assigns primary responsibility among the three command surfaces.
It is an ownership guide, not a claim that every named command already exists.

## One-line distinction

- **Blender CLI operates a Blender process or durable Blender file/package.**
- **Agent Bridge operates named live creative-application sessions.**
- **SOLVET operates durable product identity, validation, transactions, releases,
  and destination consequences.**

The command that owns the consequence orchestrates. The other CLIs remain
executors or evidence providers rather than duplicating the owning policy.

## Blender CLI

Blender's native CLI is the execution substrate for work that begins with a
new process or a durable Blender input. It owns:

- opening a `.blend` in a foreground or background process;
- factory-startup and controlled-profile execution;
- rendering and animation playback;
- Python file/expression execution in a spawned Blender;
- native extension build and validation commands;
- native asset-library listing generation; and
- Blender's process, logging, exit-code, and environment semantics.

Agent Bridge or SOLVET may invoke Blender CLI, but should not reimplement these
native mechanics. A convenience wrapper must still identify Blender as the
executor and preserve its output and exit status in the resulting receipt.

## Agent Bridge CLI

Agent Bridge is the development and control plane for live creative-application
sessions, beginning with Blender. It owns:

- discovering and addressing live instances without assuming a port;
- maintaining logical target continuity across saves, reloads, and restarts;
- inspecting and modifying unsaved application state;
- live-session save, reopen, revert, and supervised restart operations;
- Blender Python execution and development lifecycle operations;
- add-on reload, repair, live reinstall, and registration verification;
- node-graph inspection and bounded read/write operations;
- before/after observations, structured errors, and execution receipts; and
- application adapters and capability discovery for future expansion.

Agent Bridge does not decide what a product is, whether it may be released, or
what access a customer receives. It provides trustworthy live-application
operations and evidence to callers that own those decisions.

## SOLVET CLI

SOLVET is the durable consequence control plane. It owns:

- product-folder observation and normalized identity;
- consequence-based validation and semantic planning;
- digest-bound local apply, rollback, recovery, and history;
- artifact and release verification across evidence sources;
- customer-manifest and entitlement-aware projections; and
- destination publication adapters and their reviewed plans and receipts.

SOLVET may ask Agent Bridge to inspect or update a named live Blender and may
ask Blender CLI to validate a saved artifact in isolation. SOLVET binds those
results to durable source and policy digests and decides whether the combined
evidence permits a product consequence.

## Ownership test

Before adding a command, ask these questions in order:

1. Is it fundamentally starting Blender or processing a durable Blender
   file/package in a new process? Blender CLI owns the execution.
2. Is it fundamentally addressing, inspecting, or modifying an already-running
   creative application? Agent Bridge owns the operation.
3. Is it fundamentally assigning durable meaning or permitting a product,
   access, release, or publication consequence? SOLVET owns the decision.
4. Does it cross boundaries? The consequence owner orchestrates and records the
   other tools as explicit executors or evidence sources.

## Worked ownership examples

| Operation | Primary owner | Delegation |
|---|---|---|
| Render a saved `.blend` | Blender CLI | None required |
| Build or cleanly validate an extension ZIP | Blender CLI | SOLVET may orchestrate and bind the result |
| List or describe open Blender instances | Agent Bridge | Blender adapter |
| Inspect an unsaved node tree | Agent Bridge | Blender adapter |
| Reload an add-on in a named live Blender | Agent Bridge | Native Blender Python APIs |
| Reinstall an extension into a named live Blender | Agent Bridge | Blender CLI performs clean package validation first |
| Reopen or restart a named live Blender | Agent Bridge | External supervisor and native Blender process launch |
| Normalize artifact/product identity | SOLVET | May consume Agent Bridge observations |
| Verify a release | SOLVET | Blender CLI for isolated checks; Agent Bridge for live checks |
| Publish to R2, Gumroad, or a site | SOLVET adapter | Neither Blender nor Agent Bridge owns publication policy |

## Independence rule

Blender authoring must remain possible without SOLVET. Agent Bridge must remain
useful without SOLVET or NO3D. SOLVET must be able to validate durable artifacts
without requiring a live Blender. Integration adds evidence and convenience; it
must not turn one layer into an undeclared runtime dependency of another.
