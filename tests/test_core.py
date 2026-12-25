"""Self-contained core functional suite for ringstate-py (zero third-party deps beyond pyarrow).

1:1 isomorphic with packages/ringstate-ts/tests/test_core.mjs for Plan, StreamEngine,
and LiveEngine, plus Python-only BatchEngine evaluation and 3-mode bit-exact parity.
"""

from __future__ import annotations

import math

import pyarrow as pa
import pytest
import ringstate as rs

PANEL_SCHEMA = pa.schema(
    [
        pa.field("timestamp", pa.int64()),
        pa.field("symbol", pa.string()),
        pa.field("close", pa.float64()),
        pa.field("high", pa.float64()),
        pa.field("low", pa.float64()),
        pa.field("unused", pa.float64()),
    ]
)

ROLLING_AND_CS_SCRIPT = """
schema {
    timestamp: Int64
    symbol: String
    close: Float64
}
key entity = "symbol"
key time = "timestamp"

export ma2 = rolling_mean($close, 2).over("symbol")
export cs_rank = rank(ma2).over("timestamp")
"""

DOMAIN_SCRIPT = """
schema {
    timestamp: Int64
    symbol: String
    close: Float64
    high: Float64
    low: Float64
}
key entity = "symbol"
key time = "timestamp"

const W = 4
let ret1 = pct_change($close, 1).over("symbol")
export ma_w = rolling_mean($close, W).over("symbol")
export std_w = rolling_std($close, W).over("symbol")
export ema_w = ewm_mean($close, span=W).over("symbol")
export beta_hl = rolling_beta($high, $low, W).over("symbol")
export r2_hl = rolling_rsquare_xy($high, $low, W).over("symbol")
export cs_mean = mean(ma_w).over("timestamp")
export cs_rank = rank(ma_w).over("timestamp")
for k in [2, 3] {
    export lag_{k} = lag($close, k).over("symbol")
}
"""

OPTION_SCRIPT = """
schema {
    timestamp: Int64
    symbol: String
    spot: Float64
    strike: Float64
    tau: Float64
    rate: Float64
    div_yield: Float64
    vol: Float64
    is_call: Bool
}
key entity = "symbol"
key time = "timestamp"

export price = opt_price($is_call, $spot, $strike, $tau, $rate, $div_yield, $vol, model="bsm")
export delta = opt_delta($is_call, $spot, $strike, $tau, $rate, $div_yield, $vol, model="bsm")
export gamma = opt_gamma($is_call, $spot, $strike, $tau, $rate, $div_yield, $vol, model="bsm")
"""


def _sample_panel_table() -> pa.Table:
    return pa.table(
        {
            "timestamp": pa.array([1, 1, 2, 2, 3, 3, 4, 4], type=pa.int64()),
            "symbol": pa.array(["A", "B", "A", "B", "A", "B", "A", "B"], type=pa.string()),
            "close": pa.array([10.0, 20.0, 14.0, 18.0, 16.0, 22.0, 20.0, 16.0], type=pa.float64()),
            "high": pa.array([11.0, 21.5, 15.0, 19.0, 17.5, 23.0, 21.0, 17.5], type=pa.float64()),
            "low": pa.array([9.5, 19.0, 13.0, 17.0, 15.0, 21.0, 19.0, 15.0], type=pa.float64()),
            "unused": pa.array([0.0] * 8, type=pa.float64()),
        },
        schema=PANEL_SCHEMA,
    )


def _slice_ticks(table: pa.Table, timestamps: list[int]) -> pa.Table:
    ts_set = set(timestamps)
    mask = pa.array([ts in ts_set for ts in table["timestamp"].to_pylist()], type=pa.bool_())
    return table.filter(mask)


def test_plan_metadata_opt_limits_and_no_explain() -> None:
    plan = rs.compile(
        ROLLING_AND_CS_SCRIPT,
        opt_iter_limit=8,
        opt_node_limit=10_000,
    )
    assert isinstance(plan, rs.Plan)
    assert plan.entity_col == "symbol"
    assert plan.time_col == "timestamp"
    assert plan.is_streaming is True
    assert not hasattr(plan, "explain")

    assert set(plan.input_schema.names) == {"timestamp", "symbol", "close"}
    assert "unused" not in plan.input_schema.names
    assert set(plan.output_schema.names) == {"timestamp", "symbol", "ma2", "cs_rank"}


