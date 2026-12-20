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

export ma2 = MEAN($close, 2).over("symbol")
export cs_rank = RANK(ma2).over("timestamp")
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
        assert isinstance(preview, dict)
        if expected_preview is None:
            expected_preview = preview
        else:
            assert preview == expected_preview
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
    assert stub_eng.put(ok_1row_stub) == expected_preview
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
        assert eng.put(ok_row) == expected_put

    # Temporal NumPy scalars (datetime64[us] / timedelta64[ms]) preserve native unit
    ts_script = """
schema {
    ts: Datetime("us")
    symbol: String
    close: Float64
}
key entity = "symbol"
key time = "ts"
export ma2 = MEAN($close, 2).over("symbol")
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
    assert ts_out["ma2"] == 10.0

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
export ma2 = MEAN($close, 2).over("symbol")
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


def test_live_put_wire_parity_all_types_nan_neg_zero_and_sliced_arrow() -> None:
    import datetime as dt
    import math
    import struct

    all_types_script = """
schema {
    sym: String
    ts: Int64
    b: Bool
    i8: Int8
    i32: Int32
    u64: UInt64
    f32: Float32
    f64: Float64
    f_nan: Float64
    f_nz: Float64
    f_null: Float64
    d: Date
    t: Time
    dt_us: Datetime(us)
    du_ms: Duration(ms)
    cat: Categorical
    s: String
}
key entity = "sym"
key time = "ts"
export ob = pl.col("b")
export oi8 = pl.col("i8")
export oi32 = pl.col("i32")
export ou64 = pl.col("u64")
export of32 = pl.col("f32")
export of64 = pl.col("f64")
export onan = pl.col("f_nan")
export onz = pl.col("f_nz")
export onull = pl.col("f_null")
export od = pl.col("d")
export ot = pl.col("t")
export odt = pl.col("dt_us")
export odu = pl.col("du_ms")
export ocat = pl.col("cat")
export os = pl.col("s")
"""
    plan = rs.compile(all_types_script)
    row_dict = {
        "sym": "AAPL",
        "ts": 100,
        "b": True,
        "i8": -7,
        "i32": -70_000,
        "u64": 12_000_000_000,
        "f32": 3.25,
        "f64": -12.5,
        "f_nan": float("nan"),
        "f_nz": -0.0,
        "f_null": None,
        "d": dt.date(2024, 1, 2),
        "t": dt.time(9, 30, 0),
        "dt_us": dt.datetime(2024, 1, 2, 9, 30, 0),
        "du_ms": dt.timedelta(milliseconds=2500),
        "cat": "TECH",
        "s": "hello",
        "extra_ignored": object(),
    }

    wire_eng = rs.LiveEngine.build(plan)
    assert wire_eng._get_row_encoder() is not None
    wire_out = wire_eng.put(row_dict)

    # Compare against forced Arrow IPC path
    ipc_eng = rs.LiveEngine.build(plan)
    ipc_tbl = rs._row_to_table(row_dict, ipc_eng.input_schema)
    ipc_out = rs._table_row0_to_dict(rs._ipc_to_table(ipc_eng._inner.put(rs._table_to_ipc(ipc_tbl))))

    assert list(wire_out.keys()) == list(ipc_out.keys())
    for col_name in wire_out:
        w_val = wire_out[col_name]
        i_val = ipc_out[col_name]
        if isinstance(w_val, float) and math.isnan(w_val):
            assert isinstance(i_val, float) and math.isnan(i_val)
        else:
            assert w_val == i_val, f"mismatch on {col_name}: {w_val!r} vs {i_val!r}"
    # Verify -0.0 sign bit and null vs NaN distinction
    assert struct.pack("<d", wire_out["onz"]) == struct.pack("<d", -0.0)
    assert wire_out["onull"] is None
    assert math.isnan(wire_out["onan"])

    # Sliced 1-row Arrow Table (offset > 0) and RecordBatch must read row 1, not row 0
    two_rows = pa.table(
        {
            "timestamp": pa.array([1, 2], type=pa.int64()),
            "symbol": pa.array(["A", "B"], type=pa.string()),
            "close": pa.array([10.0, 99.5], type=pa.float64()),
        }
    )
    eng_s1 = rs.LiveEngine.compile(SCRIPT)
    out_s1 = eng_s1.put(two_rows.slice(1, 1))
    assert out_s1["ma2"] == 99.5
    eng_s2 = rs.LiveEngine.compile(SCRIPT)
    out_s2 = eng_s2.put(two_rows.to_batches()[0].slice(1, 1))
    assert out_s2["ma2"] == 99.5


def test_live_put_tightened_scalar_validation_fast_and_fallback() -> None:
    import decimal

    fast_script = """
schema { symbol: String, timestamp: Int64, close: Float64, qty: Int32, flag: Bool }
key entity = "symbol"
key time = "timestamp"
export o = pl.col("close") + pl.col("qty").cast(pl.Float64)
export f = pl.col("flag")
"""
    fallback_script = """
