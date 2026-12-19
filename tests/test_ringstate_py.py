"""End-to-end pytest suite for ringstate-py pure-Arrow BoltFFI bindings."""

from __future__ import annotations

import ctypes
from dataclasses import dataclass
import math
from typing import NamedTuple

import polars as pl
import pyarrow as pa
import pytest

import ringstate as rs


ROLLING_AND_CS_SCRIPT = """
key entity = "symbol"
key time = "timestamp"
ma2 = MEAN($close, 2).over("symbol")
cs_rank = RANK(ma2).over("timestamp")
"""

PANEL_SCHEMA = pa.schema(
    [
        pa.field("timestamp", pa.int64()),
        pa.field("symbol", pa.string()),
        pa.field("close", pa.float64()),
        pa.field("unused", pa.float64()),
    ]
)


def _assert_tables_equal(actual: pa.Table, expected: pa.Table) -> None:
    """Compare two Arrow tables column-by-column, treating NaN == NaN and None == None."""
    assert actual.column_names == expected.column_names
    assert actual.num_rows == expected.num_rows
    for name in actual.column_names:
        a_vals = actual[name].to_pylist()
        e_vals = expected[name].to_pylist()
        for row_idx, (av, ev) in enumerate(zip(a_vals, e_vals, strict=True)):
            if av is None or ev is None:
                assert av is None and ev is None, (
                    f"col={name} row={row_idx}: {av!r} != {ev!r}"
                )
            elif isinstance(av, float) and isinstance(ev, float):
                if math.isnan(av) or math.isnan(ev):
                    assert math.isnan(av) and math.isnan(ev), (
                        f"col={name} row={row_idx}: {av!r} != {ev!r}"
                    )
                else:
                    assert av == pytest.approx(ev, rel=1e-12, abs=1e-12), (
                        f"col={name} row={row_idx}: {av!r} != {ev!r}"
                    )
            else:
                assert av == ev, f"col={name} row={row_idx}: {av!r} != {ev!r}"


def _sample_panel_table() -> pa.Table:
    return pa.table(
        {
            "timestamp": [1, 1, 2, 2, 3, 3, 4, 4],
            "symbol": ["A", "B", "A", "B", "A", "B", "A", "B"],
            "close": [10.0, 20.0, 14.0, 18.0, 16.0, 22.0, 20.0, 16.0],
            "unused": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0],
        },
        schema=PANEL_SCHEMA,
    )


def test_compile_pa_and_pl_schema_and_plan_metadata() -> None:
    plan_pa = rs.compile(ROLLING_AND_CS_SCRIPT, PANEL_SCHEMA)

    assert isinstance(plan_pa, rs.Plan)
    assert plan_pa.entity_col == "symbol"
    assert plan_pa.time_col == "timestamp"
    assert plan_pa.is_streaming is True
    assert isinstance(plan_pa.explain(), str) and len(plan_pa.explain()) > 0

    # input_schema contains only keys + referenced columns (not 'unused')
    assert set(plan_pa.input_schema.names) == {"timestamp", "symbol", "close"}
    assert "unused" not in plan_pa.input_schema.names
    assert set(plan_pa.output_schema.names) == {"timestamp", "symbol", "ma2", "cs_rank"}

    # Compiling from polars.Schema produces identical Plan metadata
    pl_df = pl.from_arrow(_sample_panel_table())
    plan_pl = rs.compile(ROLLING_AND_CS_SCRIPT, pl_df.schema)
    assert plan_pl.entity_col == plan_pa.entity_col
    assert plan_pl.time_col == plan_pa.time_col
    assert plan_pl.is_streaming == plan_pa.is_streaming
    assert plan_pl.input_schema.names == plan_pa.input_schema.names
    assert plan_pl.output_schema.names == plan_pa.output_schema.names
    assert plan_pl.explain() == plan_pa.explain()


