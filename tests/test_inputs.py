"""Zero-external-dependency input adapter suite for ringstate-py.

Covers multi-row inputs (pyarrow.Table, RecordBatch, columnar dict, duck-typed
__arrow_c_stream__, to_arrow, write_ipc_stream, 1D structured-array stub) and
single-row LiveEngine.put() inputs (Table, RecordBatch, dict, @dataclass,
NamedTuple, ctypes.Structure, duck-typed Pydantic v1/v2 stubs) + validation errors.
"""

from __future__ import annotations

import builtins
import ctypes
import dataclasses
from typing import Any, ClassVar, NamedTuple

import pyarrow as pa
import pytest
import ringstate as rs

SCRIPT = """
schema {
    timestamp: Int64
    symbol: String
    close: Float64
}
key entity = "symbol"
key time = "timestamp"

ma2 = MEAN($close, 2).over("symbol")
cs_rank = RANK(ma2).over("timestamp")
"""

SCHEMA = pa.schema(
    [
        pa.field("timestamp", pa.int64()),
        pa.field("symbol", pa.string()),
        pa.field("close", pa.float64()),
    ]
)


def _sample_table() -> pa.Table:
    return pa.table(
        {
            "timestamp": [1, 1, 2, 2],
            "symbol": ["A", "B", "A", "B"],
            "close": [10.0, 20.0, 14.0, 18.0],
        },
        schema=SCHEMA,
    )


class _DuckPyCapsule:
    def __init__(self, table: pa.Table) -> None:
        self._table = table

    def __arrow_c_stream__(self, requested_schema: Any = None) -> Any:
        return self._table.__arrow_c_stream__(requested_schema=requested_schema)


class _DuckToArrow:
    def __init__(self, table: pa.Table) -> None:
        self._table = table

    def to_arrow(self) -> pa.Table:
        return self._table


class _DuckWriteIpc:
    def __init__(self, table: pa.Table) -> None:
        self._table = table

    def write_ipc_stream(self, buf: Any) -> None:
        with pa.ipc.new_stream(buf, self._table.schema) as writer:
            writer.write_table(self._table)


class _FakeDtype:
    def __init__(self, names: tuple[str, ...]) -> None:
        self.names = names


class _FakeStructuredArray:
    """Zero-dep duck-typed 1D NumPy structured array stub."""

    def __init__(self, cols: dict[str, Any]) -> None:
        self._cols = cols
        self.ndim = 1
        self.shape = (len(next(iter(cols.values()))),)
        self.dtype = _FakeDtype(tuple(cols.keys()))

    def __len__(self) -> int:
        return self.shape[0]

    def __getitem__(self, key: Any) -> Any:
        if isinstance(key, str):
            return self._cols[key]
        return {k: v[key] for k, v in self._cols.items()}


@dataclasses.dataclass
class _TickDataclass:
    timestamp: int
    symbol: str
    close: float


class _TickNamedTuple(NamedTuple):
    timestamp: int
    symbol: str
    close: float


class _TickCType(ctypes.Structure):
    _fields_ = [
        ("timestamp", ctypes.c_int64),
        ("symbol", ctypes.c_char_p),
        ("close", ctypes.c_double),
    ]


class _DuckPydanticV2:
    def __init__(self, timestamp: int, symbol: str, close: float) -> None:
        self._d = {"timestamp": timestamp, "symbol": symbol, "close": close}

    def model_dump(self) -> dict[str, Any]:
        return dict(self._d)


class _DuckPydanticV1:
    __fields__: ClassVar[builtins.dict[str, None]] = {"timestamp": None, "symbol": None, "close": None}

    def __init__(self, timestamp: int, symbol: str, close: float) -> None:
        self._d = {"timestamp": timestamp, "symbol": symbol, "close": close}

    def dict(self) -> builtins.dict[str, Any]:
        return dict(self._d)