def test_engine_build_constructors_and_plan_reuse() -> None:
    plan = rs.compile(ROLLING_AND_CS_SCRIPT)

    b1 = rs.BatchEngine.build(plan)
    s1 = rs.StreamEngine.build(plan)
    l1 = rs.LiveEngine.build(plan)

    b2 = rs.batch(ROLLING_AND_CS_SCRIPT)
    s2 = rs.stream(ROLLING_AND_CS_SCRIPT)
    l2 = rs.live(ROLLING_AND_CS_SCRIPT)

    for eng in (b1, s1, l1, b2, s2, l2):
        assert eng.entity_col == "symbol"
        assert eng.time_col == "timestamp"
        assert set(eng.input_schema.names) == {"timestamp", "symbol", "close"}
        assert set(eng.output_schema.names) == {"timestamp", "symbol", "ma2", "cs_rank"}
        assert not hasattr(eng, "explain")

    # Cross-engine reuse via engine.plan()
    p_from_b = b2.plan()
    assert isinstance(p_from_b, rs.Plan)
    assert p_from_b.is_streaming is True
    s_from_b = rs.StreamEngine.build(p_from_b)
    l_from_s = rs.LiveEngine.build(s_from_b.plan())
    b_from_l = rs.BatchEngine.build(l_from_s.plan())

    table = _sample_panel_table()
    assert b2.eval(table).equals(b_from_l.eval(table))


def test_domain_operators_and_three_mode_bit_exact_parity() -> None:
    table = _sample_panel_table()
    plan = rs.compile(DOMAIN_SCRIPT)
    assert plan.is_streaming is True

    batch_out = rs.BatchEngine.build(plan).eval(table)

    stream_eng = rs.StreamEngine.build(plan)
    stream_parts = [stream_eng.step(_slice_ticks(table, [t])) for t in (1, 2, 3, 4)]
    stream_out = pa.concat_tables(stream_parts)
    assert batch_out.equals(stream_out)

    # Multi-tick step matches single-tick step
    stream_multi = rs.StreamEngine.build(plan)
    out_1 = stream_multi.step(_slice_ticks(table, [1]))
    out_234 = stream_multi.step(_slice_ticks(table, [2, 3, 4]))
    assert batch_out.equals(pa.concat_tables([out_1, out_234]))

    # LiveEngine full-tick step matches BatchEngine
    live_eng = rs.LiveEngine.build(plan)
    live_out = live_eng.step(table)
    assert batch_out.equals(live_out)


def test_option_pricing_bsm() -> None:
    opt_schema = pa.schema(
        [
            pa.field("timestamp", pa.int64()),
            pa.field("symbol", pa.string()),
            pa.field("spot", pa.float64()),
            pa.field("strike", pa.float64()),
            pa.field("tau", pa.float64()),
            pa.field("rate", pa.float64()),
            pa.field("div_yield", pa.float64()),
            pa.field("vol", pa.float64()),
            pa.field("is_call", pa.bool_()),
        ]
    )
    tick = pa.table(
        {
            "timestamp": [1, 1],
            "symbol": ["CALL_ATM", "PUT_ATM"],
            "spot": [100.0, 100.0],
            "strike": [100.0, 100.0],
            "tau": [0.5, 0.5],
            "rate": [0.05, 0.05],
            "div_yield": [0.0, 0.0],
            "vol": [0.20, 0.20],
            "is_call": [True, False],
        },
        schema=opt_schema,
    )
    plan = rs.compile(OPTION_SCRIPT)
    b_out = rs.BatchEngine.build(plan).eval(tick)
    s_out = rs.StreamEngine.build(plan).step(tick)
    assert b_out.equals(s_out)

    prices = s_out["price"].to_pylist()
    deltas = s_out["delta"].to_pylist()
    gammas = s_out["gamma"].to_pylist()
    assert prices[0] > 0.0 and prices[1] > 0.0
    # Put-call parity: C - P = S - K * exp(-r * tau)
    assert math.isclose(prices[0] - prices[1], 100.0 - 100.0 * math.exp(-0.05 * 0.5), abs_tol=1e-10)
    assert math.isclose(deltas[0] - deltas[1], 1.0, abs_tol=1e-10)
    assert math.isclose(gammas[0], gammas[1], abs_tol=1e-10)


