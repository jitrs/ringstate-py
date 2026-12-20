"""Internal frozen-schema single-row binary wire encoder for LiveEngine.put."""

from __future__ import annotations

import ctypes
import dataclasses
import datetime as _dt
import math
import struct
from collections.abc import Mapping
from typing import Any

import _ringstate_native as _ffi
import pyarrow as pa

_K = _ffi.RowFieldKind
# Exact IEEE-754 float64 midpoint above which round-to-nearest-even overflows float32 to ±inf.
_F32_OVERFLOW_MIDPOINT = float((1 << 128) - (1 << 103))
_U32_MAX = 0xFFFF_FFFF
_EPOCH_DATE = _dt.date(1970, 1, 1)
_EPOCH_DT_NAIVE = _dt.datetime(1970, 1, 1)
_EPOCH_DT_UTC = _dt.datetime(1970, 1, 1, tzinfo=_dt.UTC)
_MISSING = object()

_FMT: dict[int, str] = {
    _K.BOOL: "B",
    _K.INT8: "b",
    _K.INT16: "h",
    _K.INT32: "i",
    _K.INT64: "q",
    _K.U_INT8: "B",
    _K.U_INT16: "H",
    _K.U_INT32: "I",
    _K.U_INT64: "Q",
    _K.FLOAT32: "f",
    _K.FLOAT64: "d",
    _K.DATE: "i",
    _K.TIME: "q",
    _K.DATETIME_MS: "q",
    _K.DATETIME_US: "q",
    _K.DATETIME_NS: "q",
    _K.DURATION_MS: "q",
    _K.DURATION_US: "q",
    _K.DURATION_NS: "q",
    _K.STRING: "I",
    _K.CATEGORICAL: "I",
}

_INT_BOUNDS: dict[int, tuple[int, int]] = {
    _K.INT8: (-(1 << 7), (1 << 7) - 1),
    _K.INT16: (-(1 << 15), (1 << 15) - 1),
    _K.INT32: (-(1 << 31), (1 << 31) - 1),
    _K.INT64: (-(1 << 63), (1 << 63) - 1),
    _K.U_INT8: (0, (1 << 8) - 1),
    _K.U_INT16: (0, (1 << 16) - 1),
    _K.U_INT32: (0, (1 << 32) - 1),
    _K.U_INT64: (0, (1 << 64) - 1),
}

_KIND_NAMES: dict[int, str] = {
    _K.BOOL: "Bool",
    _K.INT8: "Int8",
    _K.INT16: "Int16",
    _K.INT32: "Int32",
    _K.INT64: "Int64",
    _K.U_INT8: "UInt8",
    _K.U_INT16: "UInt16",
    _K.U_INT32: "UInt32",
    _K.U_INT64: "UInt64",
    _K.FLOAT32: "Float32",
    _K.FLOAT64: "Float64",
    _K.DATE: "Date",
    _K.TIME: "Time",
    _K.DATETIME_MS: "Datetime(ms)",
    _K.DATETIME_US: "Datetime(us)",
    _K.DATETIME_NS: "Datetime(ns)",
    _K.DURATION_MS: "Duration(ms)",
    _K.DURATION_US: "Duration(us)",
    _K.DURATION_NS: "Duration(ns)",
    _K.STRING: "String",
    _K.CATEGORICAL: "Categorical",
}


def _ringstate_err(msg: str) -> _ffi.FfiErrorException:
    return _ffi.FfiErrorException(_ffi.FfiError(message=msg))


def _datetime_to_ticks(name: str, v: _dt.datetime, unit: str) -> int:
    if v.tzinfo is not None:
        is_utc = v.tzinfo is _dt.UTC or (
            v.utcoffset() == _dt.timedelta(0) and v.tzname() in ("UTC", "UTC+00:00")
        )
        if not is_utc:
            raise _ringstate_err(
                f"column '{name}' dtype mismatch: timezone-aware Datetime (tz={v.tzinfo!r}) is not supported"
            )
        delta = v - _EPOCH_DT_UTC
    else:
        delta = v - _EPOCH_DT_NAIVE
    total_us = (delta.days * 86_400 + delta.seconds) * 1_000_000 + delta.microseconds
    extra_ns = int(getattr(v, "nanosecond", 0))
    if unit == "ms":
        if total_us % 1000 != 0 or extra_ns != 0:
            raise _ringstate_err(
                f"column '{name}' dtype mismatch: Datetime(ms) cannot losslessly encode sub-millisecond value {v!r}"
            )
        return total_us // 1000
    if unit == "us":
        if extra_ns != 0:
            raise _ringstate_err(
                f"column '{name}' dtype mismatch: Datetime(us) cannot losslessly encode sub-microsecond value {v!r}"
            )
        return total_us
    return total_us * 1000 + extra_ns


