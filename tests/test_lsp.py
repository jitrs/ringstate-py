"""Self-contained LSP & Operator Catalog test suite for ringstate-py.

1:1 isomorphic with packages/ringstate-ts/tests/test_lsp.mjs: covers programmatic
API (analyze, complete, hover, signature_help, list_operators) and live stdio
JSON-RPC 2.0 server roundtrip.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from ringstate import lsp


def test_list_operators_and_programmatic_lsp() -> None:
    ops = lsp.list_operators()
    assert len(ops) >= 90
    names = {op.name for op in ops}
    assert {"rolling_mean", "mean", "rank", "opt_price", "dt_year", "ols_resid"}.issubset(names)
    mad_op = next(op for op in ops if op.name == "mad_winsorize")
    assert [p.label.split(":", 1)[0] for p in mad_op.parameters] == ["x", "n", "k"]

    # Multi-error schema-optional analysis with typo hint + OfflineOnly info
    script = (
        'key entity = "symbol"\n'
        'key time = "timestamp"\n'
        'export a = rolling_maen($close, 5).over("symbol")\n'
        "export b = rolling_mean($close, 5)\n"
        'export lead = lag($close, -1).over("symbol")\n'
    )
    diags = lsp.analyze(script)
    codes = {d.code for d in diags}
    assert {"E203", "E202", "E501"}.issubset(codes)
    typo = next(d for d in diags if d.code == "E203")
    assert typo.hint == "did you mean 'rolling_mean'?"
    offline = next(d for d in diags if d.code == "E501")
    assert offline.severity == 3  # Information

    # Completion with in-script schema (`$`), function prefix, and `.over`
    comp_script = (
        "schema {\n"
        "    timestamp: Int64\n"
        "    symbol: String\n"
        "    close: Float64\n"
        "}\n"
        "export x = $cl"
    )
    col_items = lsp.complete(comp_script, len(comp_script.encode("utf-8")))
    assert [it.label for it in col_items] == ["$close"]

    fn_items = lsp.complete("export x = rolling_m", 20)
    assert any(it.label == "rolling_mean" for it in fn_items)
    over_items = lsp.complete("export x = rolling_mean($close, 5).ov", 37)
    assert [it.label for it in over_items] == ["over"]

    # Hover & Signature Help
    s_opt = "export p = opt_price(true, $s, $k, $t, $r, $q, $v)"
    h = lsp.hover(s_opt, 13)
    assert h is not None and "opt_price" in h.contents_markdown
    sig = lsp.signature_help(s_opt, s_opt.index("$t"))
    assert sig is not None
    assert sig.label.startswith("opt_price(")
    assert sig.active_parameter == 3


def test_stdio_jsonrpc_lsp_roundtrip() -> None:
    def frame(obj: dict) -> bytes:
        body = json.dumps(obj).encode("utf-8")
        return f"Content-Length: {len(body)}\r\n\r\n".encode("ascii") + body

    messages = b"".join(
        [
            frame({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
            frame({"jsonrpc": "2.0", "method": "initialized", "params": {}}),
            frame(
                {
                    "jsonrpc": "2.0",
                    "method": "textDocument/didOpen",
                    "params": {
                        "textDocument": {
                            "uri": "file:///test.txt",
                            "languageId": "plaintext",
                            "version": 1,
                            "text": 'export a = rolling_maen($close, 5).over("symbol")\n',
                        }
                    },
                }
            ),
            frame(
                {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "textDocument/hover",
                    "params": {
                        "textDocument": {"uri": "file:///test.txt"},
                        "position": {"line": 0, "character": 36},
                    },
                }
            ),
            frame({"jsonrpc": "2.0", "id": 3, "method": "shutdown", "params": None}),
            frame({"jsonrpc": "2.0", "method": "exit", "params": None}),
        ]
    )

    env = os.environ.copy()
    pkg_root = str(Path(lsp.__file__).resolve().parents[1])
    env["PYTHONPATH"] = f"{pkg_root}{os.pathsep}{env['PYTHONPATH']}" if env.get("PYTHONPATH") else pkg_root

    proc = subprocess.run(
        [sys.executable, "-m", "ringstate.lsp"],
        input=messages,
        env=env,
        capture_output=True,
        check=True,
    )

    # Parse framed JSON-RPC responses
    raw = proc.stdout
    responses = []
    idx = 0
    while idx < len(raw):
        sep = raw.index(b"\r\n\r\n", idx)
        header = raw[idx:sep].decode("ascii")
        length = int(header.split(":", 1)[1].strip())
        body_start = sep + 4
        responses.append(json.loads(raw[body_start : body_start + length].decode("utf-8")))
        idx = body_start + length

    init_resp = next(r for r in responses if r.get("id") == 1)
    assert init_resp["result"]["serverInfo"]["name"] == "ringstate-lsp"

    diag_notif = next(r for r in responses if r.get("method") == "textDocument/publishDiagnostics")
    assert any(d["code"] == "E203" for d in diag_notif["params"]["diagnostics"])

    hover_resp = next(r for r in responses if r.get("id") == 2)
    assert hover_resp["result"] is not None
    assert ".over(" in hover_resp["result"]["contents"]["value"]


def test_in_script_schema_lsp() -> None:
    valid_script = (
        "schema {\n"
        "    timestamp: Int64\n"
        "    symbol: String\n"
        "    close: Float64\n"
        "}\n"
        'key entity = "symbol"\n'
        'key time = "timestamp"\n'
        'export ma2 = rolling_mean($close, 2).over("symbol")\n'
    )
    assert lsp.analyze(valid_script) == []

    bad_col_script = valid_script + "export bad = $missing_col + 1.0\n"
    diags = lsp.analyze(bad_col_script)
    assert any(d.code == "E301" for d in diags)

    comp_script = (
        "schema {\n"
        "    timestamp: Int64\n"
        "    symbol: String\n"
        "    script_col: Float64\n"
        "}\n"
        'key entity = "symbol"\n'
        'key time = "timestamp"\n'
        "export x = $sc"
    )
    items = lsp.complete(comp_script, len(comp_script.encode("utf-8")))
    assert [it.label for it in items] == ["$script_col"]


def test_stdio_lsp_framing_recovery_and_utf8_crlf() -> None:
    def frame(obj: dict) -> bytes:
        body = json.dumps(obj).encode("utf-8")
        return f"Content-Length: {len(body)}\r\n\r\n".encode("ascii") + body

    # Line-split consistency on bare \r and CRLF + zero-width UTF-8 char advancement
    assert lsp._pos_to_byte_offset("a\rb\nc", 1, 0) == 4
    assert lsp._pos_to_byte_offset("a\r\n中b", 1, 1) == 6
    assert lsp._advance_one_utf8_char("中b".encode(), 0) == 3

    bad_json = b"{bad json"
    messages = b"".join(
        [
            b"X-No-Length: 1\r\n\r\n",
            b"Content-Length: abc\r\n\r\n",
            b"Content-Length: -5\r\n\r\n",
            f"Content-Length: {len(bad_json)}\r\n\r\n".encode("ascii") + bad_json,
            frame({"jsonrpc": "2.0", "id": 10, "method": "initialize", "params": {}}),
            frame(
                {
                    "jsonrpc": "2.0",
                    "method": "textDocument/didOpen",
                    "params": {
                        "textDocument": {
                            "uri": "file:///utf8.txt",
                            "languageId": "plaintext",
                            "version": 1,
                            "text": '# 中文\r\nexport a = rolling_maen($close, 5).over("symbol")\r\n',
                        }
                    },
                }
            ),
            frame({"jsonrpc": "2.0", "id": 11, "method": "shutdown", "params": None}),
            frame({"jsonrpc": "2.0", "method": "exit", "params": None}),
        ]
    )

    env = os.environ.copy()
    pkg_root = str(Path(lsp.__file__).resolve().parents[1])
    env["PYTHONPATH"] = f"{pkg_root}{os.pathsep}{env['PYTHONPATH']}" if env.get("PYTHONPATH") else pkg_root

    proc = subprocess.run(
        [sys.executable, "-m", "ringstate.lsp"],
        input=messages,
        env=env,
        capture_output=True,
        check=True,
    )

    raw = proc.stdout
    responses = []
    idx = 0
    while idx < len(raw):
        sep = raw.index(b"\r\n\r\n", idx)
        header = raw[idx:sep].decode("ascii")
        length = int(header.split(":", 1)[1].strip())
        body_start = sep + 4
        responses.append(json.loads(raw[body_start : body_start + length].decode("utf-8")))
        idx = body_start + length

    assert any(r.get("error", {}).get("code") == -32700 for r in responses)
    init_resp = next(r for r in responses if r.get("id") == 10)
    assert init_resp["result"]["serverInfo"]["name"] == "ringstate-lsp"
    diag_notif = next(r for r in responses if r.get("method") == "textDocument/publishDiagnostics")
    e203 = next(d for d in diag_notif["params"]["diagnostics"] if d["code"] == "E203")
    assert e203["range"]["start"] == {"line": 1, "character": 11}


def test_in_process_lsp_handlers_cover_full_protocol() -> None:
    import io

    out = io.BytesIO()
    documents: dict[str, str] = {}
    state = {"shutdown_requested": False}
    uri = "file:///inproc.txt"

    initial_src = (
        'schema { symbol: String, ts: Int64, close: Float64 }\n'
        'key entity = "symbol"\n'
        'key time = "ts"\n'
        'export a = rolling_mean($close, 5).over("symbol")\n'
    )
    changed_src = (
        'schema { symbol: String, ts: Int64, close: Float64 }\n'
        'key entity = "symbol"\n'
        'key time = "ts"\n'
        'export a = rolling_mean($close, 5)\n'
    )

    for msg in [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "initialized", "params": {}},
        {
            "jsonrpc": "2.0",
            "method": "textDocument/didOpen",
            "params": {"textDocument": {"uri": uri, "text": initial_src}},
        },
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "textDocument/hover",
            "params": {"textDocument": {"uri": uri}, "position": {"line": 3, "character": 14}},
        },
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "textDocument/completion",
            "params": {"textDocument": {"uri": uri}, "position": {"line": 3, "character": 14}},
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "textDocument/signatureHelp",
            "params": {"textDocument": {"uri": uri}, "position": {"line": 3, "character": 25}},
        },
        {
            "jsonrpc": "2.0",
            "method": "textDocument/didChange",
            "params": {
                "textDocument": {"uri": uri},
                "contentChanges": [{"text": changed_src}],
            },
        },
        {
            "jsonrpc": "2.0",
            "method": "textDocument/didClose",
            "params": {"textDocument": {"uri": uri}},
        },
        {"jsonrpc": "2.0", "id": 5, "method": "ringstate/unknownMethod", "params": {}},
        {"jsonrpc": "2.0", "id": 6, "method": "shutdown", "params": None},
    ]:
        lsp._handle_message(msg, out, documents, state)

    raw = out.getvalue()
    responses = []
    idx = 0
    while idx < len(raw):
        sep = raw.index(b"\r\n\r\n", idx)
        length = int(raw[idx:sep].decode("ascii").split(":", 1)[1].strip())
        body_start = sep + 4
        responses.append(json.loads(raw[body_start : body_start + length].decode("utf-8")))
        idx = body_start + length

    by_id = {r["id"]: r for r in responses if "id" in r}
    assert by_id[1]["result"]["serverInfo"]["name"] == "ringstate-lsp"
    assert "rolling_mean" in by_id[2]["result"]["contents"]["value"]
    assert any(it["label"] == "rolling_mean" for it in by_id[3]["result"])
    assert "rolling_mean" in by_id[4]["result"]["signatures"][0]["label"]
    assert by_id[5]["result"] is None
    assert by_id[6]["result"] is None
    assert state["shutdown_requested"] is True
    assert uri not in documents

    diag_notifs = [r for r in responses if r.get("method") == "textDocument/publishDiagnostics"]
    assert len(diag_notifs) == 3
    assert diag_notifs[0]["params"]["diagnostics"] == []
    assert any(d["code"] == "E202" for d in diag_notifs[1]["params"]["diagnostics"])
    assert diag_notifs[2]["params"]["diagnostics"] == []