def test_live_put_revision_commit_null_padding_and_guards() -> None:
    live_schema = pa.schema(
        [
            pa.field("timestamp", pa.int64()),
            pa.field("symbol", pa.string()),
            pa.field("close", pa.float64()),
        ]
    )
    plan = rs.compile(ROLLING_AND_CS_SCRIPT)
    live_eng = rs.LiveEngine.build(plan)

    # Tick 1: A=10, B=20
    p1_a = live_eng.put({"timestamp": 1, "symbol": "A", "close": 10.0})
    assert p1_a["ma2"] == 10.0
    assert p1_a["cs_rank"] is None

    # Guard: step() must fail without mutating state while uncommitted put() exists
    with pytest.raises(rs.RingStateError, match="uncommitted put"):
        live_eng.step(
            pa.table({"timestamp": [2, 2], "symbol": ["A", "B"], "close": [14.0, 18.0]}, schema=live_schema)
        )

    live_eng.put({"timestamp": 1, "symbol": "B", "close": 20.0})
    assert live_eng.num_entities == 2
    c1 = live_eng.commit()
    assert c1["ma2"].to_pylist() == [10.0, 20.0]
    assert c1["cs_rank"].to_pylist() == [1.0, 2.0]

    # Guard: empty commit() without pending data fails
    with pytest.raises(rs.RingStateError):
        live_eng.commit()

    # Tick 2: A revised 12.0 -> 14.0 (no double-counting); B missing -> null-padded on commit
    live_eng.put({"timestamp": 2, "symbol": "A", "close": 12.0})
    p2_rev = live_eng.put({"timestamp": 2, "symbol": "A", "close": 14.0})
    assert p2_rev["ma2"] == 12.0
    assert p2_rev["cs_rank"] is None
    c2 = live_eng.commit()

    # Tick 3: empty tick advanced via commit_at(3)
    c3 = live_eng.commit_at(3)

    # Verify sparse panel parity against BatchEngine and StreamEngine
    sparse = pa.table(
        {
            "timestamp": [1, 1, 2, 2, 3, 3],
            "symbol": ["A", "B", "A", "B", "A", "B"],
            "close": [10.0, 20.0, 14.0, None, None, None],
        },
        schema=live_schema,
    )
    batch_sparse = rs.BatchEngine.build(plan).eval(sparse)
    stream_sparse = rs.StreamEngine.build(plan).step(sparse)
    live_sparse = pa.concat_tables([c1, c2, c3])
    assert batch_sparse.equals(stream_sparse)
    assert batch_sparse.equals(live_sparse)


def test_diagnostics_and_offline_guard() -> None:
    base_schema = """
schema {
    timestamp: Int64
    symbol: String
    close: Float64
}
"""
    # E202: missing explicit .over(...)
    with pytest.raises(rs.RingStateError, match="E202"):
        rs.compile(base_schema + 'key entity = "symbol"\nkey time = "timestamp"\nexport x = rolling_mean($close, 3)')

    # E204: unsupported List type in schema block
    bad_schema_script = """
schema {
    timestamp: Int64
    symbol: String
    items: List(Float64)
}
key entity = "symbol"
key time = "timestamp"
export x = $items
"""
    with pytest.raises(rs.RingStateError, match="E204"):
        rs.compile(bad_schema_script)

    # E205: missing key config
    with pytest.raises(rs.RingStateError, match="E205"):
        rs.compile(base_schema + 'export x = rolling_mean($close, 2).over("symbol")')

    # E301: unknown variable
    with pytest.raises(rs.RingStateError, match="E301"):
        rs.compile(base_schema + 'key entity = "symbol"\nkey time = "timestamp"\nexport x = unknown_var + 1.0')

    # OfflineOnly plan (lead / lookahead shift) rejected by StreamEngine & LiveEngine
    offline_plan = rs.compile(
        base_schema + 'key entity = "symbol"\nkey time = "timestamp"\nexport lead = lag($close, -1).over("symbol")'
    )
    assert offline_plan.is_streaming is False
    with pytest.raises(rs.RingStateError, match="offline"):
        rs.StreamEngine.build(offline_plan)
    with pytest.raises(rs.RingStateError, match="offline"):
        rs.LiveEngine.build(offline_plan)


