"""Pure-Arrow Python facade over the BoltFFI-generated RingState native module."""

from __future__ import annotations

from collections.abc import Callable, Mapping
import ctypes
import dataclasses
import io
from typing import Any

import pyarrow as pa

import _ringstate_native as _ffi

RingStateError = _ffi.FfiErrorException

__all__ = [
    "BatchEngine",
    "LiveEngine",
    "Plan",
    "RingStateError",
    "StreamEngine",
    "batch",
    "compile",
    "live",
    "stream",
]


def _make_options(
    *,
    entity_col: str | None = None,
    time_col: str | None = None,
    fast_math: bool = False,
    egg_iter_limit: int | None = None,
    egg_node_limit: int | None = None,
) -> _ffi.CompileOptions:
    return _ffi.CompileOptions(
        fast_math=fast_math,
        egg_iter_limit=egg_iter_limit,
        egg_node_limit=egg_node_limit,
        entity_col=entity_col,
        time_col=time_col,
    )


def _schema_to_ipc(schema: Any) -> bytes:
    if isinstance(schema, pa.Schema):
        pa_schema = schema
    elif isinstance(schema, (pa.Table, pa.RecordBatch)):
        pa_schema = schema.schema
    elif type(schema).__module__.startswith("polars") and type(schema).__name__ == "Schema":
        import polars as pl

        pa_schema = pl.DataFrame(schema=schema).to_arrow().schema
    elif hasattr(schema, "to_arrow"):
        pa_schema = schema.to_arrow().schema
    else:
        raise TypeError(
            f"Expected pyarrow.Schema, polars.Schema, or Arrow/Polars table, got {type(schema).__name__}"
        )
    sink = pa.BufferOutputStream()
    with pa.ipc.new_stream(sink, pa_schema):
        pass
    return sink.getvalue().to_pybytes()


def _decode_bytes_values(values: Any) -> list[Any]:
    return [
        v.decode("utf-8") if isinstance(v, (bytes, bytearray)) else v
        for v in values
    ]


def _column_to_arrow_array(col: Any, field: pa.Field) -> pa.Array:
    if isinstance(col, pa.Array):
        return col if col.type == field.type else col.cast(field.type)
    if _is_string_arrow_type(field.type):
        kind = getattr(getattr(col, "dtype", None), "kind", None)
        if kind == "S":
            return pa.array(_decode_bytes_values(col.tolist()), type=field.type)
        if kind == "O" and callable(getattr(col, "tolist", None)):
            vals = col.tolist()
            if any(isinstance(v, (bytes, bytearray)) for v in vals):
                return pa.array(_decode_bytes_values(vals), type=field.type)
            return pa.array(vals, type=field.type)
        if kind is None:
            tolist = getattr(col, "tolist", None)
            vals = tolist() if callable(tolist) else col
            if isinstance(vals, (list, tuple)) and any(
                isinstance(v, (bytes, bytearray)) for v in vals
            ):
                return pa.array(_decode_bytes_values(vals), type=field.type)
            return pa.array(vals, type=field.type)
    try:
        return pa.array(col, type=field.type)
    except (TypeError, pa.ArrowInvalid):
        tolist = getattr(col, "tolist", None)
        if callable(tolist):
            return pa.array(tolist(), type=field.type)
        raise


def _structured_array_to_table(data: Any, input_schema: pa.Schema) -> pa.Table:
    ndim = getattr(data, "ndim", None)
    if ndim != 1:
        raise ValueError(
            f"Expected a 1D structured array, got ndim={ndim}, shape={getattr(data, 'shape', None)}"
        )
    names = data.dtype.names
    schema_fields = {field.name: field for field in input_schema}
    unknown = [name for name in names if name not in schema_fields]
    if unknown:
        raise ValueError(
            f"Unknown column(s) in structured array: {unknown}. "
            f"Expected columns in input_schema: {list(schema_fields)}"
        )
    fields = [schema_fields[name] for name in names]
    arrays = [_column_to_arrow_array(data[name], schema_fields[name]) for name in names]
    return pa.Table.from_arrays(arrays, schema=pa.schema(fields))


