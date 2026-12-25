"""Python bindings for the RingState time-series and cross-sectional compute engine."""

from __future__ import annotations

import ctypes
import dataclasses
import datetime as _dt
import decimal as _decimal
import io
from collections.abc import Callable, Mapping
from typing import Any

import _ringstate_native as _ffi
import pyarrow as pa

from ._row_wire import (
    PyRowEncoder,
    _decode_temporal_scalar,
    validate_python_scalar_for_arrow,
)

RingStateError = _ffi.FfiErrorException
_UNSET = object()

__all__ = [
    "BatchEngine",
    "LeanVerification",
    "LiveEngine",
    "Plan",
    "RingStateError",
    "StreamEngine",
    "batch",
    "compile",
    "live",
    "stream",
]


_I64_MIN = -(1 << 63)
_I64_MAX = (1 << 63) - 1
_U64_MAX = (1 << 64) - 1
_EPOCH_DATE = _dt.date(1970, 1, 1)


def _convert_const_value(name: str, value: Any) -> _ffi.FfiConstValue:
    if isinstance(value, bool):
        return _ffi.FfiConstValueBool(value)
    if isinstance(value, int):
        if _I64_MIN <= value <= _I64_MAX:
            return _ffi.FfiConstValueInt(value)
        if 0 <= value <= _U64_MAX:
            return _ffi.FfiConstValueUInt(value)
        raise ValueError(f"External const {name!r} integer {value} overflows Int64/UInt64")
    if isinstance(value, float):
        return _ffi.FfiConstValueFloat(value)
    if isinstance(value, _decimal.Decimal):
        if not value.is_finite():
            raise ValueError(f"External const {name!r} Decimal must be finite, got {value!r}")
        return _ffi.FfiConstValueDecimal(format(value, "f"))
    if isinstance(value, _dt.date) and not isinstance(value, _dt.datetime):
        return _ffi.FfiConstValueDate((value - _EPOCH_DATE).days)
    if isinstance(value, _dt.time):
        if value.tzinfo is not None:
            raise ValueError(
                f"External const {name!r} time must be timezone-naive, got tzinfo={value.tzinfo!r}"
            )
        ns = ((value.hour * 3600 + value.minute * 60 + value.second) * 1_000_000 + value.microsecond) * 1_000
        return _ffi.FfiConstValueTime(ns)
    if isinstance(value, str):
        return _ffi.FfiConstValueString(value)
    if isinstance(value, (list, tuple)):
        if len(value) == 0:
            return _ffi.FfiConstValueIntList([])
        if all(isinstance(x, str) for x in value):
            return _ffi.FfiConstValueStringList(list(value))
        if all(isinstance(x, int) and not isinstance(x, bool) for x in value):
            ints = list(value)
            for x in ints:
                if not (_I64_MIN <= x <= _I64_MAX):
                    raise ValueError(f"External const {name!r} list element {x} overflows Int64")
            return _ffi.FfiConstValueIntList(ints)
        if all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in value):
            return _ffi.FfiConstValueFloatList([float(x) for x in value])
        raise TypeError(
            f"External const {name!r} list must be homogeneous int, float, or str values"
        )
    raise TypeError(
        f"Unsupported external const type for {name!r}: {type(value).__name__}"
    )


def _make_options(
    *,
    fast_math: bool = False,
    opt_iter_limit: int | None = None,
    opt_node_limit: int | None = None,
    consts: Mapping[str, Any] | None = None,
) -> _ffi.CompileOptions:
    entries: list[_ffi.FfiConstEntry] = []
    if consts:
        for k, v in consts.items():
            if not isinstance(k, str):
                raise TypeError(f"External const key must be str, got {type(k).__name__}")
            entries.append(_ffi.FfiConstEntry(name=k, value=_convert_const_value(k, v)))
    return _ffi.CompileOptions(
        fast_math=fast_math,
        opt_iter_limit=opt_iter_limit,
        opt_node_limit=opt_node_limit,
        consts=entries,
    )


