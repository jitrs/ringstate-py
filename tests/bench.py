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

let ret1 = PCT_CHANGE($close, 1).over("symbol")
ma_5 = MEAN($close, 5).over("symbol")
ma_20 = MEAN($close, 20).over("symbol")
mom_10 = MEAN(ret1, 10).over("symbol")
cs_rank = RANK(ma_5 / ma_20).over("timestamp")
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

let ret1 = PCT_CHANGE($close, 1).over("symbol")
for w in [5, 10, 20] {
    ma_{w} = MEAN($close, w).over("symbol")
    std_{w} = STD($close, w).over("symbol")
    z_{w} = ZSCORE($close, w).over("symbol")
}
ema_12 = EMA($close, 12).over("symbol")
ema_26 = EMA($close, 26).over("symbol")
macd = ema_12 - ema_26
cs_rank_ret = RANK(ret1).over("timestamp")
cs_mean_macd = MEAN(macd).over("timestamp")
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

let beta = BETA($high, $low, 18).over("symbol")
let r2 = RSQUARE_XY($high, $low, 18).over("symbol")
let std_beta = ZSCORE(beta, 60).over("symbol")

rsrs_beta = beta
rsrs_r2 = r2
rsrs_std = std_beta
rsrs_mod = std_beta * r2
rsrs_right_skew = std_beta * r2 * beta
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

price = OPT_PRICE($is_call, $spot, $strike, $tau, $rate, $div_yield, $vol, model="bsm")
delta = OPT_DELTA($is_call, $spot, $strike, $tau, $rate, $div_yield, $vol, model="bsm")
gamma = OPT_GAMMA($is_call, $spot, $strike, $tau, $rate, $div_yield, $vol, model="bsm")
vega  = OPT_VEGA($is_call, $spot, $strike, $tau, $rate, $div_yield, $vol, model="bsm")
theta = OPT_THETA($is_call, $spot, $strike, $tau, $rate, $div_yield, $vol, model="bsm")
rho   = OPT_RHO($is_call, $spot, $strike, $tau, $rate, $div_yield, $vol, model="bsm")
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


def _bench_workload(w: dict[str, Any], runs: int, dump_dir: Path | None) -> list[dict[str, Any]]:
    entities = w["entities"]
    ticks = w["ticks"]
    rows = entities * ticks
    if w["kind"] == "panel":
        _schema, full_table, tick_tables, live_rows = _build_panel_data(entities, ticks)
    else:
        _schema, full_table, tick_tables, live_rows = _build_option_data(entities, ticks)

    plan = rs.compile(w["script"])
    outputs = len(plan.output_schema.names) - 2  # exclude entity_col & time_col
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

    # 2. StreamEngine.step (tick-by-tick)
    def run_stream() -> list[pa.Table]:
        eng = rs.StreamEngine.build(plan)
        return [eng.step(t) for t in tick_tables]

    stream_outs = run_stream()  # warmup
    stream_times: list[float] = []
    for _ in range(runs):
        t0 = time.perf_counter()
        stream_outs = run_stream()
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
        }
    )

    # 3. LiveEngine.put (single-entity preview after warmup)
    # Warm up first (ticks - 1) ticks via step(), then measure single-entity put() on final tick
    warmup_table = pa.concat_tables(tick_tables[:-1])
    final_rows = live_rows[-1]

    def run_live_put() -> list[pa.Table]:
        eng = rs.LiveEngine.build(plan)
        eng.step(warmup_table)
        return [eng.put(r) for r in final_rows]

    put_outs = run_live_put()  # warmup
    put_times: list[float] = []
    for _ in range(runs):
        eng = rs.LiveEngine.build(plan)
        eng.step(warmup_table)
        t0 = time.perf_counter()
        put_outs = [eng.put(r) for r in final_rows]
        put_times.append((time.perf_counter() - t0) * 1000.0)
    p_med = statistics.median(put_times)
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
            "sha256": _hash_tables(put_outs, dump_file("live_put")),
        }
    )

    # 4. LiveEngine.commit (put all entities + commit across last 8 ticks after warmup)
    commit_ticks = min(8, ticks)
    prefix_tables = tick_tables[:-commit_ticks]
    suffix_rows = live_rows[-commit_ticks:]
    prefix_table = pa.concat_tables(prefix_tables) if prefix_tables else None

    def run_live_commit() -> list[pa.Table]:
        eng = rs.LiveEngine.build(plan)
        if prefix_table is not None:
            eng.step(prefix_table)
        outs: list[pa.Table] = []
        for t_rows in suffix_rows:
            for r in t_rows:
                eng.put(r)
            outs.append(eng.commit())
        return outs

    commit_outs = run_live_commit()  # warmup
    commit_times: list[float] = []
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
        commit_times.append((time.perf_counter() - t0) * 1000.0)
    c_med = statistics.median(commit_times)
    c_rows = entities * commit_ticks
    results.append(
        {
            "workload": w["name"],
            "mode": "live_commit",
            "entities": entities,
            "ticks": commit_ticks,
            "rows": c_rows,
            "outputs": outputs,
            "median_ms": round(c_med, 3),
            "rows_per_sec": round(c_rows / (c_med / 1000.0)),
            "us_per_op": round((c_med * 1000.0) / commit_ticks, 2),
            "sha256": _hash_tables(commit_outs, dump_file("live_commit")),
        }
    )

    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="RingState Python self-contained benchmark")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON output")
    parser.add_argument("--runs", type=int, default=3, help="Number of timed runs per benchmark")
    parser.add_argument("--dump-dir", type=Path, default=None, help="Optional dir to dump raw outputs")
    args = parser.parse_args()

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