def _mapping_to_table(data: Mapping[str, Any], input_schema: pa.Schema) -> pa.Table:
    if not data:
        raise ValueError("Columnar mapping input cannot be empty")
    schema_fields = {field.name: field for field in input_schema}
    unknown = [k for k in data if k not in schema_fields]
    if unknown:
        raise ValueError(
            f"Unknown column(s) in columnar mapping: {unknown}. "
            f"Expected columns in input_schema: {list(schema_fields)}"
        )
    fields: list[pa.Field] = []
    arrays: list[pa.Array] = []
    expected_len: int | None = None
    for name, col in data.items():
        field = schema_fields[name]
        arr = _column_to_arrow_array(col, field)
        if expected_len is None:
            expected_len = len(arr)
        elif len(arr) != expected_len:
            raise ValueError(
                f"All columns in columnar mapping must have the same length: "
                f"column {name!r} has length {len(arr)}, expected {expected_len}"
            )
        fields.append(field)
        arrays.append(arr)
    return pa.Table.from_arrays(arrays, schema=pa.schema(fields))


def _table_to_ipc(
    data: Any,
    get_input_schema: Callable[[], pa.Schema] | None = None,
) -> bytes:
    if isinstance(data, pa.RecordBatch):
        sink = pa.BufferOutputStream()
        with pa.ipc.new_stream(sink, data.schema) as writer:
            writer.write_batch(data)
        return sink.getvalue().to_pybytes()
    if isinstance(data, pa.Table):
        sink = pa.BufferOutputStream()
        with pa.ipc.new_stream(sink, data.schema) as writer:
            writer.write_table(data)
        return sink.getvalue().to_pybytes()
    if hasattr(data, "write_ipc_stream"):
        buf = io.BytesIO()
        data.write_ipc_stream(buf)
        return buf.getvalue()
    if hasattr(data, "__arrow_c_stream__"):
        return _table_to_ipc(pa.table(data))
    if hasattr(data, "to_arrow"):
        return _table_to_ipc(data.to_arrow())
    if (
        type(data).__module__.startswith("pandas")
        and hasattr(data, "columns")
        and hasattr(data, "dtypes")
    ):
        return _table_to_ipc(pa.Table.from_pandas(data, preserve_index=False))
    dtype = getattr(data, "dtype", None)
    if dtype is not None:
        names = getattr(dtype, "names", None)
        if names:
            if get_input_schema is None:
                raise TypeError("input_schema is required to convert structured array input")
            return _table_to_ipc(_structured_array_to_table(data, get_input_schema()))
        raise TypeError(
            "Unsupported unnamed NumPy/array input (dtype.names is None). "
            "Pass a 1D structured ndarray or a columnar dict[str, ndarray] instead."
        )
    if isinstance(data, Mapping):
        if get_input_schema is None:
            raise TypeError("input_schema is required to convert columnar mapping input")
        return _table_to_ipc(_mapping_to_table(data, get_input_schema()))
    raise TypeError(
        f"Unsupported tabular input type: {type(data).__name__}. "
        "Expected pyarrow.Table/RecordBatch, Polars/Pandas DataFrame, "
        "Arrow PyCapsule (__arrow_c_stream__), 1D NumPy structured ndarray, or columnar Mapping."
    )


def _ipc_to_schema(ipc_bytes: bytes) -> pa.Schema:
    with pa.ipc.open_stream(pa.py_buffer(ipc_bytes)) as reader:
        return reader.schema


def _ipc_to_table(ipc_bytes: bytes) -> pa.Table:
    with pa.ipc.open_stream(pa.py_buffer(ipc_bytes)) as reader:
        return reader.read_all()


