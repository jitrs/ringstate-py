from __future__ import annotations

from uuid import UUID as _UUID


from dataclasses import dataclass






MODULE_NAME: str
PACKAGE_NAME: str
PACKAGE_VERSION: str | None

@dataclass(frozen=True, slots=True)
class CompileOptions:
    """Compilation options for a RingState script."""
    fast_math: bool
    opt_iter_limit: int | None
    opt_node_limit: int | None



@dataclass(frozen=True, slots=True)
class FfiError:
    """Error returned across the language binding boundary."""
    message: str


class FfiErrorException(RuntimeError):
    error: FfiError
    def __init__(self, error: FfiError) -> None: ...



@dataclass(frozen=True, slots=True)
class LspCompletionItem:
    """Autocomplete suggestion returned by `lsp_complete`."""
    label: str
    kind: int
    """Matches LSP CompletionItemKind (2=Method, 3=Function, 5=Field, 6=Variable, 14=Keyword)."""
    detail: str
    documentation: str
    insert_text: str



@dataclass(frozen=True, slots=True)
class LspDiagnostic:
    """Structured diagnostic returned by `lsp_analyze`."""
    code: str
    severity: int
    """1=Error, 2=Warning, 3=Information, 4=Hint (matches LSP DiagnosticSeverity)."""
    start_byte: int
    end_byte: int
    line: int
    """1-based line number."""
    col: int
    """1-based column number."""
    message: str
    hint: str | None



@dataclass(frozen=True, slots=True)
class LspHover:
    """Hover documentation returned by `lsp_hover`."""
    contents_markdown: str
    start_byte: int
    end_byte: int



@dataclass(frozen=True, slots=True)
class LspOperatorDoc:
    """Declarative operator documentation entry returned by `lsp_list_operators`."""
    name: str
    aliases: list[str]
    category: str
    signature: str
    summary: str
    over_policy: str
    streaming: str
    parameters: list[LspParamInfo]



@dataclass(frozen=True, slots=True)
class LspParamInfo:
    """Parameter metadata inside [`LspSignatureHelp`]."""
    label: str
    documentation: str



@dataclass(frozen=True, slots=True)
class LspSignatureHelp:
    """Signature help returned by `lsp_signature_help`."""
    label: str
    documentation: str
    parameters: list[LspParamInfo]
    active_parameter: int





class BatchEngine:
    """Native batch evaluation engine for full multi-entity time-series and cross-sectional tables."""
    _handle: int

    def __init__(self) -> None: ...

    @classmethod
    def _from_handle(cls, handle: int) -> "BatchEngine": ...
    def __del__(self) -> None: ...
    @classmethod
    def build(cls, plan: Plan) -> "BatchEngine":
        """Instantiate a [`BatchEngine`] from a compiled [`Plan`]."""
    @classmethod
    def compile(cls, script: str, options: CompileOptions | None) -> "BatchEngine":
        """Compile a RingState script (declaring `schema { ... }`, `key entity`, and `key time`)
        into a [`BatchEngine`].
        """
    def eval(self, ipc_bytes: bytes) -> bytes:
        """Evaluate the compiled plan over an Arrow IPC stream buffer in batch mode."""
    def input_schema_ipc(self) -> bytes:
        """Minimal required input schema serialized as a 0-row Arrow IPC stream."""
    def output_schema_ipc(self) -> bytes:
        """Output schema serialized as a 0-row Arrow IPC stream."""
    def entity_col(self) -> str:
        """Configured entity grouping column name."""
    def time_col(self) -> str:
        """Configured timestamp column name."""
    def plan(self) -> Plan:
        """Return a reusable [`Plan`] handle sharing the compiled execution graph."""