def test_multi_row_input_adapters_match_arrow_table() -> None:
    table = _sample_table()
    rb = table.combine_chunks().to_batches()[0]
    col_dict = {
        "timestamp": [1, 1, 2, 2],
        "symbol": ["A", "B", "A", "B"],
        "close": [10.0, 20.0, 14.0, 18.0],
    }
    structured = _FakeStructuredArray(col_dict)

    plan = rs.compile(SCRIPT)
    batch_eng = rs.BatchEngine.build(plan)
    expected = batch_eng.eval(table)

    for inp in (
        rb,
        col_dict,
        _DuckPyCapsule(table),
        _DuckToArrow(table),
        _DuckWriteIpc(table),
        structured,
    ):
        assert batch_eng.eval(inp).equals(expected)
        assert rs.StreamEngine.build(plan).step(inp).equals(expected)
        assert rs.LiveEngine.build(plan).step(inp).equals(expected)


def test_extra_columns_ignored_across_formats_and_engines() -> None:
    plan = rs.compile(SCRIPT)
    base_table = _sample_table()
    expected = rs.BatchEngine.build(plan).eval(base_table)

    extra_table = base_table.append_column("extra", pa.array([9.0, 8.0, 7.0, 6.0], type=pa.float64()))
    extra_rb = extra_table.combine_chunks().to_batches()[0]
    extra_dict = {
        "timestamp": [1, 1, 2, 2],
        "symbol": ["A", "B", "A", "B"],
        "close": [10.0, 20.0, 14.0, 18.0],
        "extra": ["ignored", "rows", "different_len"],
    }
    extra_structured = _FakeStructuredArray(
        {
            "timestamp": [1, 1, 2, 2],
            "symbol": ["A", "B", "A", "B"],
            "close": [10.0, 20.0, 14.0, 18.0],
            "extra": [99.0, 98.0, 97.0, 96.0],
        }
    )

    for inp in (
        extra_table,
        extra_rb,
        extra_dict,
        _DuckPyCapsule(extra_table),
        _DuckToArrow(extra_table),
        _DuckWriteIpc(extra_table),
        extra_structured,
    ):
        assert rs.BatchEngine.build(plan).eval(inp).equals(expected)
        assert rs.StreamEngine.build(plan).step(inp).equals(expected)
        assert rs.LiveEngine.build(plan).step(inp).equals(expected)


def test_missing_columns_and_type_mismatches_raise_from_rust() -> None:
    plan = rs.compile(SCRIPT)
    missing_table = _sample_table().drop(["close"])
    missing_rb = missing_table.combine_chunks().to_batches()[0]
    missing_dict = {"timestamp": [1, 1], "symbol": ["A", "B"]}
    missing_structured = _FakeStructuredArray(missing_dict)

    for inp in (
        missing_table,
        missing_rb,
        missing_dict,
        {"extra": [1, 2]},
        _DuckPyCapsule(missing_table),
        _DuckToArrow(missing_table),
        _DuckWriteIpc(missing_table),
        missing_structured,
    ):
        with pytest.raises(rs.RingStateError, match=r"missing required input column|is missing from Arrow IPC stream"):
            rs.BatchEngine.build(plan).eval(inp)
        with pytest.raises(rs.RingStateError, match=r"missing required input column|is missing from Arrow IPC stream"):
            rs.StreamEngine.build(plan).step(inp)
        with pytest.raises(rs.RingStateError, match=r"missing required input column|is missing from Arrow IPC stream"):
            rs.LiveEngine.build(plan).step(inp)

    # Dtype mismatches (Float32 / Int32 for Float64 column) rejected by Rust
    f32_table = pa.table(
        {
            "timestamp": pa.array([1, 1], type=pa.int64()),
            "symbol": pa.array(["A", "B"], type=pa.string()),
            "close": pa.array([10.0, 20.0], type=pa.float32()),
        }
    )
    i32_table = pa.table(
        {
            "timestamp": pa.array([1, 1], type=pa.int64()),
            "symbol": pa.array(["A", "B"], type=pa.string()),
            "close": pa.array([10, 20], type=pa.int32()),
        }
    )
    mismatched_inputs = [
        f32_table,
        f32_table.combine_chunks().to_batches()[0],
        i32_table,
        {
            "timestamp": [1, 1],
            "symbol": ["A", "B"],
            "close": pa.array([10.0, 20.0], type=pa.float32()),
        },
        _FakeStructuredArray(
            {
                "timestamp": pa.array([1, 1], type=pa.int64()),
                "symbol": ["A", "B"],
                "close": pa.array([10.0, 20.0], type=pa.float32()),
            }
        ),
        _FakeStructuredArray(
            {
                "timestamp": pa.array([1, 1], type=pa.int64()),
                "symbol": ["A", "B"],
                "close": pa.array([10, 20], type=pa.int32()),
            }
        ),
    ]
    for inp in mismatched_inputs:
        with pytest.raises(rs.RingStateError, match=r"d?type mismatch"):
            rs.BatchEngine.build(plan).eval(inp)
        with pytest.raises(rs.RingStateError, match=r"d?type mismatch"):
            rs.StreamEngine.build(plan).step(inp)
        with pytest.raises(rs.RingStateError, match=r"d?type mismatch"):
            rs.LiveEngine.build(plan).step(inp)