def _is_arrow_or_polars_table(obj: Any) -> bool:
    return (
        isinstance(obj, (pa.Table, pa.RecordBatch))
        or hasattr(obj, "write_ipc_stream")
        or hasattr(obj, "__arrow_c_stream__")
        or hasattr(obj, "to_arrow")
    )


def _is_string_arrow_type(dtype: pa.DataType) -> bool:
    return (
        pa.types.is_string(dtype)
        or pa.types.is_large_string(dtype)
        or (hasattr(pa.types, "is_string_view") and pa.types.is_string_view(dtype))
    )


def _extract_row_mapping(row: Any) -> dict[str, Any]:
    if isinstance(row, Mapping):
        return dict(row)
    if isinstance(row, ctypes.Structure):
        return {field_spec[0]: getattr(row, field_spec[0]) for field_spec in row._fields_}
    # Pydantic v2 BaseModel (duck-typed; zero dependency)
    model_dump = getattr(row, "model_dump", None)
    if callable(model_dump):
        dumped = model_dump()
        if isinstance(dumped, Mapping):
            return dict(dumped)
    # Pydantic v1 BaseModel (duck-typed; zero dependency)
    if hasattr(row, "__fields__"):
        dict_fn = getattr(row, "dict", None)
        if callable(dict_fn):
            dumped = dict_fn()
            if isinstance(dumped, Mapping):
                return dict(dumped)
    # Standard-library @dataclass instance
    if dataclasses.is_dataclass(row) and not isinstance(row, type):
        return {f.name: getattr(row, f.name) for f in dataclasses.fields(row)}
    # NamedTuple instance
    if isinstance(row, tuple) and hasattr(row, "_asdict") and callable(row._asdict):
        return dict(row._asdict())
    # NumPy structured record / np.void / 1-row structured ndarray (duck-typed; zero dependency)
    dtype = getattr(row, "dtype", None)
    names = getattr(dtype, "names", None)
    if names:
        ndim = getattr(row, "ndim", 0)
        if ndim > 0:
            if ndim != 1 or len(row) != 1:
                raise ValueError(
                    f"Expected a single-row structured record or 1-row structured array, "
                    f"got ndim={ndim}, shape={getattr(row, 'shape', None)}"
                )
            row = row[0]
        result: dict[str, Any] = {}
        for name in names:
            val = row[name]
            item_fn = getattr(val, "item", None)
            if callable(item_fn):
                val = item_fn()
            result[name] = val
        return result
    raise TypeError(
        f"Unsupported row object type for LiveEngine.put: {type(row).__name__}. "
        "Expected a 1-row pyarrow.Table/RecordBatch, polars.DataFrame, Mapping, "
        "ctypes.Structure, Pydantic BaseModel, dataclass, NamedTuple, or NumPy structured record."
    )


def _row_to_table(row: Any, input_schema: pa.Schema) -> pa.Table:
    raw = _extract_row_mapping(row)
    schema_fields = {field.name: field for field in input_schema}
    unknown = [k for k in raw if k not in schema_fields]
    if unknown:
        raise ValueError(
            f"Unknown column(s) for LiveEngine.put: {unknown}. "
            f"Expected columns in input_schema: {list(schema_fields)}"
        )
    if not raw:
        raise ValueError("Row object for LiveEngine.put cannot be empty")

    fields: list[pa.Field] = []
    arrays: list[pa.Array] = []
    for name, val in raw.items():
        field = schema_fields[name]
        if not isinstance(val, (bytes, bytearray, str, int, float, bool)) and val is not None:
            item_fn = getattr(val, "item", None)
            if callable(item_fn):
                val = item_fn()
        if isinstance(val, (bytes, bytearray)) and _is_string_arrow_type(field.type):
            val = val.decode("utf-8")
        fields.append(field)
        arrays.append(pa.array([val], type=field.type))
    return pa.Table.from_arrays(arrays, schema=pa.schema(fields))


