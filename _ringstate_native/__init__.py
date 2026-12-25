from __future__ import annotations


from dataclasses import dataclass
from dataclasses import field as _boltffi_field



from enum import IntEnum





import struct



import sys
from uuid import UUID as _UUID
from pathlib import Path

from . import _native


def _shared_library_filename() -> str:
    if sys.platform == "win32":
        return "ringstate_ffi.dll"
    if sys.platform == "darwin":
        return "libringstate_ffi.dylib"
    return "libringstate_ffi.so"


_native._initialize_loader(str(Path(__file__).resolve().with_name(_shared_library_filename())))



_BOLTFFI_STRUCT_I8 = struct.Struct("<b")
_BOLTFFI_STRUCT_U8 = struct.Struct("<B")
_BOLTFFI_STRUCT_I16 = struct.Struct("<h")
_BOLTFFI_STRUCT_U16 = struct.Struct("<H")
_BOLTFFI_STRUCT_I32 = struct.Struct("<i")
_BOLTFFI_STRUCT_U32 = struct.Struct("<I")
_BOLTFFI_STRUCT_I64 = struct.Struct("<q")
_BOLTFFI_STRUCT_U64 = struct.Struct("<Q")
_BOLTFFI_STRUCT_F32 = struct.Struct("<f")
_BOLTFFI_STRUCT_F64 = struct.Struct("<d")

_BOLTFFI_UNPACK_I8 = _BOLTFFI_STRUCT_I8.unpack_from
_BOLTFFI_UNPACK_I16 = _BOLTFFI_STRUCT_I16.unpack_from
_BOLTFFI_UNPACK_U16 = _BOLTFFI_STRUCT_U16.unpack_from
_BOLTFFI_UNPACK_I32 = _BOLTFFI_STRUCT_I32.unpack_from
_BOLTFFI_UNPACK_U32 = _BOLTFFI_STRUCT_U32.unpack_from
_BOLTFFI_UNPACK_I64 = _BOLTFFI_STRUCT_I64.unpack_from
_BOLTFFI_UNPACK_U64 = _BOLTFFI_STRUCT_U64.unpack_from
_BOLTFFI_UNPACK_F32 = _BOLTFFI_STRUCT_F32.unpack_from
_BOLTFFI_UNPACK_F64 = _BOLTFFI_STRUCT_F64.unpack_from


def _boltffi_u32(value: int) -> bytes:
    return _BOLTFFI_STRUCT_U32.pack(int(value))


def _boltffi_wire_bool(value: bool) -> bytes:
    return b"\x01" if value else b"\x00"


def _boltffi_wire_i8(value: int) -> bytes:
    return _BOLTFFI_STRUCT_I8.pack(int(value))


def _boltffi_wire_u8(value: int) -> bytes:
    return _BOLTFFI_STRUCT_U8.pack(int(value))


def _boltffi_wire_i16(value: int) -> bytes:
    return _BOLTFFI_STRUCT_I16.pack(int(value))


def _boltffi_wire_u16(value: int) -> bytes:
    return _BOLTFFI_STRUCT_U16.pack(int(value))


def _boltffi_wire_i32(value: int) -> bytes:
    return _BOLTFFI_STRUCT_I32.pack(int(value))


def _boltffi_wire_u32(value: int) -> bytes:
    return _BOLTFFI_STRUCT_U32.pack(int(value))


def _boltffi_wire_i64(value: int) -> bytes:
    return _BOLTFFI_STRUCT_I64.pack(int(value))


def _boltffi_wire_u64(value: int) -> bytes:
    return _BOLTFFI_STRUCT_U64.pack(int(value))


def _boltffi_wire_isize(value: int) -> bytes:
    return _BOLTFFI_STRUCT_I64.pack(int(value))


def _boltffi_wire_usize(value: int) -> bytes:
    return _BOLTFFI_STRUCT_U64.pack(int(value))


def _boltffi_wire_f32(value: float) -> bytes:
    return _BOLTFFI_STRUCT_F32.pack(float(value))


def _boltffi_wire_f64(value: float) -> bytes:
    return _BOLTFFI_STRUCT_F64.pack(float(value))


def _boltffi_wire_string(value: str) -> bytes:
    payload = value.encode("utf-8")
    return _boltffi_u32(len(payload)) + payload


def _boltffi_wire_bytes(value: bytes) -> bytes:
    payload = bytes(value)
    return _boltffi_u32(len(payload)) + payload


def _boltffi_split_duration(value: float) -> tuple[int, int]:
    total = float(value)
    if total < 0:
        raise ValueError("duration must be non-negative")
    seconds = int(total)
    nanos = round((total - seconds) * 1_000_000_000)
    if nanos == 1_000_000_000:
        return seconds + 1, 0
    return seconds, nanos


