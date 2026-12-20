"""RingState DSL Language Service API and zero-dependency stdio LSP server.

All analysis, completion, hover, signature help, and operator catalog queries
are powered directly by the compiled Rust core via native FFI.

Usage (CLI):
    ringstate-lsp
    python -m ringstate.lsp

Usage (Programmatic):
    from ringstate import lsp
    diags = lsp.analyze('export x = MAEN($close, 5).over("symbol")')
"""

from __future__ import annotations

import json
import re
import sys
from typing import Any

import _ringstate_native as _ffi

LspDiagnostic = _ffi.LspDiagnostic
LspCompletionItem = _ffi.LspCompletionItem
LspHover = _ffi.LspHover
LspParamInfo = _ffi.LspParamInfo
LspSignatureHelp = _ffi.LspSignatureHelp
LspOperatorDoc = _ffi.LspOperatorDoc

__all__ = [
    "LspCompletionItem",
    "LspDiagnostic",
    "LspHover",
    "LspOperatorDoc",
    "LspParamInfo",
    "LspSignatureHelp",
    "analyze",
    "complete",
    "hover",
    "list_operators",
    "main",
    "signature_help",
]


def analyze(script: str) -> list[LspDiagnostic]:
    """Analyze a RingState DSL script (with in-script schema and keys) and return all diagnostics."""
    return list(_ffi.lsp_analyze(script))


def complete(script: str, byte_offset: int) -> list[LspCompletionItem]:
    """Return context-aware autocomplete items at UTF-8 byte_offset."""
    return list(_ffi.lsp_complete(script, int(byte_offset)))


def hover(script: str, byte_offset: int) -> LspHover | None:
    """Return Markdown hover documentation at UTF-8 byte_offset, if any."""
    return _ffi.lsp_hover(script, int(byte_offset))


def signature_help(script: str, byte_offset: int) -> LspSignatureHelp | None:
    """Return active call signature help at UTF-8 byte_offset, if any."""
    return _ffi.lsp_signature_help(script, int(byte_offset))


def list_operators() -> list[LspOperatorDoc]:
    """Return the complete declarative catalog of RingState DSL operators."""
    return list(_ffi.lsp_list_operators())


# ---------------------------------------------------------------------------
# Zero-dependency stdio JSON-RPC 2.0 Language Server
# ---------------------------------------------------------------------------


_CONTENT_LENGTH_RE = re.compile(r"^[0-9]+$")


def _pos_to_byte_offset(text: str, line: int, character: int) -> int:
    if line < 0:
        return 0
    lines = text.split("\n")
    if line >= len(lines):
        return len(text.encode("utf-8"))
    byte_off = sum(len(part.encode("utf-8")) + 1 for part in lines[:line])
    line_str = lines[line].removesuffix("\r")
    utf16_count = 0
    for ch in line_str:
        if utf16_count >= character:
            break
        utf16_count += 2 if ord(ch) > 0xFFFF else 1
        byte_off += len(ch.encode("utf-8"))
    return byte_off


def _byte_offset_to_pos(text: str, byte_offset: int) -> dict[str, int]:
    raw = text.encode("utf-8")[: max(0, byte_offset)]
    prefix = raw.decode("utf-8", errors="ignore")
    parts = prefix.split("\n")
    line = len(parts) - 1
    last_line = parts[-1].removesuffix("\r")
    col = sum(2 if ord(ch) > 0xFFFF else 1 for ch in last_line)
    return {"line": line, "character": col}


def _advance_one_utf8_char(raw_bytes: bytes, offset: int) -> int:
    if offset < 0:
        return 0
    if offset >= len(raw_bytes):
        return len(raw_bytes)
    pos = offset + 1
    while pos < len(raw_bytes) and (raw_bytes[pos] & 0xC0) == 0x80:
        pos += 1
    return pos


def _read_exact(stream: Any, length: int) -> bytes | None:
    chunks: list[bytes] = []
    remaining = length
    while remaining > 0:
        chunk = stream.read(remaining)
        if not chunk:
            return None
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def _read_message_body(stream: Any) -> bytes | None:
    while True:
        headers: dict[str, str] = {}
        saw_header = False
        while True:
            line = stream.readline()
            if not line:
                return None
            decoded = line.decode("ascii", errors="ignore").strip()
            if not decoded:
                break
            saw_header = True
            if ":" in decoded:
                k, v = decoded.split(":", 1)
                headers[k.strip().lower()] = v.strip()
        if not saw_header:
            continue
        raw_len = headers.get("content-length")
        if raw_len is None or _CONTENT_LENGTH_RE.fullmatch(raw_len) is None:
            continue
        length = int(raw_len)
        if length < 0:
            continue
        body = _read_exact(stream, length)
        if body is None or len(body) < length:
            return None
        return body


def _write_message(stream: Any, payload: dict[str, Any]) -> None:
    encoded = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    header = f"Content-Length: {len(encoded)}\r\n\r\n".encode("ascii")
    stream.write(header + encoded)
    stream.flush()


def _publish_diagnostics(out_stream: Any, uri: str, text: str) -> None:
    diags = analyze(text)
    raw_bytes = text.encode("utf-8")
    lsp_diags = []
    for d in diags:
        end_byte = (
            d.end_byte if d.end_byte > d.start_byte else _advance_one_utf8_char(raw_bytes, d.start_byte)
        )
        start = _byte_offset_to_pos(text, d.start_byte)
        end = _byte_offset_to_pos(text, end_byte)
        msg = f"{d.message}\nhint: {d.hint}" if d.hint else d.message
        lsp_diags.append(
            {
                "range": {"start": start, "end": end},
                "severity": d.severity,
                "code": d.code,
                "source": "ringstate",
                "message": msg,
            }
        )
    _write_message(
        out_stream,
        {
            "jsonrpc": "2.0",
            "method": "textDocument/publishDiagnostics",
            "params": {"uri": uri, "diagnostics": lsp_diags},
        },
    )