def _decode_bytes_values(values: Any) -> list[Any]:
    return [
        v.decode("utf-8") if isinstance(v, (bytes, bytearray)) else v
        for v in values
    ]


def _is_native_typed_array(col: Any) -> bool:
    kind = getattr(getattr(col, "dtype", None), "kind", None)
    return kind is not None and kind not in ("O", "S")


def _decode_if_bytes_seq(vals: Any, target_type: pa.DataType) -> pa.Array:
    if isinstance(vals, (list, tuple)) and any(
        isinstance(v, (bytes, bytearray)) for v in vals
    ):
        return pa.array(_decode_bytes_values(vals), type=target_type)
    return pa.array(vals, type=target_type)


def _column_to_arrow_array(col: Any, field: pa.Field, *, preserve_native: bool = False) -> pa.Array:
    if isinstance(col, pa.Array):
        return col
    kind = getattr(getattr(col, "dtype", None), "kind", None)
    if kind == "S":
        target_type = field.type if _is_string_arrow_type(field.type) else pa.string()
        return pa.array(_decode_bytes_values(col.tolist()), type=target_type)
    if preserve_native or _is_native_typed_array(col):
        try:
            return pa.array(col)
        except (TypeError, pa.ArrowInvalid):
            tolist = getattr(col, "tolist", None)
            if callable(tolist):
                vals = tolist()
                if _is_string_arrow_type(field.type) and isinstance(vals, (list, tuple)) and any(
                    isinstance(v, (bytes, bytearray)) for v in vals
                ):
                    return pa.array(_decode_bytes_values(vals), type=field.type)
                return pa.array(vals)
            raise
    if _is_string_arrow_type(field.type):
        if kind == "O" and callable(getattr(col, "tolist", None)):
            return _decode_if_bytes_seq(col.tolist(), field.type)
        if kind is None:
            tolist = getattr(col, "tolist", None)
            vals = tolist() if callable(tolist) else col
            return _decode_if_bytes_seq(vals, field.type)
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
    available = set(data.dtype.names)
    names: list[str] = []
    arrays: list[pa.Array] = []
    for field in input_schema:
        if field.name not in available:
            continue
        names.append(field.name)
        arrays.append(_column_to_arrow_array(data[field.name], field, preserve_native=True))
    return pa.Table.from_arrays(arrays, names=names)


def _mapping_to_table(data: Mapping[str, Any], input_schema: pa.Schema) -> pa.Table:
    if not data:
        raise ValueError("Columnar mapping input cannot be empty")
    names: list[str] = []
    arrays: list[pa.Array] = []
    expected_len: int | None = None
    for field in input_schema:
        if field.name not in data:
            continue
        arr = _column_to_arrow_array(data[field.name], field)
        if expected_len is None:
            expected_len = len(arr)
        elif len(arr) != expected_len:
            raise ValueError(
                f"All columns in columnar mapping must have the same length: "
                f"column {field.name!r} has length {len(arr)}, expected {expected_len}"
            )
        names.append(field.name)
        arrays.append(arr)
    return pa.Table.from_arrays(arrays, names=names)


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
    if _is_pandas_dataframe(data):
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


def _table_row0_to_dict(tbl: pa.Table) -> dict[str, Any]:
    """Extract row 0 of a 1-row PyArrow Table as a plain Python dict (pandas-independent)."""
    out: dict[str, Any] = {}
    for field, col in zip(tbl.schema, tbl.columns, strict=True):
        scalar = col[0]
        if not scalar.is_valid:
            out[field.name] = None
            continue
        ft = field.type
        if (pa.types.is_timestamp(ft) or pa.types.is_duration(ft)) and ft.unit == "ns":
            out[field.name] = col.cast(pa.int64())[0].as_py()
        elif pa.types.is_time64(ft) and ft.unit == "ns":
            raw_ns = col.cast(pa.int64())[0].as_py()
            out[field.name] = _decode_temporal_scalar(int(_ffi.RowFieldKind.TIME), raw_ns, False)
        else:
            try:
                out[field.name] = scalar.as_py()
            except OverflowError:
                raw_type = pa.int32() if pa.types.is_date32(ft) else pa.int64()
                out[field.name] = col.cast(raw_type)[0].as_py()
    return out