def _boltffi_split_system_time(value: float) -> tuple[int, int]:
    total = float(value)
    seconds = int(total // 1)
    nanos = round((total - seconds) * 1_000_000_000)
    if nanos == 1_000_000_000:
        return seconds + 1, 0
    return seconds, nanos


def _boltffi_wire_duration(value: float) -> bytes:
    seconds, nanos = _boltffi_split_duration(value)
    return seconds.to_bytes(8, "little", signed=False) + nanos.to_bytes(4, "little", signed=False)


def _boltffi_wire_system_time(value: float) -> bytes:
    seconds, nanos = _boltffi_split_system_time(value)
    return seconds.to_bytes(8, "little", signed=True) + nanos.to_bytes(4, "little", signed=False)


def _boltffi_wire_uuid(value: _UUID | str) -> bytes:
    raw = _UUID(str(value)).bytes
    high = int.from_bytes(raw[:8], "big")
    low = int.from_bytes(raw[8:], "big")
    return high.to_bytes(8, "little", signed=False) + low.to_bytes(8, "little", signed=False)


def _boltffi_wire_url(value: str) -> bytes:
    return _boltffi_wire_string(str(value))


def _boltffi_wire_optional(value, encode) -> bytes:
    if value is None:
        return b"\x00"
    return b"\x01" + encode(value)


def _boltffi_wire_result(value, encode_ok, encode_err) -> bytes:
    ok, payload = value
    if ok:
        return b"\x00" + encode_ok(payload)
    return b"\x01" + encode_err(payload)


def _boltffi_wire_sequence(value, count, encode) -> bytes:
    items = list(value)
    if len(items) != count:
        raise ValueError("invalid BoltFFI sequence count")
    return _boltffi_u32(count) + b"".join(encode(item) for item in items)


def _boltffi_wire_map(value, encode_key, encode_value) -> bytes:
    items = list(value.items())
    return _boltffi_u32(len(items)) + b"".join(
        encode_key(key) + encode_value(item) for key, item in items
    )


def _boltffi_enum_value(value, enum_type, enum_name: str) -> int:
    if not isinstance(value, enum_type):
        raise TypeError(f"expected {enum_name}")
    return int(value)


def _boltffi_error_exception(error):
    for error_type in type(error).__mro__:
        exception_type = globals().get(f"{error_type.__name__}Exception")
        if exception_type is not None:
            return exception_type(error)
    return RuntimeError(error)


def _boltffi_call(error_decoder, call):
    try:
        return call()
    except RuntimeError as error:
        if error.args and isinstance(error.args[0], bytes):
            raise _boltffi_error_exception(error_decoder(error.args[0])) from error
        raise


class _BoltFfiWireReader:
    __slots__ = ("_data", "_offset")

    def __init__(self, data: bytes) -> None:
        self._data = data
        self._offset = 0

    def finish(self) -> None:
        if self._offset != len(self._data):
            raise ValueError("trailing BoltFFI wire bytes")

    def read(self, count: int) -> bytes:
        offset = self._offset
        end = offset + count
        if end > len(self._data):
            raise ValueError("truncated BoltFFI wire bytes")
        self._offset = end
        return self._data[offset:end]

    def bool(self) -> bool:
        value = self.u8()
        if value > 1:
            raise ValueError("invalid BoltFFI bool")
        return value == 1

    def i8(self) -> int:
        offset = self._offset
        self._offset = offset + 1
        return _BOLTFFI_UNPACK_I8(self._data, offset)[0]

    def u8(self) -> int:
        offset = self._offset
        if offset >= len(self._data):
            raise ValueError("truncated BoltFFI wire bytes")
        self._offset = offset + 1
        return self._data[offset]

    def i16(self) -> int:
        offset = self._offset
        self._offset = offset + 2
        return _BOLTFFI_UNPACK_I16(self._data, offset)[0]

    def u16(self) -> int:
        offset = self._offset
        self._offset = offset + 2
        return _BOLTFFI_UNPACK_U16(self._data, offset)[0]

    def i32(self) -> int:
        offset = self._offset
        self._offset = offset + 4
        return _BOLTFFI_UNPACK_I32(self._data, offset)[0]

    def u32(self) -> int:
        offset = self._offset
        self._offset = offset + 4
        return _BOLTFFI_UNPACK_U32(self._data, offset)[0]

    def i64(self) -> int:
        offset = self._offset
        self._offset = offset + 8
        return _BOLTFFI_UNPACK_I64(self._data, offset)[0]

    def u64(self) -> int:
        offset = self._offset
        self._offset = offset + 8
        return _BOLTFFI_UNPACK_U64(self._data, offset)[0]

    def isize(self) -> int:
        return self.i64()

    def usize(self) -> int:
        return self.u64()

    def f32(self) -> float:
        offset = self._offset
        self._offset = offset + 4
        return _BOLTFFI_UNPACK_F32(self._data, offset)[0]

    def f64(self) -> float:
        offset = self._offset
        self._offset = offset + 8
        return _BOLTFFI_UNPACK_F64(self._data, offset)[0]

    def string(self) -> str:
        count = self.u32()
        offset = self._offset
        end = offset + count
        if end > len(self._data):
            raise ValueError("truncated BoltFFI wire bytes")
        self._offset = end
        return str(memoryview(self._data)[offset:end], "utf-8")

    def bytes(self) -> bytes:
        return self.read(self.u32())

    def fixed(self, layout) -> tuple:
        offset = self._offset
        self._offset = offset + layout.size
        return layout.unpack_from(self._data, offset)

    def fixed_sequence(self, layout, factory) -> list:
        count = self.u32()
        offset = self._offset
        end = offset + count * layout.size
        if end > len(self._data):
            raise ValueError("truncated BoltFFI wire bytes")
        self._offset = end
        window = memoryview(self._data)[offset:end]
        return [factory(*values) for values in layout.iter_unpack(window)]

    def enum_sequence(self, layout, enum_type) -> list:
        count = self.u32()
        offset = self._offset
        end = offset + count * layout.size
        if end > len(self._data):
            raise ValueError("truncated BoltFFI wire bytes")
        self._offset = end
        window = memoryview(self._data)[offset:end]
        members = enum_type._value2member_map_
        try:
            return [members[value] for (value,) in layout.iter_unpack(window)]
        except KeyError as error:
            raise ValueError(f"invalid {enum_type.__name__} value") from error

    def duration(self) -> float:
        return self.u64() + self.u32() / 1_000_000_000

    def system_time(self) -> float:
        return self.i64() + self.u32() / 1_000_000_000

    def uuid(self) -> _UUID:
        high = self.u64().to_bytes(8, "big", signed=False)
        low = self.u64().to_bytes(8, "big", signed=False)
        return _UUID(bytes=high + low)

    def url(self) -> str:
        return self.string()

    def optional(self, decode):
        tag = self.u8()
        if tag == 0:
            return None
        if tag == 1:
            return decode()
        raise ValueError("invalid BoltFFI option tag")

    def result(self, decode_ok, decode_err):
        tag = self.u8()
        if tag == 0:
            return (True, decode_ok())
        if tag == 1:
            return (False, decode_err())
        raise ValueError("invalid BoltFFI result tag")

    def sequence(self, decode) -> list:
        return [decode() for _ in range(self.u32())]

    def map(self, decode_key, decode_value) -> dict:
        return {decode_key(): decode_value() for _ in range(self.u32())}


def _boltffi_read_wire(data: bytes, decode):
    reader = _BoltFfiWireReader(data)
    try:
        value = decode(reader)
    except struct.error as error:
        raise ValueError("truncated BoltFFI wire bytes") from error
    reader.finish()
    return value



def _boltffi_read_34a7cde8603a4160(data: bytes):
    return _boltffi_read_wire(data, lambda reader: FfiError._boltffi_from_reader(reader))


_native._register_wire_codec("read_34a7cde8603a4160", _boltffi_read_34a7cde8603a4160)


def _boltffi_read_0de21504f16dc720(data: bytes):
    return _boltffi_read_wire(data, lambda reader: reader.bytes())


_native._register_wire_codec("read_0de21504f16dc720", _boltffi_read_0de21504f16dc720)


def _boltffi_read_89cd31291d2aefa4(data: bytes):
    return _boltffi_read_wire(data, lambda reader: reader.string())


_native._register_wire_codec("read_89cd31291d2aefa4", _boltffi_read_89cd31291d2aefa4)


def _boltffi_read_10f089c0d25967f7(data: bytes):
    return _boltffi_read_wire(data, lambda reader: reader.optional(lambda: RowLayout._boltffi_from_reader(reader)))


_native._register_wire_codec("read_10f089c0d25967f7", _boltffi_read_10f089c0d25967f7)


def _boltffi_read_d4a279f0b66ffdf1(data: bytes):
    return _boltffi_read_wire(data, lambda reader: FfiLeanVerification._boltffi_from_reader(reader))


_native._register_wire_codec("read_d4a279f0b66ffdf1", _boltffi_read_d4a279f0b66ffdf1)


def _boltffi_read_8d2d829a1f45e1bf(data: bytes):
    return _boltffi_read_wire(data, lambda reader: reader.sequence(lambda: LspDiagnostic._boltffi_from_reader(reader)))


_native._register_wire_codec("read_8d2d829a1f45e1bf", _boltffi_read_8d2d829a1f45e1bf)


def _boltffi_read_ed32d691c910252e(data: bytes):
    return _boltffi_read_wire(data, lambda reader: reader.sequence(lambda: LspCompletionItem._boltffi_from_reader(reader)))


_native._register_wire_codec("read_ed32d691c910252e", _boltffi_read_ed32d691c910252e)


def _boltffi_read_f0e08dd9d4fa9daa(data: bytes):
    return _boltffi_read_wire(data, lambda reader: reader.optional(lambda: LspHover._boltffi_from_reader(reader)))


_native._register_wire_codec("read_f0e08dd9d4fa9daa", _boltffi_read_f0e08dd9d4fa9daa)


def _boltffi_read_4d382a8972da689d(data: bytes):
    return _boltffi_read_wire(data, lambda reader: reader.sequence(lambda: LspOperatorDoc._boltffi_from_reader(reader)))


_native._register_wire_codec("read_4d382a8972da689d", _boltffi_read_4d382a8972da689d)


def _boltffi_read_d0fb31b025edeed5(data: bytes):
    return _boltffi_read_wire(data, lambda reader: reader.optional(lambda: LspSignatureHelp._boltffi_from_reader(reader)))


_native._register_wire_codec("read_d0fb31b025edeed5", _boltffi_read_d0fb31b025edeed5)



def _boltffi_write_7cf4c304d4c7a5ce(script) -> bytes:
    return _boltffi_wire_string(script)


_native._register_wire_codec("write_7cf4c304d4c7a5ce", _boltffi_write_7cf4c304d4c7a5ce)


def _boltffi_write_f5eec98f979feeb7(options) -> bytes:
    return _boltffi_wire_optional(options, lambda __boltffi_value_0: __boltffi_value_0._boltffi_wire())


_native._register_wire_codec("write_f5eec98f979feeb7", _boltffi_write_f5eec98f979feeb7)


def _boltffi_write_6864fe2eb04c3198(ipc_bytes) -> bytes:
    return _boltffi_wire_bytes(ipc_bytes)


_native._register_wire_codec("write_6864fe2eb04c3198", _boltffi_write_6864fe2eb04c3198)


def _boltffi_write_4184e9807b62824a(row_bytes) -> bytes:
    return _boltffi_wire_bytes(row_bytes)


_native._register_wire_codec("write_4184e9807b62824a", _boltffi_write_4184e9807b62824a)


def _boltffi_write_af047352c661dda4(bytes) -> bytes:
    return _boltffi_wire_bytes(bytes)


_native._register_wire_codec("write_af047352c661dda4", _boltffi_write_af047352c661dda4)



class FfiConstValue:
    """Externally supplied compile-time constant value across the FFI boundary."""
    __slots__ = ()

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "FfiConstValue":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "FfiConstValue":
        tag = reader.u32()
        if tag == 0:
            return FfiConstValueInt._boltffi_from_reader_payload(reader)
        if tag == 1:
            return FfiConstValueUInt._boltffi_from_reader_payload(reader)
        if tag == 2:
            return FfiConstValueFloat._boltffi_from_reader_payload(reader)
        if tag == 3:
            return FfiConstValueBool._boltffi_from_reader_payload(reader)
        if tag == 4:
            return FfiConstValueString._boltffi_from_reader_payload(reader)
        if tag == 5:
            return FfiConstValueDecimal._boltffi_from_reader_payload(reader)
        if tag == 6:
            return FfiConstValueDate._boltffi_from_reader_payload(reader)
        if tag == 7:
            return FfiConstValueTime._boltffi_from_reader_payload(reader)
        if tag == 8:
            return FfiConstValueIntList._boltffi_from_reader_payload(reader)
        if tag == 9:
            return FfiConstValueFloatList._boltffi_from_reader_payload(reader)
        if tag == 10:
            return FfiConstValueStringList._boltffi_from_reader_payload(reader)
        raise ValueError("invalid FfiConstValue tag")


@dataclass(frozen=True, slots=True)
class FfiConstValueInt(FfiConstValue):
    field_0: int

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(0) + b"".join((
            _boltffi_wire_i64(self.field_0),
        ))

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "FfiConstValueInt":
        return cls(
            field_0=reader.i64(),
        )


@dataclass(frozen=True, slots=True)
class FfiConstValueUInt(FfiConstValue):
    field_0: int

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(1) + b"".join((
            _boltffi_wire_u64(self.field_0),
        ))

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "FfiConstValueUInt":
        return cls(
            field_0=reader.u64(),
        )


@dataclass(frozen=True, slots=True)
class FfiConstValueFloat(FfiConstValue):
    field_0: float

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(2) + b"".join((
            _boltffi_wire_f64(self.field_0),
        ))

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "FfiConstValueFloat":
        return cls(
            field_0=reader.f64(),
        )


@dataclass(frozen=True, slots=True)
class FfiConstValueBool(FfiConstValue):
    field_0: bool

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(3) + b"".join((
            _boltffi_wire_bool(self.field_0),
        ))

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "FfiConstValueBool":
        return cls(
            field_0=reader.bool(),
        )


@dataclass(frozen=True, slots=True)
class FfiConstValueString(FfiConstValue):
    field_0: str

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(4) + b"".join((
            _boltffi_wire_string(self.field_0),
        ))

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "FfiConstValueString":
        return cls(
            field_0=reader.string(),
        )


@dataclass(frozen=True, slots=True)
class FfiConstValueDecimal(FfiConstValue):
    field_0: str

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(5) + b"".join((
            _boltffi_wire_string(self.field_0),
        ))

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "FfiConstValueDecimal":
        return cls(
            field_0=reader.string(),
        )


@dataclass(frozen=True, slots=True)
class FfiConstValueDate(FfiConstValue):
    field_0: int

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(6) + b"".join((
            _boltffi_wire_i32(self.field_0),
        ))

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "FfiConstValueDate":
        return cls(
            field_0=reader.i32(),
        )


@dataclass(frozen=True, slots=True)
class FfiConstValueTime(FfiConstValue):
    field_0: int

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(7) + b"".join((
            _boltffi_wire_i64(self.field_0),
        ))

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "FfiConstValueTime":
        return cls(
            field_0=reader.i64(),
        )


@dataclass(frozen=True, slots=True)
class FfiConstValueIntList(FfiConstValue):
    field_0: list[int]

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(8) + b"".join((
            _boltffi_wire_sequence(self.field_0, len(self.field_0), lambda __boltffi_value_0: _boltffi_wire_i64(__boltffi_value_0)),
        ))

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "FfiConstValueIntList":
        return cls(
            field_0=reader.sequence(lambda: reader.i64()),
        )


@dataclass(frozen=True, slots=True)
class FfiConstValueFloatList(FfiConstValue):
    field_0: list[float]

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(9) + b"".join((
            _boltffi_wire_sequence(self.field_0, len(self.field_0), lambda __boltffi_value_0: _boltffi_wire_f64(__boltffi_value_0)),
        ))

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "FfiConstValueFloatList":
        return cls(
            field_0=reader.sequence(lambda: reader.f64()),
        )


@dataclass(frozen=True, slots=True)
class FfiConstValueStringList(FfiConstValue):
    field_0: list[str]

    def _boltffi_wire(self) -> bytes:
        return _boltffi_wire_u32(10) + b"".join((
            _boltffi_wire_sequence(self.field_0, len(self.field_0), lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
        ))

    @classmethod
    def _boltffi_from_reader_payload(cls, reader: "_BoltFfiWireReader") -> "FfiConstValueStringList":
        return cls(
            field_0=reader.sequence(lambda: reader.string()),
        )



_native._register_ffi_const_value(FfiConstValue)



class RowFieldKind(IntEnum):
    """Fixed-width or UTF-8 field kind in the frozen-schema single-row wire codec."""
    BOOL = 0
    INT8 = 1
    INT16 = 2
    INT32 = 3
    INT64 = 4
    U_INT8 = 5
    U_INT16 = 6
    U_INT32 = 7
    U_INT64 = 8
    FLOAT32 = 9
    FLOAT64 = 10
    DATE = 11
    TIME = 12
    DATETIME_MS = 13
    DATETIME_US = 14
    DATETIME_NS = 15
    DURATION_MS = 16
    DURATION_US = 17
    DURATION_NS = 18
    STRING = 19
    CATEGORICAL = 20

_native._register_row_field_kind(RowFieldKind)




@dataclass(frozen=True, slots=True)
class CompileOptions:
    """Compilation options for a RingState script."""
    fast_math: bool
    opt_iter_limit: int | None
    opt_node_limit: int | None
    consts: list[FfiConstEntry]

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_bool(self.fast_math),
            _boltffi_wire_optional(self.opt_iter_limit, lambda __boltffi_value_0: _boltffi_wire_u32(__boltffi_value_0)),
            _boltffi_wire_optional(self.opt_node_limit, lambda __boltffi_value_0: _boltffi_wire_u32(__boltffi_value_0)),
            _boltffi_wire_sequence(self.consts, len(self.consts), lambda __boltffi_value_0: __boltffi_value_0._boltffi_wire()),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "CompileOptions":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "CompileOptions":
        return cls(
            fast_math=reader.bool(),
            opt_iter_limit=reader.optional(lambda: reader.u32()),
            opt_node_limit=reader.optional(lambda: reader.u32()),
            consts=reader.sequence(lambda: FfiConstEntry._boltffi_from_reader(reader)),
        )


_native._register_compile_options(CompileOptions)



@dataclass(frozen=True, slots=True)
class FfiConstEntry:
    """Named compile-time constant entry passed in [`CompileOptions::consts`]."""
    name: str
    value: FfiConstValue

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_string(self.name),
            self.value._boltffi_wire(),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "FfiConstEntry":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "FfiConstEntry":
        return cls(
            name=reader.string(),
            value=FfiConstValue._boltffi_from_reader(reader),
        )


_native._register_ffi_const_entry(FfiConstEntry)



@dataclass(frozen=True, slots=True)
class FfiError:
    """Error returned across the language binding boundary."""
    message: str

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_string(self.message),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "FfiError":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "FfiError":
        return cls(
            message=reader.string(),
        )


_native._register_ffi_error(FfiError)


class FfiErrorException(RuntimeError):
    __slots__ = ("error",)

    def __init__(self, error: FfiError) -> None:
        self.error = error
        super().__init__(error)



@dataclass(frozen=True, slots=True)
class FfiLeanVerification:
    """Formal Lean 4 verification result returned by [`Plan::verify_lean`]."""
    passed: bool
    issues: list[str]

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_bool(self.passed),
            _boltffi_wire_sequence(self.issues, len(self.issues), lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "FfiLeanVerification":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "FfiLeanVerification":
        return cls(
            passed=reader.bool(),
            issues=reader.sequence(lambda: reader.string()),
        )


_native._register_ffi_lean_verification(FfiLeanVerification)



@dataclass(frozen=True, slots=True)
class LspCompletionItem:
    """Autocomplete suggestion returned by `lsp_complete`."""
    label: str
    kind: int
    """Matches LSP CompletionItemKind (2=Method, 3=Function, 5=Field, 6=Variable, 14=Keyword)."""
    detail: str
    documentation: str
    insert_text: str

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_string(self.label),
            _boltffi_wire_u32(self.kind),
            _boltffi_wire_string(self.detail),
            _boltffi_wire_string(self.documentation),
            _boltffi_wire_string(self.insert_text),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "LspCompletionItem":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "LspCompletionItem":
        return cls(
            label=reader.string(),
            kind=reader.u32(),
            detail=reader.string(),
            documentation=reader.string(),
            insert_text=reader.string(),
        )


_native._register_lsp_completion_item(LspCompletionItem)



@dataclass(frozen=True, slots=True)
class LspDiagnostic:
    """Structured diagnostic returned by `lsp_analyze`."""
    code: str
    severity: int
    """1=Error, 2=Warning, 3=Information, 4=Hint (matches LSP DiagnosticSeverity)."""
    start_byte: int
    end_byte: int
    line: int
    """1-based line number."""
    col: int
    """1-based column number."""
    message: str
    hint: str | None

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_string(self.code),
            _boltffi_wire_u32(self.severity),
            _boltffi_wire_u32(self.start_byte),
            _boltffi_wire_u32(self.end_byte),
            _boltffi_wire_u32(self.line),
            _boltffi_wire_u32(self.col),
            _boltffi_wire_string(self.message),
            _boltffi_wire_optional(self.hint, lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "LspDiagnostic":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "LspDiagnostic":
        return cls(
            code=reader.string(),
            severity=reader.u32(),
            start_byte=reader.u32(),
            end_byte=reader.u32(),
            line=reader.u32(),
            col=reader.u32(),
            message=reader.string(),
            hint=reader.optional(lambda: reader.string()),
        )


_native._register_lsp_diagnostic(LspDiagnostic)



@dataclass(frozen=True, slots=True)
class LspHover:
    """Hover documentation returned by `lsp_hover`."""
    contents_markdown: str
    start_byte: int
    end_byte: int

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_string(self.contents_markdown),
            _boltffi_wire_u32(self.start_byte),
            _boltffi_wire_u32(self.end_byte),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "LspHover":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "LspHover":
        return cls(
            contents_markdown=reader.string(),
            start_byte=reader.u32(),
            end_byte=reader.u32(),
        )


_native._register_lsp_hover(LspHover)



@dataclass(frozen=True, slots=True)
class LspOperatorDoc:
    """Declarative operator documentation entry returned by `lsp_list_operators`."""
    name: str
    aliases: list[str]
    category: str
    signature: str
    summary: str
    over_policy: str
    streaming: str
    parameters: list[LspParamInfo]

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_string(self.name),
            _boltffi_wire_sequence(self.aliases, len(self.aliases), lambda __boltffi_value_0: _boltffi_wire_string(__boltffi_value_0)),
            _boltffi_wire_string(self.category),
            _boltffi_wire_string(self.signature),
            _boltffi_wire_string(self.summary),
            _boltffi_wire_string(self.over_policy),
            _boltffi_wire_string(self.streaming),
            _boltffi_wire_sequence(self.parameters, len(self.parameters), lambda __boltffi_value_0: __boltffi_value_0._boltffi_wire()),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "LspOperatorDoc":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "LspOperatorDoc":
        return cls(
            name=reader.string(),
            aliases=reader.sequence(lambda: reader.string()),
            category=reader.string(),
            signature=reader.string(),
            summary=reader.string(),
            over_policy=reader.string(),
            streaming=reader.string(),
            parameters=reader.sequence(lambda: LspParamInfo._boltffi_from_reader(reader)),
        )


_native._register_lsp_operator_doc(LspOperatorDoc)



@dataclass(frozen=True, slots=True)
class LspParamInfo:
    """Parameter metadata inside [`LspSignatureHelp`]."""
    label: str
    documentation: str

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_string(self.label),
            _boltffi_wire_string(self.documentation),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "LspParamInfo":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "LspParamInfo":
        return cls(
            label=reader.string(),
            documentation=reader.string(),
        )


_native._register_lsp_param_info(LspParamInfo)



@dataclass(frozen=True, slots=True)
class LspSignatureHelp:
    """Signature help returned by `lsp_signature_help`."""
    label: str
    documentation: str
    parameters: list[LspParamInfo]
    active_parameter: int

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_string(self.label),
            _boltffi_wire_string(self.documentation),
            _boltffi_wire_sequence(self.parameters, len(self.parameters), lambda __boltffi_value_0: __boltffi_value_0._boltffi_wire()),
            _boltffi_wire_u32(self.active_parameter),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "LspSignatureHelp":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "LspSignatureHelp":
        return cls(
            label=reader.string(),
            documentation=reader.string(),
            parameters=reader.sequence(lambda: LspParamInfo._boltffi_from_reader(reader)),
            active_parameter=reader.u32(),
        )


_native._register_lsp_signature_help(LspSignatureHelp)



@dataclass(frozen=True, slots=True)
class RowFieldSpec:
    """Single field descriptor in [`RowLayout`]."""
    name: str
    kind: RowFieldKind

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_string(self.name),
            _boltffi_wire_i32(_boltffi_enum_value(self.kind, RowFieldKind, "RowFieldKind")),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "RowFieldSpec":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "RowFieldSpec":
        return cls(
            name=reader.string(),
            kind=RowFieldKind(reader.i32()),
        )


_native._register_row_field_spec(RowFieldSpec)



@dataclass(frozen=True, slots=True)
class RowLayout:
    """Authoritative frozen-schema single-row wire layout exported by [`crate::LiveEngine`]."""
    layout_id: int
    entity_idx: int
    time_idx: int
    input_fields: list[RowFieldSpec]
    output_fields: list[RowFieldSpec]

    def _boltffi_wire(self) -> bytes:
        return b"".join((
            _boltffi_wire_u32(self.layout_id),
            _boltffi_wire_u32(self.entity_idx),
            _boltffi_wire_u32(self.time_idx),
            _boltffi_wire_sequence(self.input_fields, len(self.input_fields), lambda __boltffi_value_0: __boltffi_value_0._boltffi_wire()),
            _boltffi_wire_sequence(self.output_fields, len(self.output_fields), lambda __boltffi_value_0: __boltffi_value_0._boltffi_wire()),
        ))

    @classmethod
    def _boltffi_from_wire(cls, data: bytes) -> "RowLayout":
        reader = _BoltFfiWireReader(data)
        try:
            value = cls._boltffi_from_reader(reader)
        except struct.error as error:
            raise ValueError("truncated BoltFFI wire bytes") from error
        reader.finish()
        return value

    @classmethod
    def _boltffi_from_reader(cls, reader: "_BoltFfiWireReader") -> "RowLayout":
        return cls(
            layout_id=reader.u32(),
            entity_idx=reader.u32(),
            time_idx=reader.u32(),
            input_fields=reader.sequence(lambda: RowFieldSpec._boltffi_from_reader(reader)),
            output_fields=reader.sequence(lambda: RowFieldSpec._boltffi_from_reader(reader)),
        )


_native._register_row_layout(RowLayout)




class BatchEngine:
    """Native batch evaluation engine for full multi-entity time-series and cross-sectional tables."""
    __slots__ = ("_handle",)


    def __init__(self) -> None:
        raise TypeError("BatchEngine cannot be constructed directly")


    @classmethod
    def _from_handle(cls, handle: int) -> "BatchEngine":
        value = cls.__new__(cls)
        value._handle = handle
        return value

    def __del__(self) -> None:
        handle = getattr(self, "_handle", None)
        if handle is not None:
            self._handle = None
            _native._boltffi_batch_engine_release(handle)

    @classmethod
    def build(cls, plan: Plan) -> "BatchEngine":
        """Instantiate a [`BatchEngine`] from a compiled [`Plan`]."""
        return BatchEngine._from_handle(_native._boltffi_batch_engine_build(plan))

    @classmethod
    def compile(cls, script: str, options: CompileOptions | None) -> "BatchEngine":
        """Compile a RingState script (declaring `schema { ... }`, `key entity`, and `key time`)
        into a [`BatchEngine`].
        """
        return BatchEngine._from_handle(_boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_batch_engine_compile(script, _boltffi_wire_optional(options, lambda __boltffi_value_0: __boltffi_value_0._boltffi_wire()))))

    def eval(self, ipc_bytes: bytes) -> bytes:
        """Evaluate the compiled plan over an Arrow IPC stream buffer in batch mode."""
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_batch_engine_eval(self, ipc_bytes))

    def input_schema_ipc(self) -> bytes:
        """Minimal required input schema serialized as a 0-row Arrow IPC stream."""
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_batch_engine_input_schema_ipc(self))

    def output_schema_ipc(self) -> bytes:
        """Output schema serialized as a 0-row Arrow IPC stream."""
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_batch_engine_output_schema_ipc(self))

    def entity_col(self) -> str:
        """Configured entity grouping column name."""
        return _native._boltffi_batch_engine_entity_col(self)

    def time_col(self) -> str:
        """Configured timestamp column name."""
        return _native._boltffi_batch_engine_time_col(self)

    def plan(self) -> Plan:
        """Return a reusable [`Plan`] handle sharing the compiled execution graph."""
        return Plan._from_handle(_native._boltffi_batch_engine_plan(self))