def _timedelta_to_ticks(name: str, v: _dt.timedelta, unit: str) -> int:
    total_us = (v.days * 86_400 + v.seconds) * 1_000_000 + v.microseconds
    extra_ns = int(getattr(v, "nanoseconds", 0))
    if unit == "ms":
        if total_us % 1000 != 0 or extra_ns != 0:
            raise _ringstate_err(
                f"column '{name}' dtype mismatch: Duration(ms) cannot losslessly encode sub-millisecond value {v!r}"
            )
        return total_us // 1000
    if unit == "us":
        if extra_ns != 0:
            raise _ringstate_err(
                f"column '{name}' dtype mismatch: Duration(us) cannot losslessly encode sub-microsecond value {v!r}"
            )
        return total_us
    return total_us * 1000 + extra_ns


def _arrow_type_to_kind(dtype: pa.DataType) -> int | None:
    if pa.types.is_boolean(dtype):
        return int(_K.BOOL)
    if pa.types.is_int8(dtype):
        return int(_K.INT8)
    if pa.types.is_int16(dtype):
        return int(_K.INT16)
    if pa.types.is_int32(dtype):
        return int(_K.INT32)
    if pa.types.is_int64(dtype):
        return int(_K.INT64)
    if pa.types.is_uint8(dtype):
        return int(_K.U_INT8)
    if pa.types.is_uint16(dtype):
        return int(_K.U_INT16)
    if pa.types.is_uint32(dtype):
        return int(_K.U_INT32)
    if pa.types.is_uint64(dtype):
        return int(_K.U_INT64)
    if pa.types.is_float32(dtype):
        return int(_K.FLOAT32)
    if pa.types.is_float64(dtype):
        return int(_K.FLOAT64)
    if pa.types.is_date32(dtype):
        return int(_K.DATE)
    if pa.types.is_time64(dtype) and dtype.unit == "ns":
        return int(_K.TIME)
    if pa.types.is_timestamp(dtype):
        if dtype.unit == "ms":
            return int(_K.DATETIME_MS)
        if dtype.unit == "us":
            return int(_K.DATETIME_US)
        if dtype.unit == "ns":
            return int(_K.DATETIME_NS)
    if pa.types.is_duration(dtype):
        if dtype.unit == "ms":
            return int(_K.DURATION_MS)
        if dtype.unit == "us":
            return int(_K.DURATION_US)
        if dtype.unit == "ns":
            return int(_K.DURATION_NS)
    if pa.types.is_string(dtype) or pa.types.is_large_string(dtype):
        return int(_K.STRING)
    if pa.types.is_dictionary(dtype):
        return int(_K.CATEGORICAL)
    return None


def validate_python_scalar_for_arrow(name: str, val: Any, dtype: pa.DataType) -> None:
    """Enforce tightened scalar validation on the Arrow IPC fallback path as well."""
    if val is None:
        return
    kind = _arrow_type_to_kind(dtype)
    if kind is not None:
        _coerce_scalar_for_kind(name, kind, val)