class _MetadataMixin:
    _inner: Any
    _cached_input_schema: pa.Schema | None

    def _get_input_schema(self) -> pa.Schema:
        if self._cached_input_schema is None:
            self._cached_input_schema = self.input_schema
        return self._cached_input_schema

    @property
    def input_schema(self) -> pa.Schema:
        return _ipc_to_schema(self._inner.input_schema_ipc())

    @property
    def output_schema(self) -> pa.Schema:
        return _ipc_to_schema(self._inner.output_schema_ipc())

    @property
    def entity_col(self) -> str:
        return self._inner.entity_col()

    @property
    def time_col(self) -> str:
        return self._inner.time_col()

    def explain(self) -> str:
        return self._inner.explain()


class Plan(_MetadataMixin):
    """Compiled RingState execution plan backed by an immutable frozen DAG."""

    __slots__ = ("_inner",)

    def __init__(self, inner: _ffi.Plan) -> None:
        self._inner = inner

    @property
    def is_streaming(self) -> bool:
        return self._inner.is_streaming()


def compile(
    script: str,
    schema: Any,
    *,
    entity_col: str | None = None,
    time_col: str | None = None,
    fast_math: bool = False,
    egg_iter_limit: int | None = None,
    egg_node_limit: int | None = None,
) -> Plan:
    """Compile a RingState script against an Arrow/Polars schema into a reusable Plan."""
    opts = _make_options(
        entity_col=entity_col,
        time_col=time_col,
        fast_math=fast_math,
        egg_iter_limit=egg_iter_limit,
        egg_node_limit=egg_node_limit,
    )
    return Plan(_ffi.compile(script, _schema_to_ipc(schema), opts))


class BatchEngine(_MetadataMixin):
    """Native batch evaluation engine backed by Polars + ringstate-ops."""

    __slots__ = ("_inner", "_cached_input_schema")

    def __init__(self, inner: _ffi.BatchEngine) -> None:
        self._inner = inner
        self._cached_input_schema: pa.Schema | None = None

    @classmethod
    def build(cls, plan: Plan) -> BatchEngine:
        return cls(_ffi.BatchEngine.build(plan._inner))

    @classmethod
    def compile(
        cls,
        script: str,
        schema: Any,
        *,
        entity_col: str | None = None,
        time_col: str | None = None,
        fast_math: bool = False,
        egg_iter_limit: int | None = None,
        egg_node_limit: int | None = None,
    ) -> BatchEngine:
        opts = _make_options(
            entity_col=entity_col,
            time_col=time_col,
            fast_math=fast_math,
            egg_iter_limit=egg_iter_limit,
            egg_node_limit=egg_node_limit,
        )
        return cls(_ffi.BatchEngine.compile(script, _schema_to_ipc(schema), opts))

    def eval(self, table: Any) -> pa.Table:
        return _ipc_to_table(self._inner.eval(_table_to_ipc(table, self._get_input_schema)))


class StreamEngine(_MetadataMixin):
    """Stateful incremental streaming engine supporting 1..K full cross-section ticks per step."""

    __slots__ = ("_inner", "_cached_input_schema")

    def __init__(self, inner: _ffi.StreamEngine) -> None:
        self._inner = inner
        self._cached_input_schema: pa.Schema | None = None

    @classmethod
    def build(cls, plan: Plan) -> StreamEngine:
        return cls(_ffi.StreamEngine.build(plan._inner))

    @classmethod
    def compile(
        cls,
        script: str,
        schema: Any,
        *,
        entity_col: str | None = None,
        time_col: str | None = None,
        fast_math: bool = False,
        egg_iter_limit: int | None = None,
        egg_node_limit: int | None = None,
    ) -> StreamEngine:
        opts = _make_options(
            entity_col=entity_col,
            time_col=time_col,
            fast_math=fast_math,
            egg_iter_limit=egg_iter_limit,
            egg_node_limit=egg_node_limit,
        )
        return cls(_ffi.StreamEngine.compile(script, _schema_to_ipc(schema), opts))

    def step(self, ticks_table: Any) -> pa.Table:
        return _ipc_to_table(self._inner.step(_table_to_ipc(ticks_table, self._get_input_schema)))