def test_multi_row_input_validation_errors() -> None:
    batch_eng = rs.batch(SCRIPT)

    with pytest.raises(ValueError, match="empty"):
        batch_eng.eval({})

    with pytest.raises(ValueError, match="same length"):
        batch_eng.eval({"timestamp": [1, 2], "symbol": ["A"], "close": [1.0, 2.0]})

    with pytest.raises(TypeError, match="Unsupported tabular input"):
        batch_eng.eval(12345)


def test_live_put_row_object_adapters_and_validation() -> None:
    plan = rs.compile(SCRIPT)
    row_table = pa.table({"timestamp": [1], "symbol": ["A"], "close": [10.0]}, schema=SCHEMA)
    row_rb = row_table.to_batches()[0]

    @dataclasses.dataclass
    class _TickWithExtra:
        timestamp: int
        symbol: str
        close: float
        extra: str

    candidates = [
        row_table,
        row_rb,
        row_table.append_column("extra", pa.array([99.0], type=pa.float64())),
        {"timestamp": 1, "symbol": "A", "close": 10.0},
        {"timestamp": 1, "symbol": "A", "close": 10.0, "extra": 99.0},
        _TickDataclass(1, "A", 10.0),
        _TickWithExtra(1, "A", 10.0, "ignored"),
        _TickNamedTuple(1, "A", 10.0),
        _TickCType(1, b"A", 10.0),
        _DuckPydanticV2(1, "A", 10.0),
        _DuckPydanticV1(1, "A", 10.0),
    ]

    expected_preview = None
    for row_obj in candidates:
        eng = rs.LiveEngine.build(plan)
        preview = eng.put(row_obj)
        if expected_preview is None:
            expected_preview = preview
        else:
            assert preview.equals(expected_preview)
        committed = eng.commit()
        assert committed["ma2"].to_pylist() == [10.0]
        assert committed["cs_rank"].to_pylist() == [1.0]

    eng = rs.LiveEngine.build(plan)
    with pytest.raises(ValueError, match="empty"):
        eng.put({})
    with pytest.raises(TypeError, match="Unsupported row object"):
        eng.put(42)

    # Missing required columns and type mismatches in put() raise RingStateError from Rust
    bad_rows = [
        {"timestamp": 1, "symbol": "A"},
        {"extra": 1},
        pa.table({"timestamp": [1], "symbol": ["A"]}),
    ]
    for bad in bad_rows:
        with pytest.raises(rs.RingStateError, match=r"missing required input column|is missing from Arrow IPC stream"):
            rs.LiveEngine.build(plan).put(bad)

    f32_row = pa.table(
        {
            "timestamp": pa.array([1], type=pa.int64()),
            "symbol": pa.array(["A"], type=pa.string()),
            "close": pa.array([10.0], type=pa.float32()),
        }
    )
    with pytest.raises(rs.RingStateError, match=r"d?type mismatch"):
        rs.LiveEngine.build(plan).put(f32_row)
    with pytest.raises(rs.RingStateError, match=r"d?type mismatch"):
        rs.LiveEngine.build(plan).put(f32_row.to_batches()[0])

    # Zero-dep 1-row structured array stub with f4 pa.Array + S-kind bytes decoding
    class _BytesDtype:
        kind = "S"

    class _DuckBytesArray:
        dtype = _BytesDtype()

        def __init__(self, vals: list[bytes]) -> None:
            self._vals = vals

        def __len__(self) -> int:
            return len(self._vals)

        def tolist(self) -> list[bytes]:
            return list(self._vals)

    ok_1row_stub = _FakeStructuredArray(
        {
            "timestamp": [1],
            "symbol": _DuckBytesArray([b"A"]),
            "close": [10.0],
            "extra": [99.0],
        }
    )
    stub_eng = rs.LiveEngine.build(plan)
    assert stub_eng.put(ok_1row_stub).equals(expected_preview)
    stub_committed = stub_eng.commit()
    assert stub_committed["ma2"].to_pylist() == [10.0]
    assert stub_committed["cs_rank"].to_pylist() == [1.0]

    f32_1row_stub = _FakeStructuredArray(
        {
            "timestamp": pa.array([1], type=pa.int64()),
            "symbol": _DuckBytesArray([b"A"]),
            "close": pa.array([10.0], type=pa.float32()),
        }
    )
    with pytest.raises(rs.RingStateError, match=r"d?type mismatch"):
        rs.LiveEngine.build(plan).put(f32_1row_stub)