def _is_pandas_dataframe(obj: Any) -> bool:
    return (
        type(obj).__module__.startswith("pandas")
        and hasattr(obj, "columns")
        and hasattr(obj, "dtypes")
    )


def _is_arrow_or_polars_table(obj: Any) -> bool:
    return (
        isinstance(obj, (pa.Table, pa.RecordBatch))
        or hasattr(obj, "write_ipc_stream")
        or hasattr(obj, "__arrow_c_stream__")
        or hasattr(obj, "to_arrow")
        or _is_pandas_dataframe(obj)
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
            result[name] = row[name]
        return result
    raise TypeError(
        f"Unsupported row object type for LiveEngine.put: {type(row).__name__}. "
        "Expected a 1-row pyarrow.Table/RecordBatch, polars.DataFrame, Mapping, "
        "ctypes.Structure, Pydantic BaseModel, dataclass, NamedTuple, or NumPy structured record."
    )


def _row_to_table(row: Any, input_schema: pa.Schema) -> pa.Table:
    # Preserve native column dtypes for 1-row 1D structured ndarrays (matching step/eval).
    dtype = getattr(row, "dtype", None)
    if getattr(dtype, "names", None):
        ndim = getattr(row, "ndim", 0)
        if ndim > 0:
            if ndim != 1 or len(row) != 1:
                raise ValueError(
                    f"Expected a single-row structured record or 1-row structured array, "
                    f"got ndim={ndim}, shape={getattr(row, 'shape', None)}"
                )
            return _structured_array_to_table(row, input_schema)

    raw = _extract_row_mapping(row)
    if not raw:
        raise ValueError("Row object for LiveEngine.put cannot be empty")

    names: list[str] = []
    arrays: list[pa.Array] = []
    for field in input_schema:
        if field.name not in raw:
            continue
        val = raw[field.name]
        val_kind = getattr(getattr(val, "dtype", None), "kind", None)
        names.append(field.name)
        if val_kind == "S":
            raw_bytes = val.item() if callable(getattr(val, "item", None)) else val
            decoded = (
                raw_bytes.decode("utf-8") if isinstance(raw_bytes, (bytes, bytearray)) else raw_bytes
            )
            target_type = (
                field.type
                if (_is_string_arrow_type(field.type) or pa.types.is_dictionary(field.type))
                else pa.string()
            )
            arrays.append(pa.array([decoded], type=target_type))
        elif val_kind is not None and val_kind not in ("O", "V"):
            arrays.append(pa.array([val]))
        else:
            if not isinstance(val, (bytes, bytearray, str, int, float, bool)) and val is not None:
                item_fn = getattr(val, "item", None)
                if callable(item_fn):
                    val = item_fn()
            validate_python_scalar_for_arrow(field.name, val, field.type)
            if isinstance(val, int) and not isinstance(val, bool) and pa.types.is_floating(field.type):
                val = float(val)
            if isinstance(val, (bytes, bytearray)) and _is_string_arrow_type(field.type):
                val = val.decode("utf-8")
            arrays.append(pa.array([val], type=field.type))
    return pa.Table.from_arrays(arrays, names=names)


class _MetadataMixin:
    _inner: Any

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


class _EngineMixin(_MetadataMixin):
    _cached_input_schema: pa.Schema | None

    def _get_input_schema(self) -> pa.Schema:
        if self._cached_input_schema is None:
            self._cached_input_schema = self.input_schema
        return self._cached_input_schema


@dataclasses.dataclass(frozen=True)
class LeanVerification:
    """Formal Lean 4 verification result for a compiled RingState plan."""

    passed: bool
    issues: list[str]


class Plan(_MetadataMixin):
    """Compiled RingState execution plan backed by an immutable frozen DAG."""

    __slots__ = ("_inner",)

    def __init__(self, inner: _ffi.Plan) -> None:
        self._inner = inner

    @property
    def is_streaming(self) -> bool:
        return self._inner.is_streaming()

    def verify_lean(self) -> LeanVerification:
        """Formally verify this compiled plan using the embedded Lean 4 kernel."""
        raw = self._inner.verify_lean()
        return LeanVerification(
            passed=raw.passed,
            issues=list(raw.issues),
        )


def compile(
    script: str,
    *,
    fast_math: bool = False,
    opt_iter_limit: int | None = None,
    opt_node_limit: int | None = None,
    consts: Mapping[str, Any] | None = None,
) -> Plan:
    """Compile a RingState script declaring schema { ... }, key entity, and key time."""
    opts = _make_options(
        fast_math=fast_math,
        opt_iter_limit=opt_iter_limit,
        opt_node_limit=opt_node_limit,
        consts=consts,
    )
    return Plan(_ffi.compile(script, opts))


class BatchEngine(_EngineMixin):
    """Native batch evaluation engine for full multi-entity time-series and cross-sectional tables."""

    __slots__ = ("_cached_input_schema", "_inner")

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
        *,
        fast_math: bool = False,
        opt_iter_limit: int | None = None,
        opt_node_limit: int | None = None,
        consts: Mapping[str, Any] | None = None,
    ) -> BatchEngine:
        opts = _make_options(
            fast_math=fast_math,
            opt_iter_limit=opt_iter_limit,
            opt_node_limit=opt_node_limit,
            consts=consts,
        )
        return cls(_ffi.BatchEngine.compile(script, opts))

    def eval(self, table: Any) -> pa.Table:
        return _ipc_to_table(self._inner.eval(_table_to_ipc(table, self._get_input_schema)))

    def plan(self) -> Plan:
        """Return a reusable Plan handle sharing this engine's compiled execution graph."""
        return Plan(self._inner.plan())


