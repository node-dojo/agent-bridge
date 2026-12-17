# SPDX-License-Identifier: GPL-3.0-or-later

import hashlib

import pytest

from agent_bridge import cli
from agent_bridge.blender_capabilities import BlenderCapabilities, CapabilityError
from agent_bridge.resolver import Resolver


def _inst(pid=7, port=9880, stem="workbench"):
    return {
        "blender_pid": pid,
        "port": port,
        "host": "localhost",
        "blendfile": f"/work/{stem}.blend",
        "blendfile_stem": stem,
        "blender_version": "5.2.1",
    }


def _resolver(entries=None):
    rows = [_inst()] if entries is None else entries
    return Resolver(instances_fn=lambda: list(rows))


def _args(*values):
    return cli._parser().parse_args(list(values))


def test_instances_returns_canonical_envelope():
    resolver = _resolver()
    payload, exit_code = cli.dispatch(
        _args("instances"), resolver, BlenderCapabilities(resolver, lambda *_: {})
    )
    assert exit_code == 0
    assert payload["schema_version"] == "agent-bridge.operation-result/v0.1"
    assert payload["operation"] == "instances.list"
    assert payload["observations"]["instances"][0]["logical_name"] == "workbench"


def test_capabilities_are_declared_for_resolved_target():
    resolver = _resolver()
    payload, _ = cli.dispatch(
        _args("capabilities", "workbench"),
        resolver,
        BlenderCapabilities(resolver, lambda *_: {}),
    )
    ids = {row["id"] for row in payload["observations"]["capabilities"]}
    assert ids == {
        "blender.python.run",
        "blender.addon.inspect",
        "blender.addon.reload",
        "blender.nodes.inspect",
    }


def test_python_run_binds_script_path_and_digest(tmp_path):
    script = tmp_path / "probe.py"
    script.write_text("result = {'answer': 42}\n", encoding="utf-8")
    sent = {}

    def send(code, strict_json):
        sent["code"] = code
        sent["strict_json"] = strict_json
        return {"status": "ok", "result": {"script_result": {"answer": 42}}}

    capability = BlenderCapabilities(_resolver(), send)
    result = capability.run_python("workbench", str(script))
    assert result["script_path"] == str(script)
    assert result["script_sha256"] == hashlib.sha256(script.read_bytes()).hexdigest()
    assert result["script_result"] == {"answer": 42}
    assert "compile(" in sent["code"]
    assert sent["strict_json"] is False


def test_addon_reload_never_saves_preferences_and_verifies():
    sent = {}

    def send(code, strict_json):
        sent["code"] = code
        return {
            "status": "ok",
            "result": {
                "addon_id": "bl_ext.user_default.example",
                "before": {"enabled": True},
                "after": {"enabled": True, "loaded": True},
                "removed_modules": ["bl_ext.user_default.example"],
                "preferences_saved": False,
                "verified": True,
                "error": "",
            },
        }

    result = BlenderCapabilities(_resolver(), send).reload_addon(
        "workbench", "bl_ext.user_default.example"
    )
    assert result["verified"] is True
    assert "save_userpref" not in sent["code"]
    assert "sys.modules" in sent["code"]
    assert "invalidate_caches" in sent["code"]


@pytest.mark.parametrize(
    "addon_id",
    ("bl_ext.user_default.agent_bridge", "bl_ext.user_default.blender_mcp"),
)
def test_addon_reload_refuses_active_transport(addon_id):
    with pytest.raises(CapabilityError) as exc:
        BlenderCapabilities(_resolver(), lambda *_: {}).reload_addon("workbench", addon_id)
    assert exc.value.code == "transport_reload_refused"


def test_node_inspection_is_read_only_and_structured():
    sent = {}

    def send(code, strict_json):
        sent["code"] = code
        return {
            "status": "ok",
            "result": {
                "tree": {"name": "Geometry Nodes", "node_count": 1, "link_count": 0},
                "nodes": [],
                "links": [],
                "interface": [],
            },
        }

    result = BlenderCapabilities(_resolver(), send).inspect_nodes(
        "workbench", "Geometry Nodes"
    )
    assert result["tree"]["name"] == "Geometry Nodes"
    assert "bpy.data.node_groups.get" in sent["code"]
    assert "nodes.new" not in sent["code"]
    assert "links.new" not in sent["code"]


def test_main_json_usage_error_has_stable_exit_and_reason(capsys):
    exit_code = cli.main(["describe", "--json"])
    captured = capsys.readouterr()
    assert exit_code == 64
    assert '"code": "usage"' in captured.out


def test_runtime_resolver_is_transport_resolver():
    from agent_bridge.bridge_server import RESOLVER

    assert cli.runtime_resolver() is RESOLVER


@pytest.mark.parametrize("argv", ([], ["serve"]))
def test_legacy_no_argument_and_explicit_serve_use_same_server(monkeypatch, argv):
    import agent_bridge.bridge_server as bridge_server

    monkeypatch.setattr(bridge_server, "main", lambda: 23)
    assert cli.main(argv) == 23