class LiveEngine:
    """Stateful live evaluator supporting single-entity `put` previews
    and cross-section `commit` / `commit_at` commits.
    """
    __slots__ = ("_handle",)


    def __init__(self) -> None:
        raise TypeError("LiveEngine cannot be constructed directly")


    @classmethod
    def _from_handle(cls, handle: int) -> "LiveEngine":
        value = cls.__new__(cls)
        value._handle = handle
        return value

    def __del__(self) -> None:
        handle = getattr(self, "_handle", None)
        if handle is not None:
            self._handle = None
            _native._boltffi_live_engine_release(handle)

    @classmethod
    def build(cls, plan: Plan) -> "LiveEngine":
        """Instantiate a [`LiveEngine`] from a compiled [`Plan`]."""
        return LiveEngine._from_handle(_boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_live_engine_build(plan)))

    @classmethod
    def compile(cls, script: str, options: CompileOptions | None) -> "LiveEngine":
        """Compile a RingState script (declaring `schema { ... }`, `key entity`, and `key time`)
        into a [`LiveEngine`].
        """
        return LiveEngine._from_handle(_boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_live_engine_compile(script, _boltffi_wire_optional(options, lambda __boltffi_value_0: __boltffi_value_0._boltffi_wire()))))

    def put(self, ipc_bytes: bytes) -> bytes:
        """Ingest a single-entity Arrow IPC update for real-time preview
        (cross-section output columns are filled with `null`).
        """
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_live_engine_put(self, ipc_bytes))

    def row_layout(self) -> RowLayout | None:
        """Internal: export the frozen-schema single-row binary wire layout, or `None`
        if the schema uses types that remain on the Arrow IPC path.
        """
        return _boltffi_read_wire(_native._boltffi_live_engine_row_layout(self), lambda reader: reader.optional(lambda: RowLayout._boltffi_from_reader(reader)))

    def put_row_wire(self, row_bytes: bytes, return_ipc: bool) -> bytes:
        """Internal: ingest a single-entity row encoded in the frozen-schema binary wire format.

        When `return_ipc` is `true`, returns an Arrow IPC stream (using the cached output schema);
        when `false`, returns the 1-row output encoded in the same compact binary wire format.
        """
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_live_engine_put_row_wire(self, row_bytes, return_ipc))

    def commit(self) -> bytes:
        """Seal and align all registered entities at the latest pending timestamp,
        null-padding missing entities, and run the full staged DAG including cross-section ops.
        """
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_live_engine_commit(self))

    def commit_at(self, ts: int) -> bytes:
        """Seal and align all registered entities at explicit timestamp `ts`."""
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_live_engine_commit_at(self, ts))

    def step(self, ipc_bytes: bytes) -> bytes:
        """Advance the live engine by `1..K` full cross-section ticks encoded in an Arrow IPC stream.

        Returns an error without mutating state if there is uncommitted `put` data; call `commit` first.
        """
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_live_engine_step(self, ipc_bytes))

    def num_entities(self) -> int:
        """Number of distinct entities currently tracked in the live engine."""
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_live_engine_num_entities(self))

    def dumps(self) -> bytes:
        """Serialize all committed live-engine state to a byte-deterministic binary snapshot."""
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_live_engine_dumps(self))

    def loads(self, bytes: bytes) -> None:
        """Atomically validate and restore live-engine state from a committed binary snapshot."""
        _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_live_engine_loads(self, bytes))

    def input_schema_ipc(self) -> bytes:
        """Minimal required input schema serialized as a 0-row Arrow IPC stream."""
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_live_engine_input_schema_ipc(self))

    def output_schema_ipc(self) -> bytes:
        """Output schema serialized as a 0-row Arrow IPC stream."""
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_live_engine_output_schema_ipc(self))

    def entity_col(self) -> str:
        """Configured entity grouping column name."""
        return _native._boltffi_live_engine_entity_col(self)

    def time_col(self) -> str:
        """Configured timestamp column name."""
        return _native._boltffi_live_engine_time_col(self)

    def plan(self) -> Plan:
        """Return a reusable [`Plan`] handle sharing the compiled execution graph."""
        return Plan._from_handle(_native._boltffi_live_engine_plan(self))