def test_script_only_schema_and_missing_e205() -> None:
    inline_script = """
schema {
    timestamp: Int64
    symbol: String
    close: Float64
}
key entity = "symbol"
key time = "timestamp"

export ma2 = rolling_mean($close, 2, min_samples=1).over("symbol")
export cs_rank = rank(ma2).over("timestamp")
"""
    plan = rs.compile(inline_script)
    assert plan.entity_col == "symbol"
    assert plan.time_col == "timestamp"
    assert plan.is_streaming is True
    assert set(plan.input_schema.names) == {"timestamp", "symbol", "close"}

    b = rs.batch(inline_script)
    s = rs.stream(inline_script)
    l = rs.live(inline_script)

    table = pa.table(
        {
            "timestamp": pa.array([1, 1, 2, 2], type=pa.int64()),
            "symbol": pa.array(["A", "B", "A", "B"], type=pa.string()),
            "close": pa.array([10.0, 20.0, 14.0, 18.0], type=pa.float64()),
        }
    )
    b_out = b.eval(table)
    s_out = s.step(table)
    l_out = l.step(table)
    assert b_out.equals(s_out)
    assert b_out.equals(l_out)

    # Missing in-script schema -> E205 across all compile entrypoints
    no_schema_script = 'key entity = "symbol"\nkey time = "timestamp"\nexport x = $close + 1.0'
    for fn in (rs.compile, rs.batch, rs.stream, rs.live, rs.BatchEngine.compile, rs.StreamEngine.compile, rs.LiveEngine.compile):
        with pytest.raises(rs.RingStateError, match="E205"):
            fn(no_schema_script)