schema { symbol: String, timestamp: Int64, close: Float64, qty: Int32, flag: Bool, px: Decimal(18, 4) }
key entity = "symbol"
key time = "timestamp"
export o = pl.col("close") + pl.col("qty").cast(pl.Float64)
export f = pl.col("flag")
export p = pl.col("px")
"""
    fast_plan = rs.compile(fast_script)
    fallback_plan = rs.compile(fallback_script)
    assert rs.LiveEngine.build(fast_plan)._get_row_encoder() is not None
    assert rs.LiveEngine.build(fallback_plan)._get_row_encoder() is None

    base = {"symbol": "A", "timestamp": 1, "close": 10.0, "qty": 5, "flag": True, "px": decimal.Decimal("1.2500")}
    bad_mutations = [
        {"close": True},         # bool into Float64
        {"qty": True},           # bool into Int32
        {"qty": 1.5},            # float into Int32
        {"close": "10.0"},       # str into Float64
        {"flag": 1},             # int into Bool
        {"symbol": 123},         # int into String
    ]
    for patch in bad_mutations:
        row = {**base, **patch}
        with pytest.raises(rs.RingStateError, match=r"dtype mismatch"):
            rs.LiveEngine.build(fast_plan).put(row)
        with pytest.raises(rs.RingStateError, match=r"dtype mismatch"):
            rs.LiveEngine.build(fallback_plan).put(row)

    # Regression tests: Float32 overflow -> inf, huge int -> RingStateError, str subclass,
    # non-UTC zero-offset ZoneInfo rejected, unpaired surrogate & invalid UTF-8 -> RingStateError.
    import datetime as dt
    import math
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

    class _SymStr(str):
        pass

    edge_script = """
schema { sym: String, ts: Int64, f32: Float32, dt_ms: Datetime(ms), s: String, cat: Categorical }
key entity = "sym"
key time = "ts"
export of32 = pl.col("f32")
export odt = pl.col("dt_ms")
export os = pl.col("s")
export ocat = pl.col("cat")
"""
    edge_plan = rs.compile(edge_script)
    edge_ok = {
        "sym": _SymStr("A"),
        "ts": 1,
        "f32": 1e39,
        "dt_ms": dt.datetime(2024, 1, 2, 0, 0, tzinfo=dt.UTC),
        "s": "",
        "cat": None,
    }
    edge_out = rs.LiveEngine.build(edge_plan).put(edge_ok)
    assert math.isinf(edge_out["of32"]) and edge_out["of32"] > 0
    assert edge_out["os"] == ""
    assert edge_out["ocat"] is None

    # IEEE-754 float32 midpoint: 3.4028235e38 rounds to finite f32::MAX (not inf)
    f32_mid_out = rs.LiveEngine.build(edge_plan).put({**edge_ok, "f32": 3.4028235e38})
    assert math.isfinite(f32_mid_out["of32"])

    # Large int (> i64) into Float64 matches across fast path & Decimal IPC fallback
    big_int_fast = rs.LiveEngine.build(fast_plan).put({**base, "close": 10**20})
    big_int_fb = rs.LiveEngine.build(fallback_plan).put({**base, "close": 10**20})
    assert big_int_fast["o"] == big_int_fb["o"]

    # Subclass nanosecond attribute preserved on Datetime(ns)
    class _NsDatetime(dt.datetime):
        nanosecond = 7

    ns_plan = rs.compile(
        'schema { sym: String, ts: Int64, dt_ns: Datetime(ns) }\nkey entity = "sym"\nkey time = "ts"\nexport o = pl.col("dt_ns")\n'
    )
    ns_out = rs.LiveEngine.build(ns_plan).put(
        {"sym": "A", "ts": 1, "dt_ns": _NsDatetime(1970, 1, 1, 0, 0, 0)}
    )
    assert ns_out["o"] == 7

    bad_edges: list[dict[str, object]] = [
        {**edge_ok, "f32": 10**400},
        {**edge_ok, "dt_ms": dt.datetime(2024, 1, 15, 12, 0, tzinfo=dt.timezone(dt.timedelta(0), "GMT"))},
        {**edge_ok, "dt_ms": dt.datetime(2024, 1, 1, 9, 0, 0, 500)},
        {**edge_ok, "s": "\ud800"},
        {**edge_ok, "s": b"\xff"},
    ]
    try:
        bad_edges.append(
            {**edge_ok, "dt_ms": dt.datetime(2024, 1, 15, 12, 0, tzinfo=ZoneInfo("Europe/London"))}
        )
    except ZoneInfoNotFoundError:
        pass

    for bad_edge in bad_edges:
        with pytest.raises(rs.RingStateError):
            rs.LiveEngine.build(edge_plan).put(bad_edge)

    # Regression P1: out-of-range Time(ns) and overflowing Date return raw int identically on wire & IPC fallback
    temporal_wire_plan = rs.compile(
        'schema { sym: String, ts: Int64, t: Time, d: Date }\nkey entity = "sym"\nkey time = "ts"\nexport ot = $t\nexport od = $d\n'
    )
    temporal_ipc_plan = rs.compile(
        'schema { sym: String, ts: Int64, t: Time, d: Date, px: Decimal(10, 2) }\nkey entity = "sym"\nkey time = "ts"\nexport ot = $t\nexport od = $d\nexport opx = $px\n'
    )
    for raw_t, raw_d in [(-1000, 3_000_000), (86_400_000_000_000, -3_000_000)]:
        w_res = rs.LiveEngine.build(temporal_wire_plan).put({"sym": "A", "ts": 1, "t": raw_t, "d": raw_d})
        i_res = rs.LiveEngine.build(temporal_ipc_plan).put(
            {"sym": "A", "ts": 1, "t": raw_t, "d": raw_d, "px": None}
        )
        assert w_res["ot"] == raw_t and i_res["ot"] == raw_t
        assert w_res["od"] == raw_d and i_res["od"] == raw_d

    try:
        import numpy as np
    except ImportError:
        np = None
    if np is not None:
        cat_plan = rs.compile(
            'schema { sym: String, ts: Int64, cat: Categorical }\nkey entity = "sym"\nkey time = "ts"\nexport ocat = $cat\n'
        )
        cat_out = rs.LiveEngine.build(cat_plan).put(
            {"sym": "A", "ts": 1, "cat": np.bytes_(b"TECH")}
        )
        assert cat_out["ocat"] == "TECH"
