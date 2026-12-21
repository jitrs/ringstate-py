"""Self-contained performance & bit-exact parity benchmark suite for ringstate-py.

1:1 isomorphic with packages/ringstate-ts/tests/bench.mjs for StreamEngine and
LiveEngine, plus Python-only BatchEngine benchmarks. Uses zero third-party
dependencies beyond pyarrow.

Usage:
    python packages/ringstate-py/tests/bench.py
    python packages/ringstate-py/tests/bench.py --json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import statistics
import struct
import time
from pathlib import Path
from typing import Any

import pyarrow as pa
import ringstate as rs

QNAN_LE = struct.pack("<Q", 0x7FF8000000000000)

WORKLOADS: list[dict[str, Any]] = [
    {
        "name": "momentum_cs",
        "kind": "panel",
        "entities": 64,
        "ticks": 128,
        "script": """
schema {
    timestamp: Int64
    symbol: String
    close: Float64
}
key entity = "symbol"
key time = "timestamp"

let ret1 = pct_change($close, 1).over("symbol")
export ma_5 = rolling_mean($close, 5).over("symbol")
export ma_20 = rolling_mean($close, 20).over("symbol")
export mom_10 = rolling_mean(ret1, 10).over("symbol")
export cs_rank = rank(ma_5 / ma_20).over("timestamp")
""",
    },
    {
        "name": "multi_window_panel",
        "kind": "panel",
        "entities": 64,
        "ticks": 128,
        "script": """
schema {
    timestamp: Int64
    symbol: String
    close: Float64
}
key entity = "symbol"
key time = "timestamp"

let ret1 = pct_change($close, 1).over("symbol")
for w in [5, 10, 20] {
    export ma_{w} = rolling_mean($close, w).over("symbol")
    export std_{w} = rolling_std($close, w).over("symbol")
    export z_{w} = rolling_zscore($close, w).over("symbol")
}
export ema_12 = ewm_mean($close, span=12).over("symbol")
export ema_26 = ewm_mean($close, span=26).over("symbol")
export macd = ema_12 - ema_26
export cs_rank_ret = rank(ret1).over("timestamp")
export cs_mean_macd = mean(macd).over("timestamp")
""",
    },
    {
        "name": "rolling_ols_rsrs",
        "kind": "panel",
        "entities": 64,
        "ticks": 128,
        "script": """
schema {
    timestamp: Int64
    symbol: String
    high: Float64
    low: Float64
}
key entity = "symbol"
key time = "timestamp"

let beta = rolling_beta($high, $low, 18).over("symbol")
let r2 = rolling_rsquare_xy($high, $low, 18).over("symbol")
let std_beta = rolling_zscore(beta, 60).over("symbol")

export rsrs_beta = beta
export rsrs_r2 = r2
export rsrs_std = std_beta
export rsrs_mod = std_beta * r2
export rsrs_right_skew = std_beta * r2 * beta
""",
    },
    {
        "name": "option_bsm_5g",
        "kind": "option",
        "entities": 64,
        "ticks": 32,
        "script": """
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
export vega  = opt_vega($is_call, $spot, $strike, $tau, $rate, $div_yield, $vol, model="bsm")
export theta = opt_theta($is_call, $spot, $strike, $tau, $rate, $div_yield, $vol, model="bsm")
export rho   = opt_rho($is_call, $spot, $strike, $tau, $rate, $div_yield, $vol, model="bsm")
""",
    },
    {
        "name": "lob_hft",
        "kind": "lob",
        "entities": 64,
        "ticks": 128,
        "script": """
schema {
    symbol: String
    timestamp: Int64
    bid_px1: Float64
    bid_sz1: Float64
    bid_px2: Float64
    bid_sz2: Float64
    bid_px3: Float64
    bid_sz3: Float64
    ask_px1: Float64
    ask_sz1: Float64
    ask_px2: Float64
    ask_sz2: Float64
    ask_px3: Float64
    ask_sz3: Float64
    trade_px: Float64
    trade_vol: Float64
}
key entity = "symbol"
key time = "timestamp"

