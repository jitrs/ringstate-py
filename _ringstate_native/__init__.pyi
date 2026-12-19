from __future__ import annotations

from uuid import UUID as _UUID


from dataclasses import dataclass






MODULE_NAME: str
PACKAGE_NAME: str
PACKAGE_VERSION: str | None

@dataclass(frozen=True, slots=True)
class CompileOptions:
    """Compilation options exported as a BoltFFI value record."""
    fast_math: bool
    egg_iter_limit: int | None
    egg_node_limit: int | None
    entity_col: str | None
    time_col: str | None



@dataclass(frozen=True, slots=True)
class FfiError:
    """Error returned across the BoltFFI boundary."""
    message: str


class FfiErrorException(RuntimeError):
    error: FfiError
    def __init__(self, error: FfiError) -> None: ...





class BatchEngine:
    """Native-only batch evaluation engine backed by Polars + `ringstate-ops`."""
    _handle: int

    def __init__(self) -> None: ...

    @classmethod
    def _from_handle(cls, handle: int) -> "BatchEngine": ...
    def __del__(self) -> None: ...
    @classmethod
    def build(cls, plan: Plan) -> "BatchEngine":
        """Instantiate a [`BatchEngine`] from a compiled [`Plan`]."""
    @classmethod
    def compile(cls, script: str, schema_ipc: bytes, options: CompileOptions | None) -> "BatchEngine":
        """Compile a RingState script against an Arrow IPC schema stream into a [`BatchEngine`]."""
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
    def explain(self) -> str:
        """Deterministic human-readable explanation of the staged execution plan."""



class LiveEngine:
    """Stateful Semantic-B live-table evaluator supporting 1-entity `put` previews
    and null-padded cross-section `flush` / `flush_at`.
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
    def compile(cls, script: str, schema_ipc: bytes, options: CompileOptions | None) -> "LiveEngine":
        """Compile a RingState script against an Arrow IPC schema stream into a [`LiveEngine`]."""
    def put(self, ipc_bytes: bytes) -> bytes:
        """Ingest a 1-row single-entity Arrow IPC update with Semantic-B intra-bar revision
        preview (cross-section output columns are filled with `null`).
        """
    def flush(self) -> bytes:
        """Seal and align all registered entities at the latest pending timestamp,
        null-padding missing entities, and run the full staged DAG including cross-section ops.
        """
    def flush_at(self, ts: int) -> bytes:
        """Seal and align all registered entities at explicit timestamp `ts`."""
    def step(self, ipc_bytes: bytes) -> bytes:
        """Advance the live engine by `1..K` full cross-section ticks encoded in an Arrow IPC stream.

        Returns an error without mutating state if there is uncommitted `put` data; call `flush` first.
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
    def explain(self) -> str:
        """Deterministic human-readable explanation of the staged execution plan."""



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
    def explain(self) -> str:
        """Deterministic human-readable explanation of the staged execution plan."""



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
    def compile(cls, script: str, schema_ipc: bytes, options: CompileOptions | None) -> "StreamEngine":
        """Compile a RingState script against an Arrow IPC schema stream into a [`StreamEngine`]."""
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
    def explain(self) -> str:
        """Deterministic human-readable explanation of the staged execution plan."""





def compile(script: str, schema_ipc: bytes, options: CompileOptions | None) -> Plan:
    """Compile a RingState script against an Arrow IPC schema stream into a reusable [`Plan`]."""