def _coerce_scalar_for_kind(name: str, kind: int, v: Any) -> tuple[Any, bytes | None]:
    """Validate and convert a non-None Python scalar to its wire slot value (+ optional UTF-8 bytes)."""
    if kind == _K.FLOAT64 or kind == _K.FLOAT32:
        t = type(v)
        if t is float:
            fv = v
        elif t is int or (isinstance(v, (int, float)) and not isinstance(v, bool)):
            try:
                fv = float(v)
            except OverflowError as exc:
                raise _ringstate_err(
                    f"column '{name}' dtype mismatch: integer overflows {_KIND_NAMES[kind]}"
                ) from exc
        else:
            raise _ringstate_err(
                f"column '{name}' dtype mismatch: expected {_KIND_NAMES[kind]}, got {t.__name__}"
            )
        if kind == _K.FLOAT32 and math.isfinite(fv) and abs(fv) >= _F32_OVERFLOW_MIDPOINT:
            fv = math.copysign(math.inf, fv)
        return fv, None

    if kind in _INT_BOUNDS:
        t = type(v)
        if t is int or (isinstance(v, int) and not isinstance(v, bool)):
            lo, hi = _INT_BOUNDS[kind]
            iv = int(v)
            if lo <= iv <= hi:
                return iv, None
            raise _ringstate_err(
                f"column '{name}' dtype mismatch: integer {iv} out of range for {_KIND_NAMES[kind]}"
            )
        raise _ringstate_err(
            f"column '{name}' dtype mismatch: expected {_KIND_NAMES[kind]}, got {t.__name__}"
        )

    if kind == _K.STRING or kind == _K.CATEGORICAL:
        t = type(v)
        if t is str or isinstance(v, str):
            try:
                b = v.encode("utf-8")
            except UnicodeEncodeError as exc:
                raise _ringstate_err(f"column '{name}': invalid UTF-8 string: {exc}") from exc
            if len(b) > _U32_MAX:
                raise _ringstate_err(f"column '{name}': string exceeds u32::MAX bytes")
            return len(b), b
        if isinstance(v, (bytes, bytearray)):
            try:
                raw = bytes(v)
                raw.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise _ringstate_err(f"column '{name}': invalid UTF-8 bytes: {exc}") from exc
            if len(raw) > _U32_MAX:
                raise _ringstate_err(f"column '{name}': string exceeds u32::MAX bytes")
            return len(raw), raw
        raise _ringstate_err(
            f"column '{name}' dtype mismatch: expected {_KIND_NAMES[kind]}, got {t.__name__}"
        )

    if kind == _K.BOOL:
        if isinstance(v, bool):
            return (1 if v else 0), None
        raise _ringstate_err(
            f"column '{name}' dtype mismatch: expected Bool, got {type(v).__name__}"
        )

    if kind == _K.DATE:
        if isinstance(v, _dt.date) and not isinstance(v, _dt.datetime):
            days = (v - _EPOCH_DATE).days
        elif isinstance(v, int) and not isinstance(v, bool):
            days = int(v)
        else:
            raise _ringstate_err(
                f"column '{name}' dtype mismatch: expected Date, got {type(v).__name__}"
            )
        if -(1 << 31) <= days <= (1 << 31) - 1:
            return days, None
        raise _ringstate_err(f"column '{name}' dtype mismatch: Date {days} overflows Int32")

    if kind == _K.TIME:
        if isinstance(v, _dt.time):
            if v.tzinfo is not None:
                raise _ringstate_err(
                    f"column '{name}' dtype mismatch: Time must be timezone-naive"
                )
            ns = ((v.hour * 3600 + v.minute * 60 + v.second) * 1_000_000 + v.microsecond) * 1_000
            return ns, None
        if isinstance(v, int) and not isinstance(v, bool):
            iv = int(v)
            if -(1 << 63) <= iv <= (1 << 63) - 1:
                return iv, None
            raise _ringstate_err(f"column '{name}' dtype mismatch: Time {iv} overflows Int64")
        raise _ringstate_err(
            f"column '{name}' dtype mismatch: expected Time, got {type(v).__name__}"
        )

    if kind in (_K.DATETIME_MS, _K.DATETIME_US, _K.DATETIME_NS):
        unit = "ms" if kind == _K.DATETIME_MS else ("us" if kind == _K.DATETIME_US else "ns")
        if isinstance(v, _dt.datetime):
            ticks = _datetime_to_ticks(name, v, unit)
        elif isinstance(v, int) and not isinstance(v, bool):
            ticks = int(v)
        else:
            raise _ringstate_err(
                f"column '{name}' dtype mismatch: expected {_KIND_NAMES[kind]}, got {type(v).__name__}"
            )
        if -(1 << 63) <= ticks <= (1 << 63) - 1:
            return ticks, None
        raise _ringstate_err(
            f"column '{name}' dtype mismatch: {_KIND_NAMES[kind]} {ticks} overflows Int64"
        )

    if kind in (_K.DURATION_MS, _K.DURATION_US, _K.DURATION_NS):
        unit = "ms" if kind == _K.DURATION_MS else ("us" if kind == _K.DURATION_US else "ns")
        if isinstance(v, _dt.timedelta):
            ticks = _timedelta_to_ticks(name, v, unit)
        elif isinstance(v, int) and not isinstance(v, bool):
            ticks = int(v)
        else:
            raise _ringstate_err(
                f"column '{name}' dtype mismatch: expected {_KIND_NAMES[kind]}, got {type(v).__name__}"
            )
        if -(1 << 63) <= ticks <= (1 << 63) - 1:
            return ticks, None
        raise _ringstate_err(
            f"column '{name}' dtype mismatch: {_KIND_NAMES[kind]} {ticks} overflows Int64"
        )

    raise _ringstate_err(f"unsupported wire field kind {kind}")