let mid   = 0.5 * ($bid_px1 + $ask_px1)
let sprd  = $ask_px1 - $bid_px1
let l1_sz = $bid_sz1 + $ask_sz1 + 1e-12
let b_dep = $bid_sz1 + $bid_sz2 + $bid_sz3
let a_dep = $ask_sz1 + $ask_sz2 + $ask_sz3
let l3_sz = b_dep + a_dep + 1e-12
let mp    = $bid_px1 + sprd * ($bid_sz1 / l1_sz)
let o1    = ($bid_sz1 - $ask_sz1) / l1_sz
let o3    = (b_dep - a_dep) / l3_sz

export mid_price      = mid
export spread_bps     = 10000.0 * sprd / (mid + 1e-12)
export micro_price    = mp
export micro_edge_bps = 10000.0 * (mp - mid) / (mid + 1e-12)
export obi_l1         = o1
export obi_l3         = o3
export depth_ratio_l3 = b_dep / (a_dep + 1e-12)
export book_slope_bid = ($bid_sz3 - $bid_sz1) / (($bid_px1 - $bid_px3) + 1e-12)
export book_slope_ask = ($ask_sz3 - $ask_sz1) / (($ask_px3 - $ask_px1) + 1e-12)

let pb1 = lag($bid_px1, 1).over("symbol")
let sb1 = lag($bid_sz1, 1).over("symbol")
let pa1 = lag($ask_px1, 1).over("symbol")
let sa1 = lag($ask_sz1, 1).over("symbol")
let eb1 = if($bid_px1 > pb1, $bid_sz1, if($bid_px1 == pb1, $bid_sz1 - sb1, -sb1))
let ea1 = if($ask_px1 < pa1, $ask_sz1, if($ask_px1 == pa1, $ask_sz1 - sa1, -sa1))
let ofi1 = eb1 - ea1

let pb2 = lag($bid_px2, 1).over("symbol")
let sb2 = lag($bid_sz2, 1).over("symbol")
let pa2 = lag($ask_px2, 1).over("symbol")
let sa2 = lag($ask_sz2, 1).over("symbol")
let eb2 = if($bid_px2 > pb2, $bid_sz2, if($bid_px2 == pb2, $bid_sz2 - sb2, -sb2))
let ea2 = if($ask_px2 < pa2, $ask_sz2, if($ask_px2 == pa2, $ask_sz2 - sa2, -sa2))
let ofi2 = eb2 - ea2

let pb3 = lag($bid_px3, 1).over("symbol")
let sb3 = lag($bid_sz3, 1).over("symbol")
let pa3 = lag($ask_px3, 1).over("symbol")
let sa3 = lag($ask_sz3, 1).over("symbol")
let eb3 = if($bid_px3 > pb3, $bid_sz3, if($bid_px3 == pb3, $bid_sz3 - sb3, -sb3))
let ea3 = if($ask_px3 < pa3, $ask_sz3, if($ask_px3 == pa3, $ask_sz3 - sa3, -sa3))
let ofi3 = eb3 - ea3

let mlofi = 0.5 * ofi1 + 0.3 * ofi2 + 0.2 * ofi3
let ofi_z = rolling_zscore(mlofi, 20).over("symbol")

export ofi_l1         = ofi1
export ofi_l2         = ofi2
export ofi_l3         = ofi3
export mlofi_weighted = mlofi
export ofi_sum_20     = rolling_sum(mlofi, 20).over("symbol")
export ofi_zscore_20  = ofi_z

let d_trade    = delta($trade_px, 1).over("symbol")
let d_mid      = delta(mid, 1).over("symbol")
let mid_ret    = log_return(mid, 1).over("symbol")
let sigma_ewm  = ewm_std(d_trade, span=20).over("symbol")
let z_bvc      = d_trade / (sigma_ewm * 1.4142135623730951 + 1e-12)
let buy_prob   = 0.5 * (1.0 + erf(z_bvc))
let buy_vol    = $trade_vol * buy_prob
let sell_vol   = $trade_vol * (1.0 - buy_prob)
let signed_vol = buy_vol - sell_vol
let vpin       = rolling_sum(abs(buy_vol - sell_vol), 20).over("symbol") / (rolling_sum($trade_vol, 20).over("symbol") + 1e-12)
let roll_cov   = rolling_cov(d_mid, lag(d_mid, 1).over("symbol"), 20).over("symbol")
let rvol       = rolling_std(mid_ret, 20).over("symbol")