class LiveEngine(_MetadataMixin):
    """Stateful Semantic-B live-table engine with 1-entity put previews, null-padded flush, and full-tick step."""

    __slots__ = ("_inner", "_cached_input_schema")

    def __init__(self, inner: _ffi.LiveEngine) -> None:
        self._inner = inner
        self._cached_input_schema: pa.Schema | None = None

    @classmethod
    def build(cls, plan: Plan) -> LiveEngine:
        return cls(_ffi.LiveEngine.build(plan._inner))

    @classmethod
    def compile(
        cls,
        script: str,
        schema: Any,
        *,
        entity_col: str | None = None,
        time_col: str | None = None,
        fast_math: bool = False,
        egg_iter_limit: int | None = None,
        egg_node_limit: int | None = None,
    ) -> LiveEngine:
        opts = _make_options(
            entity_col=entity_col,
            time_col=time_col,
            fast_math=fast_math,
            egg_iter_limit=egg_iter_limit,
            egg_node_limit=egg_node_limit,
        )
        return cls(_ffi.LiveEngine.compile(script, _schema_to_ipc(schema), opts))

    def step(self, ticks_table: Any) -> pa.Table:
        """Advance by 1..K full cross-section ticks (identical to StreamEngine.step).

        Raises RingStateError without mutating state if there is uncommitted put() data.
        """
        return _ipc_to_table(self._inner.step(_table_to_ipc(ticks_table, self._get_input_schema)))

    def put(self, row: Any) -> pa.Table:
        """Insert or revise a single entity row (Arrow/Polars 1-row table or Python row object)."""
        table = row if _is_arrow_or_polars_table(row) else _row_to_table(row, self._get_input_schema())
        return _ipc_to_table(self._inner.put(_table_to_ipc(table)))

    def flush(self) -> pa.Table:
        return _ipc_to_table(self._inner.flush())

    def flush_at(self, ts: int) -> pa.Table:
        return _ipc_to_table(self._inner.flush_at(int(ts)))

    @property
    def num_entities(self) -> int:
        return self._inner.num_entities()


def batch(
    script: str,
    schema: Any,
    *,
    entity_col: str | None = None,
    time_col: str | None = None,
    fast_math: bool = False,
    egg_iter_limit: int | None = None,
    egg_node_limit: int | None = None,
) -> BatchEngine:
    """Compile a RingState script directly into a BatchEngine."""
    return BatchEngine.compile(
        script,
        schema,
        entity_col=entity_col,
        time_col=time_col,
        fast_math=fast_math,
        egg_iter_limit=egg_iter_limit,
        egg_node_limit=egg_node_limit,
    )


def stream(
    script: str,
    schema: Any,
    *,
    entity_col: str | None = None,
    time_col: str | None = None,
    fast_math: bool = False,
    egg_iter_limit: int | None = None,
    egg_node_limit: int | None = None,
) -> StreamEngine:
    """Compile a RingState script directly into a StreamEngine."""
    return StreamEngine.compile(
        script,
        schema,
        entity_col=entity_col,
        time_col=time_col,
        fast_math=fast_math,
        egg_iter_limit=egg_iter_limit,
        egg_node_limit=egg_node_limit,
    )


def live(
    script: str,
    schema: Any,
    *,
    entity_col: str | None = None,
    time_col: str | None = None,
    fast_math: bool = False,
    egg_iter_limit: int | None = None,
    egg_node_limit: int | None = None,
) -> LiveEngine:
    """Compile a RingState script directly into a LiveEngine."""
    return LiveEngine.compile(
        script,
        schema,
        entity_col=entity_col,
        time_col=time_col,
        fast_math=fast_math,
        egg_iter_limit=egg_iter_limit,
        egg_node_limit=egg_node_limit,
    )