class StreamEngine(_EngineMixin):
    """Stateful incremental streaming engine supporting 1..K full cross-section ticks per step."""

    __slots__ = ("_cached_input_schema", "_inner")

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
        *,
        fast_math: bool = False,
        opt_iter_limit: int | None = None,
        opt_node_limit: int | None = None,
        consts: Mapping[str, Any] | None = None,
    ) -> StreamEngine:
        opts = _make_options(
            fast_math=fast_math,
            opt_iter_limit=opt_iter_limit,
            opt_node_limit=opt_node_limit,
            consts=consts,
        )
        return cls(_ffi.StreamEngine.compile(script, opts))

    def step(self, ticks_table: Any) -> pa.Table:
        return _ipc_to_table(self._inner.step(_table_to_ipc(ticks_table, self._get_input_schema)))

    def plan(self) -> Plan:
        """Return a reusable Plan handle sharing this engine's compiled execution graph."""
        return Plan(self._inner.plan())

    def dumps(self) -> bytes:
        """Serialize all committed streaming state to a byte-deterministic binary snapshot."""
        return bytes(self._inner.dumps())

    def loads(self, data: bytes | bytearray | memoryview) -> None:
        """Atomically validate and restore streaming state from a binary snapshot."""
        self._inner.loads(bytes(data))