def test_plan_reuse_and_one_step_convenience_constructors() -> None:
    plan = rs.compile(ROLLING_AND_CS_SCRIPT, PANEL_SCHEMA)

    b1 = rs.BatchEngine.build(plan)
    s1 = rs.StreamEngine.build(plan)
    l1 = rs.LiveEngine.build(plan)

    b2 = rs.batch(ROLLING_AND_CS_SCRIPT, PANEL_SCHEMA)
    s2 = rs.stream(ROLLING_AND_CS_SCRIPT, PANEL_SCHEMA)
    l2 = rs.live(ROLLING_AND_CS_SCRIPT, PANEL_SCHEMA)

    for eng in (b1, s1, l1, b2, s2, l2):
        assert eng.entity_col == "symbol"
        assert eng.time_col == "timestamp"
        assert set(eng.input_schema.names) == {"timestamp", "symbol", "close"}
        assert set(eng.output_schema.names) == {"timestamp", "symbol", "ma2", "cs_rank"}
        assert eng.explain() == plan.explain()


def test_batch_eval_accepts_pyarrow_table_record_batch_and_polars_df() -> None:
    table = _sample_panel_table()
    pl_df = pl.from_arrow(table)
    batch_record = table.combine_chunks().to_batches()[0]

    engine = rs.batch(ROLLING_AND_CS_SCRIPT, PANEL_SCHEMA)
    out_pa = engine.eval(table)
    out_pl = engine.eval(pl_df)
    out_rb = engine.eval(batch_record)

    assert isinstance(out_pa, pa.Table)
    assert out_pa.column_names == ["ma2", "cs_rank"]
    _assert_tables_equal(out_pa, out_pl)
    _assert_tables_equal(out_pa, out_rb)


def test_stream_step_single_tick_and_multi_tick_match_batch() -> None:
    table = _sample_panel_table()
    plan = rs.compile(ROLLING_AND_CS_SCRIPT, PANEL_SCHEMA)

    batch_out = rs.BatchEngine.build(plan).eval(table)

    # 1 tick followed by 3 ticks in a single StreamEngine.step call
    stream_eng = rs.StreamEngine.build(plan)
    tick1 = table.slice(0, 2)  # timestamp == 1 (A, B)
    ticks_2_to_4 = table.slice(2, 6)  # timestamps 2, 3, 4 (A, B)

    out1 = stream_eng.step(tick1)
    out_rest = stream_eng.step(ticks_2_to_4)

    assert out1.num_rows == 2
    assert out_rest.num_rows == 6
    combined = pa.concat_tables([out1, out_rest])
    _assert_tables_equal(combined, batch_out)


def test_live_put_semantic_b_revision_and_flush_null_padding_match_batch() -> None:
    """Verify Semantic-B intra-bar revision (zero double-counting), null CS preview,
    constant output_schema, and null-padded flush() parity vs sparse BatchEngine."""
    live_schema = pa.schema(
        [
            pa.field("timestamp", pa.int64()),
            pa.field("symbol", pa.string()),
            pa.field("close", pa.float64()),
        ]
    )
    plan = rs.compile(ROLLING_AND_CS_SCRIPT, live_schema)
    live_eng = rs.LiveEngine.build(plan)

    def make_row(ts: int, sym: str, close: float) -> pa.Table:
        return pa.table(
            {"timestamp": [ts], "symbol": [sym], "close": [close]},
            schema=live_schema,
        )

    # Tick 1: A=10.0, B=20.0 -> then revise A at ts=1 to 12.0 (Semantic B: NO double counting)
    p1 = live_eng.put(make_row(1, "A", 10.0))
    assert p1.num_rows == 1
    assert p1.column_names == ["ma2", "cs_rank"]
    assert p1["ma2"].to_pylist() == [pytest.approx(10.0)]
    assert p1["cs_rank"].to_pylist() == [None]

    p1_rev = live_eng.put(make_row(1, "A", 12.0))
    assert p1_rev.num_rows == 1
    assert p1_rev.schema.equals(p1.schema)
    assert p1_rev["cs_rank"].to_pylist() == [None]
    # Revising ts=1 must replace 10.0 with 12.0 (NOT average 10.0 and 12.0 into 11.0!)
    assert p1_rev["ma2"].to_pylist() == [pytest.approx(12.0)]

    p1_b = live_eng.put(make_row(1, "B", 20.0))
    assert p1_b["cs_rank"].to_pylist() == [None]
    assert live_eng.num_entities == 2

    f1 = live_eng.flush()
    assert f1.num_rows == 2
    assert f1.schema.equals(p1.schema)

    # Tick 2: A=16.0 (revised to 18.0), B=24.0
    p2_a_initial = live_eng.put(make_row(2, "A", 16.0))
    assert p2_a_initial["ma2"].to_pylist() == [pytest.approx(14.0)]  # (12 + 16) / 2
    assert p2_a_initial["cs_rank"].to_pylist() == [None]

    p2_a_rev = live_eng.put(make_row(2, "A", 18.0))
    assert p2_a_rev["ma2"].to_pylist() == [pytest.approx(15.0)]  # (12 + 18) / 2, NOT (16 + 18) / 2
    assert p2_a_rev["cs_rank"].to_pylist() == [None]

    live_eng.put(make_row(2, "B", 24.0))
    f2 = live_eng.flush()

    # Tick 3: only A arrives (22.0); B is silent -> flush_at(3) null-pads B!
    live_eng.put(make_row(3, "A", 22.0))
    f3 = live_eng.flush_at(3)
    assert f3.num_rows == 2

    live_all = pa.concat_tables([f1, f2, f3])

    # Expected sparse panel for BatchEngine: finalized values with B=null at ts=3
    sparse_panel = pa.table(
        {
            "timestamp": [1, 1, 2, 2, 3, 3],
            "symbol": ["A", "B", "A", "B", "A", "B"],
            "close": [12.0, 20.0, 18.0, 24.0, 22.0, None],
        },
        schema=live_schema,
    )
    batch_all = rs.BatchEngine.build(plan).eval(sparse_panel)
    _assert_tables_equal(live_all, batch_all)