export bvc_buy_prob    = buy_prob
export vpin_20         = vpin
export kyle_lambda_20  = rolling_beta(d_mid, signed_vol, 20).over("symbol")
export roll_spread_20  = 2.0 * sqrt(greater(0.0, -roll_cov))
export realized_vol_20 = rvol

let alpha_sig = 0.5 * o1 + 0.3 * o3 + 0.2 * clip(fill_null(ofi_z, 0.0), -3.0, 3.0) / 3.0
let res_px    = mid + 0.5 * sprd * alpha_sig

export alpha_forecast    = alpha_sig
export reservation_price = res_px
export quote_skew_bps    = 10000.0 * (res_px - mid) / (mid + 1e-12)
export toxicity_rank     = rank(vpin).over("timestamp")
""",
    },
    {
        "name": "mixed_dtypes",
        "kind": "mixed",
        "entities": 64,
        "ticks": 128,
        "script": """
schema {
    timestamp: Int64
    symbol: String
    sector: String
    qty: Int64
    active: Bool
    close: Float64
}
key entity = "symbol"
key time = "timestamp"

let notional = $close * $qty
let ma10 = rolling_mean(notional, 10, min_samples=1).over("symbol")
let sec_mean = mean(notional).over(["timestamp", "sector"])
export gated_notional = if($active and ($close > 0.0), notional - ma10, 0.0)
export sector_rel = notional - sec_mean
export sector_rank = rank(notional).over(["timestamp", "sector"])
""",
    },
]


class _Lcg:
    """Unsigned 32-bit LCG identical in Python and JavaScript."""

    __slots__ = ("_state",)

    def __init__(self, seed: int) -> None:
        self._state = seed & 0xFFFFFFFF

    def next_f64(self) -> float:
        self._state = (self._state * 1664525 + 1013904223) & 0xFFFFFFFF
        return self._state / 4294967296.0


def _build_panel_data(entities: int, ticks: int) -> tuple[pa.Schema, pa.Table, list[pa.Table], list[list[pa.Table]]]:
    schema = pa.schema(
        [
            pa.field("timestamp", pa.int64()),
            pa.field("symbol", pa.string()),
            pa.field("close", pa.float64()),
            pa.field("high", pa.float64()),
            pa.field("low", pa.float64()),
        ]
    )
    rng = _Lcg(20261219)
    symbols = [f"E{i:03d}" for i in range(entities)]
    prices = [100.0 + i * 0.5 for i in range(entities)]

    all_ts: list[int] = []
    all_sym: list[str] = []
    all_close: list[float] = []
    all_high: list[float] = []
    all_low: list[float] = []
    tick_tables: list[pa.Table] = []
    live_rows: list[list[pa.Table]] = []

    for t in range(1, ticks + 1):
        t_ts: list[int] = []
        t_sym: list[str] = []
        t_close: list[float] = []
        t_high: list[float] = []
        t_low: list[float] = []
        t_rows: list[pa.Table] = []
        for i in range(entities):
            step_pct = (rng.next_f64() - 0.5) * 0.04
            prices[i] = max(1.0, prices[i] * (1.0 + step_pct))
            spread = 0.005 + rng.next_f64() * 0.02
            c = prices[i]
            h = c * (1.0 + spread)
            lo = c * (1.0 - spread)
            sym = symbols[i]
            t_ts.append(t)
            t_sym.append(sym)
            t_close.append(c)
            t_high.append(h)
            t_low.append(lo)
            t_rows.append(
                pa.table(
                    {"timestamp": [t], "symbol": [sym], "close": [c], "high": [h], "low": [lo]},
                    schema=schema,
                )
            )
        all_ts.extend(t_ts)
        all_sym.extend(t_sym)
        all_close.extend(t_close)
        all_high.extend(t_high)
        all_low.extend(t_low)
        tick_tables.append(
            pa.table(
                {"timestamp": t_ts, "symbol": t_sym, "close": t_close, "high": t_high, "low": t_low},
                schema=schema,
            )
        )
        live_rows.append(t_rows)

    full_table = pa.table(
        {"timestamp": all_ts, "symbol": all_sym, "close": all_close, "high": all_high, "low": all_low},
        schema=schema,
    )
    return schema, full_table, tick_tables, live_rows


def _build_option_data(entities: int, ticks: int) -> tuple[pa.Schema, pa.Table, list[pa.Table], list[list[pa.Table]]]:
    schema = pa.schema(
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
    rng = _Lcg(20261220)
    symbols = [f"OPT{i:03d}" for i in range(entities)]
    all_cols: dict[str, list[Any]] = {f.name: [] for f in schema}
    tick_tables: list[pa.Table] = []
    live_rows: list[list[pa.Table]] = []

    for t in range(1, ticks + 1):
        t_cols: dict[str, list[Any]] = {f.name: [] for f in schema}
        t_rows: list[pa.Table] = []
        for i in range(entities):
            spot = 80.0 + rng.next_f64() * 40.0
            strike = 85.0 + (i % 7) * 5.0
            tau = 0.05 + rng.next_f64() * 1.5
            rate = 0.01 + rng.next_f64() * 0.05
            div_y = rng.next_f64() * 0.02
            vol = 0.10 + rng.next_f64() * 0.50
            is_call = (i % 2) == 0
            row_vals = {
                "timestamp": [t],
                "symbol": [symbols[i]],
                "spot": [spot],
                "strike": [strike],
                "tau": [tau],
                "rate": [rate],
                "div_yield": [div_y],
                "vol": [vol],
                "is_call": [is_call],
            }
            for k, v in row_vals.items():
                t_cols[k].append(v[0])
                all_cols[k].append(v[0])
            t_rows.append(pa.table(row_vals, schema=schema))
        tick_tables.append(pa.table(t_cols, schema=schema))
        live_rows.append(t_rows)

    full_table = pa.table(all_cols, schema=schema)
    return schema, full_table, tick_tables, live_rows


def _hash_rows(rows: list[dict[str, Any]], dump_path: Path | None = None) -> str:
    """Canonical IEEE-754 SHA-256 digest over native row dicts matching _hash_tables byte-for-byte."""
    h = hashlib.sha256()
    raw = bytearray() if dump_path is not None else None
    if not rows:
        if dump_path is not None:
            dump_path.write_bytes(b"")
        return h.hexdigest()
    col_names = list(rows[0].keys())
    header = (",".join(col_names) + "\n").encode("utf-8")
    h.update(header)
    for name in col_names:
        for row in rows:
            val = row[name]
            if val is None:
                h.update(b"\x00")
                if raw is not None:
                    raw.append(0)
            else:
                f = float(val)
                chunk = QNAN_LE if math.isnan(f) else struct.pack("<d", f)
                h.update(b"\x01")
                h.update(chunk)
                if raw is not None:
                    raw.append(1)
                    raw.extend(chunk)
    if dump_path is not None and raw is not None:
        dump_path.write_bytes(bytes(raw))
    return h.hexdigest()


def _hash_tables(tables: list[pa.Table], dump_path: Path | None = None) -> str:
    """Canonical IEEE-754 SHA-256 digest matching bench.mjs byte-for-byte."""
    h = hashlib.sha256()
    raw = bytearray() if dump_path is not None else None
    if not tables:
        if dump_path is not None:
            dump_path.write_bytes(b"")
        return h.hexdigest()
    col_names = tables[0].schema.names
    header = (",".join(col_names) + "\n").encode("utf-8")
    h.update(header)
    for name in col_names:
        for tbl in tables:
            for val in tbl[name].to_pylist():
                if val is None:
                    h.update(b"\x00")
                    if raw is not None:
                        raw.append(0)
                else:
                    f = float(val)
                    chunk = QNAN_LE if math.isnan(f) else struct.pack("<d", f)
                    h.update(b"\x01")
                    h.update(chunk)
                    if raw is not None:
                        raw.append(1)
                        raw.extend(chunk)
    if dump_path is not None and raw is not None:
        dump_path.write_bytes(bytes(raw))
    return h.hexdigest()


def _build_lob_data(entities: int, ticks: int) -> tuple[pa.Schema, pa.Table, list[pa.Table], list[list[pa.Table]]]:
    schema = pa.schema(
        [
            pa.field("timestamp", pa.int64()),
            pa.field("symbol", pa.string()),
            pa.field("bid_px1", pa.float64()),
            pa.field("bid_sz1", pa.float64()),
            pa.field("bid_px2", pa.float64()),
            pa.field("bid_sz2", pa.float64()),
            pa.field("bid_px3", pa.float64()),
            pa.field("bid_sz3", pa.float64()),
            pa.field("ask_px1", pa.float64()),
            pa.field("ask_sz1", pa.float64()),
            pa.field("ask_px2", pa.float64()),
            pa.field("ask_sz2", pa.float64()),
            pa.field("ask_px3", pa.float64()),
            pa.field("ask_sz3", pa.float64()),
            pa.field("trade_px", pa.float64()),
            pa.field("trade_vol", pa.float64()),
        ]
    )
    rng = _Lcg(20261221)
    symbols = [f"LOB{i:03d}" for i in range(entities)]
    mids = [100.0 + i * 0.25 for i in range(entities)]
    all_cols: dict[str, list[Any]] = {f.name: [] for f in schema}
    tick_tables: list[pa.Table] = []
    live_rows: list[list[pa.Table]] = []

    for t in range(1, ticks + 1):
        t_cols: dict[str, list[Any]] = {f.name: [] for f in schema}
        t_rows: list[pa.Table] = []
        for i in range(entities):
            mids[i] = max(1.0, mids[i] * (1.0 + (rng.next_f64() - 0.5) * 0.004))
            m = mids[i]
            half_sprd = 0.01 + rng.next_f64() * 0.03
            bp1 = m - half_sprd
            ap1 = m + half_sprd
            row_vals = {
                "timestamp": [t],
                "symbol": [symbols[i]],
                "bid_px1": [bp1],
                "bid_sz1": [10.0 + rng.next_f64() * 90.0],
                "bid_px2": [bp1 - 0.02],
                "bid_sz2": [20.0 + rng.next_f64() * 120.0],
                "bid_px3": [bp1 - 0.05],
                "bid_sz3": [30.0 + rng.next_f64() * 150.0],
                "ask_px1": [ap1],
                "ask_sz1": [10.0 + rng.next_f64() * 90.0],
                "ask_px2": [ap1 + 0.02],
                "ask_sz2": [20.0 + rng.next_f64() * 120.0],
                "ask_px3": [ap1 + 0.05],
                "ask_sz3": [30.0 + rng.next_f64() * 150.0],
                "trade_px": [m + (rng.next_f64() - 0.5) * 2.0 * half_sprd],
                "trade_vol": [1.0 + rng.next_f64() * 50.0],
            }
            for k, v in row_vals.items():
                t_cols[k].append(v[0])
                all_cols[k].append(v[0])
            t_rows.append(pa.table(row_vals, schema=schema))
        tick_tables.append(pa.table(t_cols, schema=schema))
        live_rows.append(t_rows)

    return schema, pa.table(all_cols, schema=schema), tick_tables, live_rows


def _build_mixed_data(
    entities: int, ticks: int
) -> tuple[pa.Schema, pa.Table, list[pa.Table], list[list[pa.Table]]]:
    schema = pa.schema(
        [
            pa.field("timestamp", pa.int64()),
            pa.field("symbol", pa.string()),
            pa.field("sector", pa.string()),
            pa.field("qty", pa.int64()),
            pa.field("active", pa.bool_()),
            pa.field("close", pa.float64()),
        ]
    )
    rng = _Lcg(20261222)
    symbols = [f"MIX{i:03d}" for i in range(entities)]
    sectors = [f"SEC{i % 4}" for i in range(entities)]
    prices = [50.0 + i * 0.75 for i in range(entities)]
    all_cols: dict[str, list[Any]] = {f.name: [] for f in schema}
    tick_tables: list[pa.Table] = []
    live_rows: list[list[pa.Table]] = []

    for t in range(1, ticks + 1):
        t_cols: dict[str, list[Any]] = {f.name: [] for f in schema}
        t_rows: list[pa.Table] = []
        for i in range(entities):
            prices[i] = max(1.0, prices[i] * (1.0 + (rng.next_f64() - 0.5) * 0.03))
            qty = 10 + int(rng.next_f64() * 500.0)
            active = ((i + t) % 5) != 0
            row_vals = {
                "timestamp": [t],
                "symbol": [symbols[i]],
                "sector": [sectors[i]],
                "qty": [qty],
                "active": [active],
                "close": [prices[i]],
            }
            for k, v in row_vals.items():
                t_cols[k].append(v[0])
                all_cols[k].append(v[0])
            t_rows.append(pa.table(row_vals, schema=schema))
        tick_tables.append(pa.table(t_cols, schema=schema))
        live_rows.append(t_rows)

    return schema, pa.table(all_cols, schema=schema), tick_tables, live_rows


def _table_to_row_dict(row_tbl: pa.Table) -> dict[str, Any]:
    return {name: row_tbl.column(name)[0].as_py() for name in row_tbl.column_names}


def _percentile(samples: list[float], q: float) -> float:
    if not samples:
        return 0.0
    s = sorted(samples)
    idx = min(max(math.ceil(len(s) * q) - 1, 0), len(s) - 1)
    return s[idx]


def _bench_workload(w: dict[str, Any], runs: int, dump_dir: Path | None) -> list[dict[str, Any]]:
    entities = w["entities"]
    ticks = w["ticks"]
    rows = entities * ticks
    if w["kind"] == "panel":
        _schema, full_table, tick_tables, live_rows = _build_panel_data(entities, ticks)
    elif w["kind"] == "lob":
        _schema, full_table, tick_tables, live_rows = _build_lob_data(entities, ticks)
    elif w["kind"] == "mixed":
        _schema, full_table, tick_tables, live_rows = _build_mixed_data(entities, ticks)
    else:
        _schema, full_table, tick_tables, live_rows = _build_option_data(entities, ticks)

    plan = rs.compile(w["script"])
    out_col_names = plan.output_schema.names
    outputs = len(out_col_names) - 2  # exclude entity_col & time_col
    results: list[dict[str, Any]] = []

    def dump_file(mode: str) -> Path | None:
        return (dump_dir / f"{w['name']}_{mode}.bin") if dump_dir is not None else None

    # 1. BatchEngine.eval (Python native only)
    batch_eng = rs.BatchEngine.build(plan)
    batch_out = batch_eng.eval(full_table)  # warmup
    batch_times: list[float] = []
    for _ in range(runs):
        t0 = time.perf_counter()
        batch_out = batch_eng.eval(full_table)
        batch_times.append((time.perf_counter() - t0) * 1000.0)
    b_med = statistics.median(batch_times)
    results.append(
        {
            "workload": w["name"],
            "mode": "batch_eval",
            "entities": entities,
            "ticks": ticks,
            "rows": rows,
            "outputs": outputs,
            "median_ms": round(b_med, 3),
            "rows_per_sec": round(rows / (b_med / 1000.0)),
            "us_per_op": round((b_med * 1000.0) / ticks, 2),
            "sha256": _hash_tables([batch_out], dump_file("batch_eval")),
        }
    )

    # 2. StreamEngine.step (tick-by-tick; build excluded from timing to match LiveEngine)
    commit_ticks = min(32, max(1, ticks // 2))
    stream_outs = [rs.StreamEngine.build(plan).step(t) for t in tick_tables[:1]]
    warm_s = rs.StreamEngine.build(plan)
    stream_outs = [warm_s.step(t) for t in tick_tables]
    stream_times: list[float] = []
    for _ in range(runs):
        eng = rs.StreamEngine.build(plan)
        t0 = time.perf_counter()
        stream_outs = [eng.step(t) for t in tick_tables]
        stream_times.append((time.perf_counter() - t0) * 1000.0)
    s_med = statistics.median(stream_times)
    results.append(
        {
            "workload": w["name"],
            "mode": "stream_step",
            "entities": entities,
            "ticks": ticks,
            "rows": rows,
            "outputs": outputs,
            "median_ms": round(s_med, 3),
            "rows_per_sec": round(rows / (s_med / 1000.0)),
            "us_per_op": round((s_med * 1000.0) / ticks, 2),
            "sha256": _hash_tables(stream_outs, dump_file("stream_step")),
            "tail_sha256": _hash_tables(stream_outs[-commit_ticks:], None),
        }
    )

    # 3. LiveEngine.put (pre-built 1-row Arrow Table after full warmup)
    warmup_table = pa.concat_tables(tick_tables[:-1])
    final_rows = live_rows[-1]
    final_dicts = [_table_to_row_dict(r) for r in final_rows]

    warm_l = rs.LiveEngine.build(plan)
    warm_l.step(warmup_table)
    put_outs = [warm_l.put(r) for r in final_rows]

    put_times: list[float] = []
    for _ in range(runs):
        eng = rs.LiveEngine.build(plan)
        eng.step(warmup_table)
        t0 = time.perf_counter()
        put_outs = [eng.put(r) for r in final_rows]
        put_times.append((time.perf_counter() - t0) * 1000.0)
    p_med = statistics.median(put_times)

    # Aggregate per-call latencies across `runs` (>= 192 samples)
    put_call_us: list[float] = []
    for _ in range(runs):
        lat_eng = rs.LiveEngine.build(plan)
        lat_eng.step(warmup_table)
        for r in final_rows:
            t_c = time.perf_counter()
            lat_eng.put(r)
            put_call_us.append((time.perf_counter() - t_c) * 1_000_000.0)
    results.append(
        {
            "workload": w["name"],
            "mode": "live_put",
            "entities": entities,
            "ticks": 1,
            "rows": entities,
            "outputs": outputs,
            "median_ms": round(p_med, 3),
            "rows_per_sec": round(entities / (p_med / 1000.0)),
            "us_per_op": round((p_med * 1000.0) / entities, 2),
            "p50_us": round(_percentile(put_call_us, 0.50), 1),
            "p99_us": round(_percentile(put_call_us, 0.99), 1),
            "sha256": _hash_rows(put_outs, dump_file("live_put")),
        }
    )

    # 3b. LiveEngine.put_obj (Python dict input -> compact binary row wire -> native dict output)
    warm_lo = rs.LiveEngine.build(plan)
    warm_lo.step(warmup_table)
    put_obj_outs = [warm_lo.put(d) for d in final_dicts]

    put_obj_times: list[float] = []
    for _ in range(runs):
        eng = rs.LiveEngine.build(plan)
        eng.step(warmup_table)
        t0 = time.perf_counter()
        put_obj_outs = [eng.put(d) for d in final_dicts]
        put_obj_times.append((time.perf_counter() - t0) * 1000.0)
    po_med = statistics.median(put_obj_times)
    put_obj_call_us: list[float] = []
    for _ in range(runs):
        lat_eng = rs.LiveEngine.build(plan)
        lat_eng.step(warmup_table)
        for d in final_dicts:
            t_c = time.perf_counter()
            lat_eng.put(d)
            put_obj_call_us.append((time.perf_counter() - t_c) * 1_000_000.0)
    results.append(
        {
            "workload": w["name"],
            "mode": "live_put_obj",
            "entities": entities,
            "ticks": 1,
            "rows": entities,
            "outputs": outputs,
            "median_ms": round(po_med, 3),
            "rows_per_sec": round(entities / (po_med / 1000.0)),
            "us_per_op": round((po_med * 1000.0) / entities, 2),
            "p50_us": round(_percentile(put_obj_call_us, 0.50), 1),
            "p99_us": round(_percentile(put_obj_call_us, 0.99), 1),
            "sha256": _hash_rows(put_obj_outs, dump_file("live_put_obj")),
        }
    )

    # 4. LiveEngine cycle (N puts + commit) and isolated commit_only latency
    prefix_tables = tick_tables[:-commit_ticks]
    suffix_rows = live_rows[-commit_ticks:]
    prefix_table = pa.concat_tables(prefix_tables) if prefix_tables else None

    warm_c = rs.LiveEngine.build(plan)
    if prefix_table is not None:
        warm_c.step(prefix_table)
    commit_outs = []
    for t_rows in suffix_rows:
        for r in t_rows:
            warm_c.put(r)
        commit_outs.append(warm_c.commit())

    cycle_times: list[float] = []
    for _ in range(runs):
        eng = rs.LiveEngine.build(plan)
        if prefix_table is not None:
            eng.step(prefix_table)
        t0 = time.perf_counter()
        commit_outs = []
        for t_rows in suffix_rows:
            for r in t_rows:
                eng.put(r)
            commit_outs.append(eng.commit())
        cycle_times.append((time.perf_counter() - t0) * 1000.0)
    c_med = statistics.median(cycle_times)
    c_rows = entities * commit_ticks
    cycle_sha = _hash_tables(commit_outs, dump_file("live_cycle"))
    results.append(
        {
            "workload": w["name"],
            "mode": "live_cycle",
            "entities": entities,
            "ticks": commit_ticks,
            "rows": c_rows,
            "outputs": outputs,
            "median_ms": round(c_med, 3),
            "rows_per_sec": round(c_rows / (c_med / 1000.0)),
            "us_per_op": round((c_med * 1000.0) / commit_ticks, 2),
            "sha256": cycle_sha,
        }
    )

    # Isolated commit() latency aggregated across `runs` x `commit_ticks`
    commit_call_us: list[float] = []
    commit_only_totals_ms: list[float] = []
    for _ in range(runs):
        clat_eng = rs.LiveEngine.build(plan)
        if prefix_table is not None:
            clat_eng.step(prefix_table)
        run_commit_us = 0.0
        for t_rows in suffix_rows:
            for r in t_rows:
                clat_eng.put(r)
            t_c = time.perf_counter()
            clat_eng.commit()
            dt_us = (time.perf_counter() - t_c) * 1_000_000.0
            commit_call_us.append(dt_us)
            run_commit_us += dt_us
        commit_only_totals_ms.append(run_commit_us / 1000.0)
    co_med = statistics.median(commit_only_totals_ms)
    results.append(
        {
            "workload": w["name"],
            "mode": "commit_only",
            "entities": entities,
            "ticks": commit_ticks,
            "rows": c_rows,
            "outputs": outputs,
            "median_ms": round(co_med, 3),
            "rows_per_sec": round(c_rows / (co_med / 1000.0)),
            "us_per_op": round((co_med * 1000.0) / commit_ticks, 2),
            "p50_us": round(_percentile(commit_call_us, 0.50), 1),
            "p99_us": round(_percentile(commit_call_us, 0.99), 1),
            "sha256": cycle_sha,
        }
    )

    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="RingState Python self-contained benchmark")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON output")
    parser.add_argument("--runs", type=int, default=3, help="Number of timed runs per benchmark")
    parser.add_argument("--dump-dir", type=Path, default=None, help="Optional dir to dump raw outputs")
    args = parser.parse_args()
    if args.runs <= 0:
        parser.error("--runs must be a positive integer")

    if args.dump_dir is not None:
        args.dump_dir.mkdir(parents=True, exist_ok=True)

    all_results: list[dict[str, Any]] = []
    for w in WORKLOADS:
        all_results.extend(_bench_workload(w, args.runs, args.dump_dir))

    payload = {
        "runtime": f"python {platform.python_version()}",
        "platform": f"{platform.system()} {platform.machine()}",
        "results": all_results,
    }

    if args.json:
        print(json.dumps(payload, indent=2))
        return

    print(f"RingState Python Benchmark ({payload['runtime']} / {payload['platform']})")
    print(f"{'Workload':20s} | {'Mode':12s} | {'Rows':>6s} | {'Median(ms)':>10s} | {'Rows/s':>12s} | {'us/op':>9s} | SHA256[:12]")
    print("-" * 98)
    for r in all_results:
        print(
            f"{r['workload']:20s} | {r['mode']:12s} | {r['rows']:6d} | "
            f"{r['median_ms']:10.3f} | {r['rows_per_sec']:12,d} | {r['us_per_op']:9.2f} | {r['sha256'][:12]}"
        )


if __name__ == "__main__":
    main()