class Plan:
    """Compiled RingState execution plan backed by an immutable frozen DAG."""
    __slots__ = ("_handle",)


    def __init__(self) -> None:
        raise TypeError("Plan cannot be constructed directly")


    @classmethod
    def _from_handle(cls, handle: int) -> "Plan":
        value = cls.__new__(cls)
        value._handle = handle
        return value

    def __del__(self) -> None:
        handle = getattr(self, "_handle", None)
        if handle is not None:
            self._handle = None
            _native._boltffi_plan_release(handle)

    def input_schema_ipc(self) -> bytes:
        """Minimal required input schema serialized as a 0-row Arrow IPC stream."""
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_plan_input_schema_ipc(self))

    def output_schema_ipc(self) -> bytes:
        """Output schema serialized as a 0-row Arrow IPC stream."""
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_plan_output_schema_ipc(self))

    def entity_col(self) -> str:
        """Configured entity grouping column name."""
        return _native._boltffi_plan_entity_col(self)

    def time_col(self) -> str:
        """Configured timestamp column name."""
        return _native._boltffi_plan_time_col(self)

    def is_streaming(self) -> bool:
        """Whether this plan is admissible in [`StreamEngine`] and [`LiveEngine`]."""
        return _native._boltffi_plan_is_streaming(self)

    def verify_lean(self) -> FfiLeanVerification:
        """Formally verify this compiled plan (DAG acyclicity, strict typing, and PIT causality)
        using the embedded pure-Rust Lean 4 kernel (`nanoda_lib`).
        """
        return _native._boltffi_plan_verify_lean(self)