def test_external_compile_consts_python() -> None:
    from datetime import date, time
    from decimal import Decimal

    script = """
schema {
    timestamp: Int64
    symbol: String
    close: Float64
    fee: Decimal(18, 6)
    trade_date: Date
    trade_time: Time
    sector: String
}
key entity = "symbol"
key time = "timestamp"

const W: Int64
const ALPHA: Float64
const FEE_RATE: Decimal(18, 6)
const CUTOFF: Date
const OPEN_TIME: Time
const USE_EMA: Bool
const WINDOWS: List[Int64]
const SECTORS: List[String]

for w in WINDOWS {
    export ma_{w} = rolling_mean($close, w).over("symbol") * ALPHA
}
export in_pool = is_in($sector, SECTORS)
export net_fee = $fee + FEE_RATE
export after_cutoff = $trade_date >= CUTOFF
export after_open = $trade_time >= OPEN_TIME
export selected = if(USE_EMA, ewm_mean($close, span=W).over("symbol"), rolling_mean($close, W).over("symbol"))
"""
    consts = {
        "W": 2,
        "ALPHA": 1.5,
        "FEE_RATE": Decimal("0.000250"),
        "CUTOFF": date(2024, 1, 2),
        "OPEN_TIME": time(9, 30, 0),
        "USE_EMA": True,
        "WINDOWS": [2, 3],
        "SECTORS": ["TECH", "FIN"],
    }
    plan = rs.compile(script, consts=consts)
    assert set(plan.output_schema.names) >= {"ma_2", "ma_3", "in_pool", "net_fee", "after_cutoff", "after_open", "selected"}

    table = pa.table(
        {
            "timestamp": pa.array([1, 2], type=pa.int64()),
            "symbol": pa.array(["AAPL", "AAPL"], type=pa.string()),
            "close": pa.array([10.0, 14.0], type=pa.float64()),
            "fee": pa.array([Decimal("1.000000"), Decimal("2.000000")], type=pa.decimal128(18, 6)),
            "trade_date": pa.array([date(2024, 1, 1), date(2024, 1, 3)], type=pa.date32()),
            "trade_time": pa.array([time(9, 29, 0), time(9, 31, 0)], type=pa.time64("ns")),
            "sector": pa.array(["TECH", "ENERGY"], type=pa.string()),
        }
    )
    b_out = rs.BatchEngine.build(plan).eval(table)
    s_out = rs.StreamEngine.build(plan).step(table)
    assert b_out.equals(s_out)
    assert b_out["in_pool"].to_pylist() == [True, False]
    assert b_out["after_cutoff"].to_pylist() == [False, True]
    assert b_out["after_open"].to_pylist() == [False, True]
    assert b_out["net_fee"].to_pylist() == [Decimal("1.000250"), Decimal("2.000250")]

    # Missing required const -> E205
    with pytest.raises(rs.RingStateError, match="E205"):
        rs.compile(script)

    # Extra undeclared const -> E301
    with pytest.raises(rs.RingStateError, match="E301"):
        rs.compile(script, consts={**consts, "EXTRA": 1})

    # Type mismatch -> E401
    with pytest.raises(rs.RingStateError, match="E401"):
        rs.compile(script, consts={**consts, "W": 2.5})

    # Temporal type tagging: date/time must not silently coerce to Int64 or each other
    with pytest.raises(rs.RingStateError, match="E401"):
        rs.compile(script, consts={**consts, "W": date(2024, 1, 2)})
    with pytest.raises(rs.RingStateError, match="E401"):
        rs.compile(script, consts={**consts, "CUTOFF": time(9, 30, 0)})

    # Timezone-aware datetime.time -> ValueError
    from datetime import UTC
    with pytest.raises(ValueError, match="timezone-naive"):
        rs.compile(script, consts={**consts, "OPEN_TIME": time(9, 30, 0, tzinfo=UTC)})

    # Non-str dict key -> TypeError
    bad_consts: object = {1: 2}
    with pytest.raises(TypeError, match="key must be str"):
        rs.compile(script, consts=bad_consts)  # ty: ignore[invalid-argument-type]


def test_plan_verify_lean_streaming_with_consts_and_offline() -> None:
    streaming_script = """
schema {
    timestamp: Int64
    symbol: String
    close: Float64
}
key entity = "symbol"
key time = "timestamp"

const W: Int64
const SCALE: Float64

export ma = rolling_mean($close, W).over("symbol") * SCALE
export rk = rank(ma).over("timestamp")
"""
    streaming_plan = rs.compile(streaming_script, consts={"W": 3, "SCALE": 2.0})
    assert streaming_plan.is_streaming is True
    res = streaming_plan.verify_lean()
    assert isinstance(res, rs.LeanVerification)
    assert res.passed is True
    assert res.issues == []

    offline_script = """
schema {
    timestamp: Int64
    symbol: String
    close: Float64
}
key entity = "symbol"
key time = "timestamp"

export fut = lag($close, -1).over("symbol")
"""
    offline_plan = rs.compile(offline_script)
    assert offline_plan.is_streaming is False
    offline_res = offline_plan.verify_lean()
    assert isinstance(offline_res, rs.LeanVerification)
    assert offline_res.passed is False
    assert len(offline_res.issues) > 0