def _handle_message(
    msg: dict[str, Any],
    out_stream: Any,
    documents: dict[str, str],
    state: dict[str, bool],
) -> None:
    method = msg.get("method")
    msg_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "initialize":
        _write_message(
            out_stream,
            {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "capabilities": {
                        "textDocumentSync": 1,
                        "hoverProvider": True,
                        "completionProvider": {
                            "triggerCharacters": [".", "$"],
                        },
                        "signatureHelpProvider": {
                            "triggerCharacters": ["(", ","],
                        },
                    },
                    "serverInfo": {"name": "ringstate-lsp", "version": "0.1.3"},
                },
            },
        )
    elif method == "initialized":
        return
    elif method == "shutdown":
        state["shutdown_requested"] = True
        _write_message(out_stream, {"jsonrpc": "2.0", "id": msg_id, "result": None})
    elif method == "exit":
        sys.exit(0 if state["shutdown_requested"] else 1)
    elif method == "textDocument/didOpen":
        td = params.get("textDocument") or {}
        uri = td.get("uri", "")
        text = td.get("text", "")
        documents[uri] = text
        _publish_diagnostics(out_stream, uri, text)
    elif method == "textDocument/didChange":
        td = params.get("textDocument") or {}
        uri = td.get("uri", "")
        changes = params.get("contentChanges") or []
        if changes:
            text = changes[-1].get("text", "")
            documents[uri] = text
            _publish_diagnostics(out_stream, uri, text)
    elif method == "textDocument/didClose":
        td = params.get("textDocument") or {}
        uri = td.get("uri", "")
        documents.pop(uri, None)
        _write_message(
            out_stream,
            {
                "jsonrpc": "2.0",
                "method": "textDocument/publishDiagnostics",
                "params": {"uri": uri, "diagnostics": []},
            },
        )
    elif method == "textDocument/completion":
        td = params.get("textDocument") or {}
        pos = params.get("position") or {}
        text = documents.get(td.get("uri", ""), "")
        off = _pos_to_byte_offset(text, int(pos.get("line", 0)), int(pos.get("character", 0)))
        items = [
            {
                "label": it.label,
                "kind": it.kind,
                "detail": it.detail,
                "documentation": it.documentation,
                "insertText": it.insert_text,
            }
            for it in complete(text, off)
        ]
        _write_message(out_stream, {"jsonrpc": "2.0", "id": msg_id, "result": items})
    elif method == "textDocument/hover":
        td = params.get("textDocument") or {}
        pos = params.get("position") or {}
        text = documents.get(td.get("uri", ""), "")
        off = _pos_to_byte_offset(text, int(pos.get("line", 0)), int(pos.get("character", 0)))
        h = hover(text, off)
        result = (
            {
                "contents": {"kind": "markdown", "value": h.contents_markdown},
                "range": {
                    "start": _byte_offset_to_pos(text, h.start_byte),
                    "end": _byte_offset_to_pos(text, h.end_byte),
                },
            }
            if h is not None
            else None
        )
        _write_message(out_stream, {"jsonrpc": "2.0", "id": msg_id, "result": result})
    elif method == "textDocument/signatureHelp":
        td = params.get("textDocument") or {}
        pos = params.get("position") or {}
        text = documents.get(td.get("uri", ""), "")
        off = _pos_to_byte_offset(text, int(pos.get("line", 0)), int(pos.get("character", 0)))
        sig = signature_help(text, off)
        result = (
            {
                "signatures": [
                    {
                        "label": sig.label,
                        "documentation": sig.documentation,
                        "parameters": [
                            {"label": p.label, "documentation": p.documentation}
                            for p in sig.parameters
                        ],
                    }
                ],
                "activeSignature": 0,
                "activeParameter": sig.active_parameter,
            }
            if sig is not None
            else None
        )
        _write_message(out_stream, {"jsonrpc": "2.0", "id": msg_id, "result": result})
    elif msg_id is not None:
        _write_message(out_stream, {"jsonrpc": "2.0", "id": msg_id, "result": None})


def main() -> None:
    """Run the RingState stdio JSON-RPC 2.0 Language Server."""
    in_stream = sys.stdin.buffer
    out_stream = sys.stdout.buffer
    documents: dict[str, str] = {}
    state = {"shutdown_requested": False}

    while True:
        body = _read_message_body(in_stream)
        if body is None:
            break
        try:
            msg = json.loads(body.decode("utf-8"))
            if not isinstance(msg, dict):
                raise TypeError("JSON-RPC message must be an object")
        except (UnicodeDecodeError, ValueError, TypeError):
            _write_message(
                out_stream,
                {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": "Parse error"},
                },
            )
            continue
        msg_id = msg.get("id")
        try:
            _handle_message(msg, out_stream, documents, state)
        except Exception as exc:  # noqa: BLE001 - top-level JSON-RPC boundary returns -32603
            if msg_id is not None:
                _write_message(
                    out_stream,
                    {
                        "jsonrpc": "2.0",
                        "id": msg_id,
                        "error": {"code": -32603, "message": str(exc)},
                    },
                )


if __name__ == "__main__":
    main()