def test_compile_errors_e204_e205_e301() -> None:
    # E204: unsupported Arrow list type in schema
    bad_type_schema = pa.schema(
        [
            pa.field("timestamp", pa.int64()),
            pa.field("symbol", pa.string()),
            pa.field("vals", pa.list_(pa.float64())),
        ]
    )
    with pytest.raises(rs.RingStateError, match="E204"):
        rs.compile(
            'key entity = "symbol"\nkey time = "timestamp"\nx = $timestamp + 1',
            bad_type_schema,
        )

    # E205: missing entity_col / time_col keys
    with pytest.raises(rs.RingStateError, match="E205"):
        rs.compile("x = $close + 1.0", PANEL_SCHEMA)

    # E301: key column missing from schema
    with pytest.raises(rs.RingStateError, match="E301"):
        rs.compile(
            "x = $close + 1.0",
            PANEL_SCHEMA,
            entity_col="nonexistent_entity",
            time_col="timestamp",
        )


def test_live_step_single_and_multi_tick_and_uncommitted_put_guard() -> None:
    table = _sample_panel_table()
    plan = rs.compile(ROLLING_AND_CS_SCRIPT, PANEL_SCHEMA)

    batch_out = rs.BatchEngine.build(plan).eval(table)
    stream_eng = rs.StreamEngine.build(plan)
    live_eng = rs.LiveEngine.build(plan)

    tick1 = table.slice(0, 2)  # timestamp == 1 (A, B)
    ticks_2_to_4 = table.slice(2, 6)  # timestamps 2, 3, 4 (A, B)

    # 1 tick followed by 3 ticks in one call matches both StreamEngine and BatchEngine
    live_1 = live_eng.step(tick1)
    live_rest = live_eng.step(ticks_2_to_4)
    stream_1 = stream_eng.step(tick1)
    stream_rest = stream_eng.step(ticks_2_to_4)

    _assert_tables_equal(live_1, stream_1)
    _assert_tables_equal(live_rest, stream_rest)
    _assert_tables_equal(pa.concat_tables([live_1, live_rest]), batch_out)

    # Uncommitted put() must cause live.step() to raise RingStateError without mutating state,
    # and calling flush() must cleanly recover so subsequent live.step() succeeds.
    live_eng.put({"timestamp": 5, "symbol": "A", "close": 24.0})
    live_eng.put({"timestamp": 5, "symbol": "B", "close": 14.0})

    tick6 = pa.table(
        {
            "timestamp": [6, 6],
            "symbol": ["A", "B"],
            "close": [26.0, 12.0],
            "unused": [9.0, 10.0],
        },
        schema=PANEL_SCHEMA,
    )
    with pytest.raises(rs.RingStateError, match="uncommitted"):
        live_eng.step(tick6)

    # State was not mutated by the failed step: flush() still commits tick 5 cleanly
    out5 = live_eng.flush()
    assert out5.num_rows == 2
    out6 = live_eng.step(tick6)
    assert out6.num_rows == 2

    full_panel = pa.concat_tables(
        [
            table,
            pa.table(
                {
                    "timestamp": [5, 5],
                    "symbol": ["A", "B"],
                    "close": [24.0, 14.0],
                    "unused": [0.0, 0.0],
                },
                schema=PANEL_SCHEMA,
            ),
            tick6,
        ]
    )
    expected_full = rs.BatchEngine.build(plan).eval(full_panel)
    _assert_tables_equal(pa.concat_tables([live_1, live_rest, out5, out6]), expected_full)