def test_resample_mtf_three_mode_parity_and_lean() -> None:
    mtf_script = """
schema {
    timestamp: Datetime("ms")
    symbol: String
    close: Float64
    volume: Float64
}
key entity = "symbol"
key time = "timestamp"

resample m5 = "5m" (session = "cn_a", align = "live", closed = "right", pre_open = "merge_first") {
    let c = last($close)
    let vwap = sum($close * $volume) / sum($volume)
    export ma2 = rolling_mean(c, 2).over("symbol")
    export rk = rank(vwap).over("timestamp")
}

resample m15 = "15m" (session = "cn_a", align = "closed", closed = "right", pre_open = "merge_first") {
    let c = last($close)
    export ma2 = rolling_mean(c, 2).over("symbol")
    export rk = rank(c).over("timestamp")
}

export m5_ma2 = m5.ma2
export m5_rk = m5.rk
export m15_ma2 = m15.ma2
export m15_rk = m15.rk
export spread = ($close - m5.ma2) + m5.rk
"""
    # 2024-02-02 (Friday): 09:25 auction + 09:31..=10:00 (31 ticks x 2 symbols = 62 rows)
    day_ms = 86_400_000
    min_ms = 60_000
    day = 19_755
    times = [day * day_ms + (9 * 60 + 25) * min_ms] + [
        day * day_ms + (9 * 60 + 30 + m) * min_ms for m in range(1, 31)
    ]

    ts_col: list[int] = []
    sym_col: list[str] = []
    close_col: list[float] = []
    vol_col: list[float] = []
    for ti, t in enumerate(times):
        for si, sym in enumerate(("A", "B")):
            ts_col.append(t)
            sym_col.append(sym)
            close_col.append(100.0 + si * 10.0 + ti * 0.5 + math.sin(ti * 0.4 + si))
            vol_col.append(100.0 + ((ti * 7 + si * 11) % 40))

    table = pa.table(
        {
            "timestamp": pa.array(ts_col, type=pa.timestamp("ms")),
            "symbol": pa.array(sym_col, type=pa.string()),
            "close": pa.array(close_col, type=pa.float64()),
            "volume": pa.array(vol_col, type=pa.float64()),
        }
    )

    plan = rs.compile(mtf_script)
    assert plan.is_streaming is True
    lean_res = plan.verify_lean()
    assert isinstance(lean_res, rs.LeanVerification)
    assert lean_res.passed is True
    assert lean_res.issues == []

    batch_out = rs.BatchEngine.build(plan).eval(table)
    stream_out = rs.StreamEngine.build(plan).step(table)
    live_out = rs.LiveEngine.build(plan).step(table)

    assert batch_out.equals(stream_out)
    assert batch_out.equals(live_out)
    # After 10:00 (two closed 15m bars: 09:30-09:45 & 09:45-10:00), m15_ma2 must be populated
    assert batch_out["m15_ma2"].to_pylist()[-1] is not None