def test_numpy_typed_arrays_bytes_and_live_put_mismatch() -> None:
    try:
        import numpy as np
    except ImportError:
        pytest.skip("numpy not installed in environment")

    plan = rs.compile(SCRIPT)
    expected = rs.BatchEngine.build(plan).eval(_sample_table())

    # 1D structured array with bytes ('S4'), extra column, matching dtypes
    arr_ok = np.array(
        [(1, b"A", 10.0, 99.0), (1, b"B", 20.0, 98.0), (2, b"A", 14.0, 97.0), (2, b"B", 18.0, 96.0)],
        dtype=[("timestamp", "i8"), ("symbol", "S4"), ("close", "f8"), ("extra", "f4")],
    )
    assert rs.BatchEngine.build(plan).eval(arr_ok).equals(expected)
    assert rs.StreamEngine.build(plan).step(arr_ok).equals(expected)
    assert rs.LiveEngine.build(plan).step(arr_ok).equals(expected)

    # Columnar mapping with native NumPy arrays (matching ok, S-bytes decoded, f32 rejected)
    map_ok = {
        "timestamp": np.array([1, 1, 2, 2], dtype=np.int64),
        "symbol": np.array([b"A", b"B", b"A", b"B"], dtype="S4"),
        "close": np.array([10.0, 20.0, 14.0, 18.0], dtype=np.float64),
        "extra": np.array([1.0, 2.0], dtype=np.float32),
    }
    assert rs.BatchEngine.build(plan).eval(map_ok).equals(expected)
    assert rs.StreamEngine.build(plan).step(map_ok).equals(expected)
    assert rs.LiveEngine.build(plan).step(map_ok).equals(expected)

    map_f32 = {
        "timestamp": np.array([1, 1], dtype=np.int64),
        "symbol": np.array([b"A", b"B"], dtype="S4"),
        "close": np.array([10.0, 20.0], dtype=np.float32),
    }
    for fn in (
        lambda x: rs.BatchEngine.build(plan).eval(x),
        lambda x: rs.StreamEngine.build(plan).step(x),
        lambda x: rs.LiveEngine.build(plan).step(x),
    ):
        with pytest.raises(rs.RingStateError, match=r"d?type mismatch"):
            fn(map_f32)

    # LiveEngine.put() preserves native NumPy dtypes (1-row structured array, np.void, dict)
    arr_f32_1row = np.array(
        [(1, b"A", 10.0)],
        dtype=[("timestamp", "i8"), ("symbol", "S4"), ("close", "f4")],
    )
    arr_i32_1row = np.array(
        [(1, b"A", 10)],
        dtype=[("timestamp", "i8"), ("symbol", "S4"), ("close", "i4")],
    )
    dict_f32 = {"timestamp": np.int64(1), "symbol": np.bytes_(b"A"), "close": np.float32(10.0)}
    dict_i32 = {"timestamp": np.int64(1), "symbol": np.bytes_(b"A"), "close": np.int32(10)}

    for bad in (arr_f32_1row, arr_f32_1row[0], arr_i32_1row, arr_i32_1row[0], dict_f32, dict_i32):
        with pytest.raises(rs.RingStateError, match=r"d?type mismatch"):
            rs.LiveEngine.build(plan).put(bad)

    # Matching 1-row structured array, np.void, and dict with S-bytes succeed
    arr_ok_1row = arr_ok[:1]
    expected_put = rs.LiveEngine.build(plan).put(
        pa.table({"timestamp": [1], "symbol": ["A"], "close": [10.0]}, schema=SCHEMA)
    )
    for ok_row in (
        arr_ok_1row,
        arr_ok_1row[0],
        {"timestamp": np.int64(1), "symbol": np.bytes_(b"A"), "close": np.float64(10.0)},
    ):
        eng = rs.LiveEngine.build(plan)
        assert eng.put(ok_row).equals(expected_put)

    # Temporal NumPy scalars (datetime64[us] / timedelta64[ms]) preserve native unit
    ts_script = """
schema {
    ts: Datetime("us")
    symbol: String
    close: Float64
}
key entity = "symbol"
key time = "ts"
ma2 = MEAN($close, 2).over("symbol")
"""
    ts_plan = rs.compile(ts_script)
    ts_eng = rs.LiveEngine.build(ts_plan)
    ts_out = ts_eng.put(
        {
            "ts": np.datetime64("2025-01-01T00:00:00", "us"),
            "symbol": np.bytes_(b"A"),
            "close": np.float64(10.0),
        }
    )
    assert ts_out["ma2"].to_pylist() == [10.0]

    # Unit mismatch (datetime64[ms] for Datetime("us")) rejected by Rust
    with pytest.raises(rs.RingStateError, match=r"time unit mismatch"):
        rs.LiveEngine.build(ts_plan).put(
            {
                "ts": np.datetime64("2025-01-01T00:00:00", "ms"),
                "symbol": np.bytes_(b"A"),
                "close": np.float64(10.0),
            }
        )