def test_live_put_row_objects_all_six_types_and_validation() -> None:
    live_schema = pa.schema(
        [
            pa.field("timestamp", pa.int64()),
            pa.field("symbol", pa.string()),
            pa.field("close", pa.float64()),
        ]
    )
    plan = rs.compile(ROLLING_AND_CS_SCRIPT, live_schema)
    live_eng = rs.LiveEngine.build(plan)

    # 1. dict (Mapping)
    dict_row = {"timestamp": 1, "symbol": "A", "close": 10.0}

    # 2. ctypes.Structure (with c_char bytes -> UTF-8 str decoding)
    class CQuote(ctypes.Structure):
        _fields_ = [
            ("timestamp", ctypes.c_int64),
            ("symbol", ctypes.c_char * 8),
            ("close", ctypes.c_double),
        ]

    ctypes_row = CQuote(timestamp=1, symbol=b"B", close=20.0)

    # 3a. Pydantic v2 protocol (model_dump)
    class FakePydanticV2:
        def __init__(self, timestamp: int, symbol: str, close: float) -> None:
            self._data = {"timestamp": timestamp, "symbol": symbol, "close": close}

        def model_dump(self) -> dict[str, object]:
            return dict(self._data)

    # 3b. Pydantic v1 protocol (dict + __fields__)
    class FakePydanticV1:
        __fields__ = {"timestamp": None, "symbol": None, "close": None}

        def __init__(self, timestamp: int, symbol: str, close: float) -> None:
            self._data = {"timestamp": timestamp, "symbol": symbol, "close": close}

        def dict(self) -> dict[str, object]:
            return dict(self._data)

    # 4. stdlib @dataclass
    @dataclass
    class QuoteDC:
        timestamp: int
        symbol: str
        close: float

    # 5. NamedTuple
    class QuoteNT(NamedTuple):
        timestamp: int
        symbol: str
        close: float

    # 6. Duck-typed NumPy structured scalar (np.void) & 1-row structured ndarray
    class _FakeScalar:
        def __init__(self, value: object) -> None:
            self._v = value

        def item(self) -> object:
            return self._v

    class _FakeDType:
        names = ("timestamp", "symbol", "close")

    class FakeNumpyVoid:
        dtype = _FakeDType()
        ndim = 0

        def __init__(self, timestamp: int, symbol: bytes, close: float) -> None:
            self._fields = {
                "timestamp": _FakeScalar(timestamp),
                "symbol": _FakeScalar(symbol),
                "close": _FakeScalar(close),
            }

        def __getitem__(self, key: str) -> _FakeScalar:
            return self._fields[key]

    class FakeNumpyStructuredArray:
        dtype = _FakeDType()
        ndim = 1

        def __init__(self, rows: list[FakeNumpyVoid]) -> None:
            self._rows = rows
            self.shape = (len(rows),)

        def __len__(self) -> int:
            return len(self._rows)

        def __getitem__(self, idx: int) -> FakeNumpyVoid:
            return self._rows[idx]

    # Tick 1: dict (A) + ctypes.Structure (B)
    live_eng.put(dict_row)
    live_eng.put(ctypes_row)
    f1 = live_eng.flush()

    # Tick 2: Pydantic v2 (A) + Pydantic v1 (B)
    live_eng.put(FakePydanticV2(2, "A", 14.0))
    live_eng.put(FakePydanticV1(2, "B", 18.0))
    f2 = live_eng.flush()

    # Tick 3: @dataclass (A) + NamedTuple (B)
    live_eng.put(QuoteDC(3, "A", 16.0))
    live_eng.put(QuoteNT(3, "B", 22.0))
    f3 = live_eng.flush()

    # Tick 4: duck-typed np.void (A, bytes symbol) + 1-row structured ndarray (B, bytes symbol)
    live_eng.put(FakeNumpyVoid(4, b"A", 20.0))
    live_eng.put(FakeNumpyStructuredArray([FakeNumpyVoid(4, b"B", 16.0)]))
    f4 = live_eng.flush()

    live_all = pa.concat_tables([f1, f2, f3, f4])
    expected_panel = pa.table(
        {
            "timestamp": [1, 1, 2, 2, 3, 3, 4, 4],
            "symbol": ["A", "B", "A", "B", "A", "B", "A", "B"],
            "close": [10.0, 20.0, 14.0, 18.0, 16.0, 22.0, 20.0, 16.0],
        },
        schema=live_schema,
    )
    batch_all = rs.BatchEngine.build(plan).eval(expected_panel)
    _assert_tables_equal(live_all, batch_all)

    # Validation errors: unknown column -> ValueError
    with pytest.raises(ValueError, match="Unknown column"):
        live_eng.put({"timestamp": 5, "symbol": "A", "close": 25.0, "unknown_col": 1.0})

    # Validation errors: multi-row structured ndarray -> ValueError
    with pytest.raises(ValueError, match="single-row"):
        live_eng.put(
            FakeNumpyStructuredArray(
                [FakeNumpyVoid(5, b"A", 25.0), FakeNumpyVoid(5, b"B", 15.0)]
            )
        )

    # Validation errors: unsupported row object type -> TypeError
    with pytest.raises(TypeError, match="Unsupported row object"):
        live_eng.put(12345)