def test_viewgraph_extensions_three_mode_parity_and_lean() -> None:
    vg_script = """
schema {
    timestamp: Datetime("ms")
    symbol: String
    sector: String
    close: Float64
    ret: Float64
    volume: Float64
}
key entity = "symbol"
key time = "timestamp"

resample m5 = "5m" (align = "live") {
    let c = last($close)
    let v = mean($volume)
    export ma2 = rolling_mean(c, 2).over("symbol")
    export vol_m5 = v
}

group_view sector_idx (by = $sector) {
    let s_ret = mean($ret)
    let s_vol = sum($volume)
    export mom = rolling_sum(s_ret, 3).over("sector")
    export rk = rank(s_vol, pct = true).over("timestamp")
}

resample dv = dollar_bar($close * $volume, threshold = 20000.0, align = "live") {
    let c = last($close)
    export ma2 = rolling_mean(c, 2).over("symbol")
}

event_view big_vol (when = $volume > 1.15 * m5.vol_m5) {
    export ev_ret = rolling_mean($ret, 3).over("symbol")
}

export sec_mom = sector_idx.mom
export sec_rk = sector_idx.rk
export dv_ma2 = dv.ma2
export ev_ret = big_vol.ev_ret
export alpha = ($close - dv.ma2) + fill_null(sector_idx.mom, 0.0) + fill_null(big_vol.ev_ret, 0.0)
"""
    day_ms = 86_400_000
    min_ms = 60_000
    day = 19_755
    syms = [("A", "Tech"), ("B", "Tech"), ("C", "Fin"), ("D", None)]

    ts_col: list[int] = []
    sym_col: list[str] = []
    sec_col: list[str | None] = []
    close_col: list[float] = []
    ret_col: list[float] = []
    vol_col: list[float] = []

    for m in range(1, 21):
        t = day * day_ms + (9 * 60 + 30 + m) * min_ms
        for si, (sym, sec) in enumerate(syms):
            ts_col.append(t)
            sym_col.append(sym)
            sec_col.append(sec)
            close_col.append(100.0 + si * 10.0 + m * 0.6)
            ret_col.append(math.sin(m * 0.35 + si) * 0.02)
            vol_col.append(220.0 if (m + si) % 3 == 0 else 80.0)

    table = pa.table(
        {
            "timestamp": pa.array(ts_col, type=pa.timestamp("ms")),
            "symbol": pa.array(sym_col, type=pa.string()),
            "sector": pa.array(sec_col, type=pa.string()),
            "close": pa.array(close_col, type=pa.float64()),
            "ret": pa.array(ret_col, type=pa.float64()),
            "volume": pa.array(vol_col, type=pa.float64()),
        }
    )

    plan = rs.compile(vg_script)
    assert plan.is_streaming is True
    lean_res = plan.verify_lean()
    assert isinstance(lean_res, rs.LeanVerification)
    assert lean_res.passed is True
    assert lean_res.issues == []

    batch_out = rs.BatchEngine.build(plan).eval(table)
    stream_out = rs.StreamEngine.build(plan).step(table)
    live_out = rs.LiveEngine.build(plan).step(table)

    assert batch_out.equals(stream_out)
    assert batch_out.equals(live_out)
    assert any(v is not None for v in batch_out["ev_ret"].to_pylist())
    assert batch_out["dv_ma2"].to_pylist()[-1] is not None
    # Entity D (null sector) must have null sector_idx outputs
    assert batch_out["sec_mom"].to_pylist()[3] is None


def test_stream_and_live_dumps_loads_bit_exact_and_errors() -> None:
    script = """
schema {
    timestamp: Int64
    symbol: String
    close: Float64
}
key entity = "symbol"
key time = "timestamp"
export ema = ewm_mean($close, span = 4).over("symbol")
export ma = rolling_mean($close, 3).over("symbol")
export rk = rank(ema).over("timestamp")
"""
    plan = rs.compile(script)
    ticks = [
        pa.table(
            {
                "timestamp": pa.array([t, t], type=pa.int64()),
                "symbol": pa.array(["A", "B"], type=pa.string()),
                "close": pa.array([10.0 + t * 1.25, 20.0 + t * 0.75], type=pa.float64()),
            }
        )
        for t in range(1, 9)
    ]
    full_table = pa.concat_tables(ticks)

    ref_stream = rs.StreamEngine.build(plan).step(full_table)

    # StreamEngine split-run: ticks 0..4 -> dumps() -> new + loads() -> ticks 4..8
    s1 = rs.StreamEngine.build(plan)
    head_s = s1.step(pa.concat_tables(ticks[:4]))
    blob_s = s1.dumps()
    assert isinstance(blob_s, bytes)
    assert blob_s == s1.dumps()
    s2 = rs.StreamEngine.build(plan)
    s2.loads(blob_s)
    tail_s = s2.step(pa.concat_tables(ticks[4:]))
    assert pa.concat_tables([head_s, tail_s]).equals(ref_stream)

    # LiveEngine split-run with uncommitted put rejection & corrupt payload rejection
    l1 = rs.LiveEngine.build(plan)
    head_l = l1.step(pa.concat_tables(ticks[:4]))
    blob_l = l1.dumps()
    assert blob_l == l1.dumps()

    l1.put({"timestamp": 5, "symbol": "A", "close": 16.25})
    with pytest.raises(rs.RingStateError):
        l1.dumps()

    l2 = rs.LiveEngine.build(plan)
    with pytest.raises(rs.RingStateError):
        l2.loads(blob_l[:-1])
    l2.loads(blob_l)
    tail_l = l2.step(pa.concat_tables(ticks[4:]))
    assert pa.concat_tables([head_l, tail_l]).equals(ref_stream)