class LiveEngine(_EngineMixin):
    """Stateful live engine with single-entity put previews, cross-section commit, and full-tick step."""

    __slots__ = ("_cached_input_schema", "_inner", "_row_encoder")

    def __init__(self, inner: _ffi.LiveEngine) -> None:
        self._inner = inner
        self._cached_input_schema: pa.Schema | None = None
        self._row_encoder: Any = _UNSET

    def _get_row_encoder(self) -> PyRowEncoder | None:
        if self._row_encoder is _UNSET:
            layout = self._inner.row_layout()
            self._row_encoder = (
                PyRowEncoder(layout, self.output_schema) if layout is not None else None
            )
        return self._row_encoder

    @classmethod
    def build(cls, plan: Plan) -> LiveEngine:
        return cls(_ffi.LiveEngine.build(plan._inner))

    @classmethod
    def compile(
        cls,
        script: str,
        *,
        fast_math: bool = False,
        opt_iter_limit: int | None = None,
        opt_node_limit: int | None = None,
        consts: Mapping[str, Any] | None = None,
    ) -> LiveEngine:
        opts = _make_options(
            fast_math=fast_math,
            opt_iter_limit=opt_iter_limit,
            opt_node_limit=opt_node_limit,
            consts=consts,
        )
        return cls(_ffi.LiveEngine.compile(script, opts))

    def step(self, ticks_table: Any) -> pa.Table:
        """Advance by 1..K full cross-section ticks (identical to StreamEngine.step).

        Raises RingStateError without mutating state if there is uncommitted put() data.
        """
        return _ipc_to_table(self._inner.step(_table_to_ipc(ticks_table, self._get_input_schema)))

    def put(self, row: Any) -> dict[str, Any]:
        """Insert or revise a single entity row and return the preview row as a dict."""
        encoder = self._get_row_encoder()
        if encoder is not None:
            wire = encoder.try_encode_row(row)
            if wire is not None:
                return encoder.decode_output_dict(self._inner.put_row_wire(wire, False))
        table = row if _is_arrow_or_polars_table(row) else _row_to_table(row, self._get_input_schema())
        return _table_row0_to_dict(_ipc_to_table(self._inner.put(_table_to_ipc(table))))

    def commit(self) -> pa.Table:
        return _ipc_to_table(self._inner.commit())

    def commit_at(self, ts: int) -> pa.Table:
        return _ipc_to_table(self._inner.commit_at(int(ts)))

    def plan(self) -> Plan:
        """Return a reusable Plan handle sharing this engine's compiled execution graph."""
        return Plan(self._inner.plan())

    @property
    def num_entities(self) -> int:
        return self._inner.num_entities()

    def dumps(self) -> bytes:
        """Serialize all committed live-engine state to a byte-deterministic binary snapshot."""
        return bytes(self._inner.dumps())

    def loads(self, data: bytes | bytearray | memoryview) -> None:
        """Atomically validate and restore live-engine state from a committed binary snapshot."""
        self._inner.loads(bytes(data))


def batch(
    script: str,
    *,
    fast_math: bool = False,
    opt_iter_limit: int | None = None,
    opt_node_limit: int | None = None,
    consts: Mapping[str, Any] | None = None,
) -> BatchEngine:
    """Compile a RingState script directly into a BatchEngine."""
    return BatchEngine.compile(
        script,
        fast_math=fast_math,
        opt_iter_limit=opt_iter_limit,
        opt_node_limit=opt_node_limit,
        consts=consts,
    )


def stream(
    script: str,
    *,
    fast_math: bool = False,
    opt_iter_limit: int | None = None,
    opt_node_limit: int | None = None,
    consts: Mapping[str, Any] | None = None,
) -> StreamEngine:
    """Compile a RingState script directly into a StreamEngine."""
    return StreamEngine.compile(
        script,
        fast_math=fast_math,
        opt_iter_limit=opt_iter_limit,
        opt_node_limit=opt_node_limit,
        consts=consts,
    )


def live(
    script: str,
    *,
    fast_math: bool = False,
    opt_iter_limit: int | None = None,
    opt_node_limit: int | None = None,
    consts: Mapping[str, Any] | None = None,
) -> LiveEngine:
    """Compile a RingState script directly into a LiveEngine."""
    return LiveEngine.compile(
        script,
        fast_math=fast_math,
        opt_iter_limit=opt_iter_limit,
        opt_node_limit=opt_node_limit,
        consts=consts,
    )