class StreamEngine:
    """Stateful incremental streaming evaluator supporting `1..K` full cross-section ticks per `step`."""
    __slots__ = ("_handle",)


    def __init__(self) -> None:
        raise TypeError("StreamEngine cannot be constructed directly")


    @classmethod
    def _from_handle(cls, handle: int) -> "StreamEngine":
        value = cls.__new__(cls)
        value._handle = handle
        return value

    def __del__(self) -> None:
        handle = getattr(self, "_handle", None)
        if handle is not None:
            self._handle = None
            _native._boltffi_stream_engine_release(handle)

    @classmethod
    def build(cls, plan: Plan) -> "StreamEngine":
        """Instantiate a [`StreamEngine`] from a compiled [`Plan`]."""
        return StreamEngine._from_handle(_boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_stream_engine_build(plan)))

    @classmethod
    def compile(cls, script: str, options: CompileOptions | None) -> "StreamEngine":
        """Compile a RingState script (declaring `schema { ... }`, `key entity`, and `key time`)
        into a [`StreamEngine`].
        """
        return StreamEngine._from_handle(_boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_stream_engine_compile(script, _boltffi_wire_optional(options, lambda __boltffi_value_0: __boltffi_value_0._boltffi_wire()))))

    def step(self, ipc_bytes: bytes) -> bytes:
        """Advance the streaming engine by `1..K` full cross-section ticks encoded in an Arrow IPC stream."""
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_stream_engine_step(self, ipc_bytes))

    def input_schema_ipc(self) -> bytes:
        """Minimal required input schema serialized as a 0-row Arrow IPC stream."""
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_stream_engine_input_schema_ipc(self))

    def output_schema_ipc(self) -> bytes:
        """Output schema serialized as a 0-row Arrow IPC stream."""
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_stream_engine_output_schema_ipc(self))

    def entity_col(self) -> str:
        """Configured entity grouping column name."""
        return _native._boltffi_stream_engine_entity_col(self)

    def time_col(self) -> str:
        """Configured timestamp column name."""
        return _native._boltffi_stream_engine_time_col(self)

    def plan(self) -> Plan:
        """Return a reusable [`Plan`] handle sharing the compiled execution graph."""
        return Plan._from_handle(_native._boltffi_stream_engine_plan(self))

    def dumps(self) -> bytes:
        """Serialize all committed streaming state to a byte-deterministic binary snapshot."""
        return _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_stream_engine_dumps(self))

    def loads(self, bytes: bytes) -> None:
        """Atomically validate and restore streaming state from a binary snapshot."""
        _boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native._boltffi_stream_engine_loads(self, bytes))