def test_zero_dep_tabular_inputs_eval_and_step() -> None:
    live_schema = pa.schema(
        [
            pa.field("timestamp", pa.int64()),
            pa.field("symbol", pa.string()),
            pa.field("close", pa.float64()),
        ]
    )
    plan = rs.compile(ROLLING_AND_CS_SCRIPT, live_schema)
    baseline_table = pa.table(
        {
            "timestamp": [1, 1, 2, 2, 3, 3, 4, 4],
            "symbol": ["A", "B", "A", "B", "A", "B", "A", "B"],
            "close": [10.0, 20.0, 14.0, 18.0, 16.0, 22.0, 20.0, 16.0],
        },
        schema=live_schema,
    )
    batch_eng = rs.BatchEngine.build(plan)
    expected = batch_eng.eval(baseline_table)

    # 1. Arrow PyCapsule producer (__arrow_c_stream__)
    class PyCapsuleTable:
        def __init__(self, tbl: pa.Table) -> None:
            self._tbl = tbl

        def __arrow_c_stream__(self, requested_schema: object = None) -> object:
            return self._tbl.__arrow_c_stream__(requested_schema=requested_schema)

    _assert_tables_equal(batch_eng.eval(PyCapsuleTable(baseline_table)), expected)
    _assert_tables_equal(
        rs.StreamEngine.build(plan).step(PyCapsuleTable(baseline_table)), expected
    )
    _assert_tables_equal(
        rs.LiveEngine.build(plan).step(PyCapsuleTable(baseline_table)), expected
    )

    # 2. Columnar dict[str, list]
    col_dict = {
        "timestamp": [1, 1, 2, 2, 3, 3, 4, 4],
        "symbol": ["A", "B", "A", "B", "A", "B", "A", "B"],
        "close": [10.0, 20.0, 14.0, 18.0, 16.0, 22.0, 20.0, 16.0],
    }
    _assert_tables_equal(batch_eng.eval(col_dict), expected)
    _assert_tables_equal(rs.StreamEngine.build(plan).step(col_dict), expected)
    _assert_tables_equal(rs.LiveEngine.build(plan).step(col_dict), expected)

    # 3. Duck-typed 1D NumPy structured array (with bytes symbol column)
    class _FakeCol:
        def __init__(self, values: list[object]) -> None:
            self._values = values

        def tolist(self) -> list[object]:
            return list(self._values)

    class _FakeStructDType:
        names = ("timestamp", "symbol", "close")

    class FakeStructured1D:
        dtype = _FakeStructDType()
        ndim = 1
        shape = (8,)

        def __init__(self) -> None:
            self._cols = {
                "timestamp": _FakeCol([1, 1, 2, 2, 3, 3, 4, 4]),
                "symbol": _FakeCol([b"A", b"B", b"A", b"B", b"A", b"B", b"A", b"B"]),
                "close": _FakeCol([10.0, 20.0, 14.0, 18.0, 16.0, 22.0, 20.0, 16.0]),
            }

        def __getitem__(self, key: str) -> _FakeCol:
            return self._cols[key]

    _assert_tables_equal(batch_eng.eval(FakeStructured1D()), expected)
    _assert_tables_equal(rs.StreamEngine.build(plan).step(FakeStructured1D()), expected)
    _assert_tables_equal(rs.LiveEngine.build(plan).step(FakeStructured1D()), expected)

    # 3b. Real NumPy structured array & columnar dict[str, np.ndarray] if numpy is installed
    try:
        import numpy as np
    except ImportError:
        np = None
    if np is not None:
        dt = np.dtype([("timestamp", "i8"), ("symbol", "S4"), ("close", "f8")])
        np_struct = np.array(
            [
                (1, b"A", 10.0),
                (1, b"B", 20.0),
                (2, b"A", 14.0),
                (2, b"B", 18.0),
                (3, b"A", 16.0),
                (3, b"B", 22.0),
                (4, b"A", 20.0),
                (4, b"B", 16.0),
            ],
            dtype=dt,
        )
        _assert_tables_equal(batch_eng.eval(np_struct), expected)
        _assert_tables_equal(rs.StreamEngine.build(plan).step(np_struct), expected)

        np_col_dict = {
            "timestamp": np.array([1, 1, 2, 2, 3, 3, 4, 4], dtype=np.int64),
            "symbol": np.array(["A", "B", "A", "B", "A", "B", "A", "B"]),
            "close": np.array([10.0, 20.0, 14.0, 18.0, 16.0, 22.0, 20.0, 16.0], dtype=np.float64),
        }
        _assert_tables_equal(batch_eng.eval(np_col_dict), expected)
        _assert_tables_equal(rs.LiveEngine.build(plan).step(np_col_dict), expected)

        # Unnamed 2D numpy array -> TypeError
        with pytest.raises(TypeError, match="unnamed"):
            batch_eng.eval(np.zeros((4, 3), dtype=np.float64))

    # 4. Real Pandas DataFrame if pandas is installed
    try:
        import pandas as pd
    except ImportError:
        pd = None
    if pd is not None:
        pdf = pd.DataFrame(col_dict)
        _assert_tables_equal(batch_eng.eval(pdf), expected)
        _assert_tables_equal(rs.StreamEngine.build(plan).step(pdf), expected)
        _assert_tables_equal(rs.LiveEngine.build(plan).step(pdf), expected)

    # 5. Validation errors
    class _UnnamedArray:
        class _DT:
            names = None

        dtype = _DT()
        ndim = 2
        shape = (4, 3)

    with pytest.raises(TypeError, match="unnamed"):
        batch_eng.eval(_UnnamedArray())

    class _Struct2D:
        dtype = _FakeStructDType()
        ndim = 2
        shape = (2, 4)

    with pytest.raises(ValueError, match="1D structured"):
        batch_eng.eval(_Struct2D())

    with pytest.raises(ValueError, match="empty"):
        batch_eng.eval({})

    with pytest.raises(ValueError, match="Unknown column"):
        batch_eng.eval({"timestamp": [1], "symbol": ["A"], "close": [10.0], "bogus": [1.0]})

    with pytest.raises(ValueError, match="same length"):
        batch_eng.eval({"timestamp": [1, 2], "symbol": ["A"], "close": [10.0, 20.0]})

    with pytest.raises(TypeError, match="Unsupported tabular input"):
        batch_eng.eval(12345)