class LiveEngine:
    """Stateful live evaluator supporting single-entity `put` previews
    and cross-section `commit` / `commit_at` commits.
    """
    _handle: int

    def __init__(self) -> None: ...

    @classmethod
    def _from_handle(cls, handle: int) -> "LiveEngine": ...
    def __del__(self) -> None: ...
    @classmethod
    def build(cls, plan: Plan) -> "LiveEngine":
        """Instantiate a [`LiveEngine`] from a compiled [`Plan`]."""
    @classmethod
    def compile(cls, script: str, options: CompileOptions | None) -> "LiveEngine":
        """Compile a RingState script (declaring `schema { ... }`, `key entity`, and `key time`)
        into a [`LiveEngine`].
        """
    def put(self, ipc_bytes: bytes) -> bytes:
        """Ingest a single-entity Arrow IPC update for real-time preview
        (cross-section output columns are filled with `null`).
        """
    def commit(self) -> bytes:
        """Seal and align all registered entities at the latest pending timestamp,
        null-padding missing entities, and run the full staged DAG including cross-section ops.
        """
    def commit_at(self, ts: int) -> bytes:
        """Seal and align all registered entities at explicit timestamp `ts`."""
    def step(self, ipc_bytes: bytes) -> bytes:
        """Advance the live engine by `1..K` full cross-section ticks encoded in an Arrow IPC stream.

        Returns an error without mutating state if there is uncommitted `put` data; call `commit` first.
        """
    def num_entities(self) -> int:
        """Number of distinct entities currently tracked in the live engine."""
    def input_schema_ipc(self) -> bytes:
        """Minimal required input schema serialized as a 0-row Arrow IPC stream."""
    def output_schema_ipc(self) -> bytes:
        """Output schema serialized as a 0-row Arrow IPC stream."""
    def entity_col(self) -> str:
        """Configured entity grouping column name."""
    def time_col(self) -> str:
        """Configured timestamp column name."""
    def plan(self) -> Plan:
        """Return a reusable [`Plan`] handle sharing the compiled execution graph."""



class Plan:
    """Compiled RingState execution plan backed by an immutable frozen DAG."""
    _handle: int

    def __init__(self) -> None: ...

    @classmethod
    def _from_handle(cls, handle: int) -> "Plan": ...
    def __del__(self) -> None: ...
    def input_schema_ipc(self) -> bytes:
        """Minimal required input schema serialized as a 0-row Arrow IPC stream."""
    def output_schema_ipc(self) -> bytes:
        """Output schema serialized as a 0-row Arrow IPC stream."""
    def entity_col(self) -> str:
        """Configured entity grouping column name."""
    def time_col(self) -> str:
        """Configured timestamp column name."""
    def is_streaming(self) -> bool:
        """Whether this plan is admissible in [`StreamEngine`] and [`LiveEngine`]."""



class StreamEngine:
    """Stateful incremental streaming evaluator supporting `1..K` full cross-section ticks per `step`."""
    _handle: int

    def __init__(self) -> None: ...

    @classmethod
    def _from_handle(cls, handle: int) -> "StreamEngine": ...
    def __del__(self) -> None: ...
    @classmethod
    def build(cls, plan: Plan) -> "StreamEngine":
        """Instantiate a [`StreamEngine`] from a compiled [`Plan`]."""
    @classmethod
    def compile(cls, script: str, options: CompileOptions | None) -> "StreamEngine":
        """Compile a RingState script (declaring `schema { ... }`, `key entity`, and `key time`)
        into a [`StreamEngine`].
        """
    def step(self, ipc_bytes: bytes) -> bytes:
        """Advance the streaming engine by `1..K` full cross-section ticks encoded in an Arrow IPC stream."""
    def input_schema_ipc(self) -> bytes:
        """Minimal required input schema serialized as a 0-row Arrow IPC stream."""
    def output_schema_ipc(self) -> bytes:
        """Output schema serialized as a 0-row Arrow IPC stream."""
    def entity_col(self) -> str:
        """Configured entity grouping column name."""
    def time_col(self) -> str:
        """Configured timestamp column name."""
    def plan(self) -> Plan:
        """Return a reusable [`Plan`] handle sharing the compiled execution graph."""





def compile(script: str, options: CompileOptions | None) -> Plan:
    """Compile a RingState script (declaring `schema { ... }`, `key entity`, and `key time`)
    into a reusable [`Plan`].
    """
def lsp_analyze(script: str) -> list[LspDiagnostic]:
    """Analyze a RingState DSL script (declaring `schema { ... }`, `key entity`, and `key time`)
    and return all diagnostics.
    """
def lsp_complete(script: str, byte_offset: int) -> list[LspCompletionItem]:
    """Compute context-aware autocomplete suggestions at a UTF-8 byte offset."""
def lsp_hover(script: str, byte_offset: int) -> LspHover | None:
    """Compute hover documentation at a UTF-8 byte offset."""
def lsp_list_operators() -> list[LspOperatorDoc]:
    """Export the complete catalog of RingState DSL operators and their parameter specs."""
def lsp_signature_help(script: str, byte_offset: int) -> LspSignatureHelp | None:
    """Compute active function/method call signature help at a UTF-8 byte offset."""