def compile(script: str, options: CompileOptions | None) -> Plan:
    """Compile a RingState script (declaring `schema { ... }`, `key entity`, and `key time`)
    into a reusable [`Plan`].
    """
    return Plan._from_handle(_boltffi_call(_boltffi_read_34a7cde8603a4160, lambda: _native.compile(script, _boltffi_wire_optional(options, lambda __boltffi_value_0: __boltffi_value_0._boltffi_wire()))))
def lsp_analyze(script: str) -> list[LspDiagnostic]:
    """Analyze a RingState DSL script (declaring `schema { ... }`, `key entity`, and `key time`)
    and return all diagnostics.
    """
    return _boltffi_read_wire(_native.lsp_analyze(script), lambda reader: reader.sequence(lambda: LspDiagnostic._boltffi_from_reader(reader)))
def lsp_complete(script: str, byte_offset: int) -> list[LspCompletionItem]:
    """Compute context-aware autocomplete suggestions at a UTF-8 byte offset."""
    return _native.lsp_complete(script, byte_offset)
def lsp_hover(script: str, byte_offset: int) -> LspHover | None:
    """Compute hover documentation at a UTF-8 byte offset."""
    return _boltffi_read_wire(_native.lsp_hover(script, byte_offset), lambda reader: reader.optional(lambda: LspHover._boltffi_from_reader(reader)))
