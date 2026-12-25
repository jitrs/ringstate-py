from __future__ import annotations

from uuid import UUID as _UUID


from dataclasses import dataclass



from enum import IntEnum





MODULE_NAME: str
PACKAGE_NAME: str
PACKAGE_VERSION: str | None

@dataclass(frozen=True, slots=True)
class CompileOptions:
    """Compilation options for a RingState script."""
    fast_math: bool
    opt_iter_limit: int | None
    opt_node_limit: int | None
    consts: list[FfiConstEntry]



@dataclass(frozen=True, slots=True)
class FfiConstEntry:
    """Named compile-time constant entry passed in [`CompileOptions::consts`]."""
    name: str
    value: FfiConstValue



@dataclass(frozen=True, slots=True)
class FfiError:
    """Error returned across the language binding boundary."""
    message: str


class FfiErrorException(RuntimeError):
    error: FfiError
    def __init__(self, error: FfiError) -> None: ...



@dataclass(frozen=True, slots=True)
class FfiLeanVerification:
    """Formal Lean 4 verification result returned by [`Plan::verify_lean`]."""
    passed: bool
    issues: list[str]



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



@dataclass(frozen=True, slots=True)
class RowFieldSpec:
    """Single field descriptor in [`RowLayout`]."""
    name: str
    kind: RowFieldKind



@dataclass(frozen=True, slots=True)
class RowLayout:
    """Authoritative frozen-schema single-row wire layout exported by [`crate::LiveEngine`]."""
    layout_id: int
    entity_idx: int
    time_idx: int
    input_fields: list[RowFieldSpec]
    output_fields: list[RowFieldSpec]




class FfiConstValue:
    """Externally supplied compile-time constant value across the FFI boundary."""
    pass


@dataclass(frozen=True, slots=True)
class FfiConstValueInt(FfiConstValue):
    field_0: int


@dataclass(frozen=True, slots=True)
class FfiConstValueUInt(FfiConstValue):
    field_0: int


@dataclass(frozen=True, slots=True)
class FfiConstValueFloat(FfiConstValue):
    field_0: float


@dataclass(frozen=True, slots=True)
class FfiConstValueBool(FfiConstValue):
    field_0: bool


@dataclass(frozen=True, slots=True)
class FfiConstValueString(FfiConstValue):
    field_0: str


@dataclass(frozen=True, slots=True)
class FfiConstValueDecimal(FfiConstValue):
    field_0: str


@dataclass(frozen=True, slots=True)
class FfiConstValueDate(FfiConstValue):
    field_0: int


@dataclass(frozen=True, slots=True)
class FfiConstValueTime(FfiConstValue):
    field_0: int


@dataclass(frozen=True, slots=True)
class FfiConstValueIntList(FfiConstValue):
    field_0: list[int]


@dataclass(frozen=True, slots=True)
class FfiConstValueFloatList(FfiConstValue):
    field_0: list[float]


@dataclass(frozen=True, slots=True)
class FfiConstValueStringList(FfiConstValue):
    field_0: list[str]




class RowFieldKind(IntEnum):
    """Fixed-width or UTF-8 field kind in the frozen-schema single-row wire codec."""
    BOOL = 0
    INT8 = 1
    INT16 = 2
    INT32 = 3
    INT64 = 4
    U_INT8 = 5
    U_INT16 = 6
    U_INT32 = 7
    U_INT64 = 8
    FLOAT32 = 9
    FLOAT64 = 10
    DATE = 11
    TIME = 12
    DATETIME_MS = 13
    DATETIME_US = 14
    DATETIME_NS = 15
    DURATION_MS = 16
    DURATION_US = 17
    DURATION_NS = 18
    STRING = 19
    CATEGORICAL = 20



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
    def row_layout(self) -> RowLayout | None:
        """Internal: export the frozen-schema single-row binary wire layout, or `None`
        if the schema uses types that remain on the Arrow IPC path.
        """
    def put_row_wire(self, row_bytes: bytes, return_ipc: bool) -> bytes:
        """Internal: ingest a single-entity row encoded in the frozen-schema binary wire format.

        When `return_ipc` is `true`, returns an Arrow IPC stream (using the cached output schema);
        when `false`, returns the 1-row output encoded in the same compact binary wire format.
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
    def dumps(self) -> bytes:
        """Serialize all committed live-engine state to a byte-deterministic binary snapshot."""
    def loads(self, bytes: bytes) -> None:
        """Atomically validate and restore live-engine state from a committed binary snapshot."""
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
    def verify_lean(self) -> FfiLeanVerification:
        """Formally verify this compiled plan (DAG acyclicity, strict typing, and PIT causality)
        using the embedded pure-Rust Lean 4 kernel (`nanoda_lib`).
        """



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
    def dumps(self) -> bytes:
        """Serialize all committed streaming state to a byte-deterministic binary snapshot."""
    def loads(self, bytes: bytes) -> None:
        """Atomically validate and restore streaming state from a binary snapshot."""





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