def _extract_row_mapping_fast(row: Any) -> Mapping[str, Any] | None:
    """Return a mapping view for supported row objects, or None to fall back to IPC."""
    if isinstance(row, Mapping):
        return row
    if isinstance(row, ctypes.Structure):
        return {spec[0]: getattr(row, spec[0]) for spec in row._fields_}
    model_dump = getattr(row, "model_dump", None)
    if callable(model_dump):
        dumped = model_dump()
        if isinstance(dumped, Mapping):
            return dumped
    if hasattr(row, "__fields__"):
        dict_fn = getattr(row, "dict", None)
        if callable(dict_fn):
            dumped = dict_fn()
            if isinstance(dumped, Mapping):
                return dumped
    if dataclasses.is_dataclass(row) and not isinstance(row, type):
        return {f.name: getattr(row, f.name) for f in dataclasses.fields(row)}
    if isinstance(row, tuple) and hasattr(row, "_asdict") and callable(row._asdict):
        return row._asdict()
    return None


class PyRowEncoder:
    """Precompiled frozen-schema binary row encoder for Python LiveEngine.put."""

    __slots__ = (
        "_fields",
        "_fixed_struct",
        "_layout_id_bytes",
        "_n_fields",
        "_val_bytes",
    )

    def __init__(self, layout: _ffi.RowLayout) -> None:
        self._layout_id_bytes: bytes = struct.pack("<I", layout.layout_id)
        self._fields: tuple[tuple[str, int], ...] = tuple(
            (f.name, int(f.kind)) for f in layout.input_fields
        )
        self._n_fields: int = len(self._fields)
        self._val_bytes: int = (self._n_fields + 7) // 8
        fmt = "<" + "".join(_FMT[kind] for _, kind in self._fields)
        self._fixed_struct: struct.Struct = struct.Struct(fmt)

    def try_encode_row(self, row: Any) -> bytes | None:
        """Encode a Python row object into the wire frame, or return None to fall back to IPC.

        1-row PyArrow Tables/RecordBatches stay on C++ Arrow IPC (~6 us) because per-column
        Python buffer extraction over 16+ columns is slower than a single C++ IPC stream write.
        """
        if isinstance(row, (pa.Table, pa.RecordBatch)):
            return None

        mapping = _extract_row_mapping_fast(row)
        if mapping is None:
            return None
        if not mapping:
            raise ValueError("Row object for LiveEngine.put cannot be empty")

        val_bytes = bytearray(self._val_bytes)
        slot_vals: list[Any] = [0] * self._n_fields
        var_parts: list[bytes] = []

        for i, (name, kind) in enumerate(self._fields):
            v = mapping.get(name, _MISSING)
            if v is _MISSING:
                raise _ringstate_err(f"missing required input column '{name}'")
            if v is None:
                continue
            # NumPy scalars / typed array elements carry .dtype; fall back to IPC for exact Rust dtype check.
            if hasattr(v, "dtype"):
                return None
            slot_val, utf8_bytes = _coerce_scalar_for_kind(name, kind, v)
            val_bytes[i >> 3] |= 1 << (i & 7)
            slot_vals[i] = slot_val
            if utf8_bytes is not None:
                var_parts.append(utf8_bytes)

        fixed_bytes = self._fixed_struct.pack(*slot_vals)
        if var_parts:
            return self._layout_id_bytes + bytes(val_bytes) + fixed_bytes + b"".join(var_parts)
        return self._layout_id_bytes + bytes(val_bytes) + fixed_bytes