def lsp_list_operators() -> list[LspOperatorDoc]:
    """Export the complete catalog of RingState DSL operators and their parameter specs."""
    return _boltffi_read_wire(_native.lsp_list_operators(), lambda reader: reader.sequence(lambda: LspOperatorDoc._boltffi_from_reader(reader)))
def lsp_signature_help(script: str, byte_offset: int) -> LspSignatureHelp | None:
    """Compute active function/method call signature help at a UTF-8 byte offset."""
    return _boltffi_read_wire(_native.lsp_signature_help(script, byte_offset), lambda reader: reader.optional(lambda: LspSignatureHelp._boltffi_from_reader(reader)))

MODULE_NAME = "_ringstate_native"
PACKAGE_NAME = "ringstate_ffi"
PACKAGE_VERSION = "0.1.7"

__all__ = [
    "MODULE_NAME",
    "PACKAGE_NAME",
    "PACKAGE_VERSION",
    "CompileOptions",
    "FfiConstEntry",
    "FfiError",
    "FfiErrorException",
    "FfiLeanVerification",
    "LspCompletionItem",
    "LspDiagnostic",
    "LspHover",
    "LspOperatorDoc",
    "LspParamInfo",
    "LspSignatureHelp",
    "RowFieldSpec",
    "RowLayout",
    "FfiConstValue",
    "FfiConstValueInt",
    "FfiConstValueUInt",
    "FfiConstValueFloat",
    "FfiConstValueBool",
    "FfiConstValueString",
    "FfiConstValueDecimal",
    "FfiConstValueDate",
    "FfiConstValueTime",
    "FfiConstValueIntList",
    "FfiConstValueFloatList",
    "FfiConstValueStringList",
    "RowFieldKind",
    "BatchEngine",
    "LiveEngine",
    "Plan",
    "StreamEngine",
    "compile",
    "lsp_analyze",
    "lsp_complete",
    "lsp_hover",
    "lsp_list_operators",
    "lsp_signature_help",
]