def test_pandas_duck_type_detection_and_utc_datetime() -> None:
    # Duck-typed pandas DataFrame detection must match between _table_to_ipc and LiveEngine.put.
    _FakePandasFrame = type(
        "DataFrame",
        (),
        {"__module__": "pandas.core.frame", "columns": ["timestamp", "symbol", "close"], "dtypes": {}},
    )
    assert rs._is_arrow_or_polars_table(_FakePandasFrame())

    # UTC Datetime("us", "UTC") works identically across BatchEngine, StreamEngine, and LiveEngine.
    utc_script = """
schema {
    ts: Datetime("us", "UTC")
    symbol: String
    close: Float64
}
key entity = "symbol"
key time = "ts"
ma2 = MEAN($close, 2).over("symbol")
"""
    utc_table = pa.table(
        {
            "ts": pa.array([1_000_000, 2_000_000], type=pa.timestamp("us", tz="UTC")),
            "symbol": pa.array(["A", "A"], type=pa.string()),
            "close": pa.array([10.0, 14.0], type=pa.float64()),
        }
    )
    plan = rs.compile(utc_script)
    b_out = rs.BatchEngine.build(plan).eval(utc_table)
    s_out = rs.StreamEngine.build(plan).step(utc_table)
    l_eng = rs.LiveEngine.build(plan)
    l_out = l_eng.step(utc_table)
    assert b_out["ma2"].to_pylist() == [10.0, 12.0]
    assert s_out.equals(b_out)
    assert l_out.equals(b_out)

    l_put = rs.LiveEngine.build(plan)
    l_put.put(utc_table.slice(0, 1))
    assert l_put.commit()["ma2"].to_pylist() == [10.0]

    # Non-UTC timezone rejected with E204
    with pytest.raises(rs.RingStateError, match=r"E204"):
        rs.compile(utc_script.replace('"UTC"', '"Asia/Shanghai"'))
