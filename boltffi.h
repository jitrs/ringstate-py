#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#if defined(_MSC_VER)
#include <intrin.h>
#elif !defined(__cplusplus)
#include <stdatomic.h>
#endif

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    int32_t code;
} FfiStatus;

#ifdef __cplusplus
static inline FfiStatus boltffi_status_from_code(int32_t code) {
    FfiStatus status = { code };
    return status;
}
#define FFI_STATUS_OK boltffi_status_from_code(0)
#define FFI_STATUS_NULL_POINTER boltffi_status_from_code(1)
#define FFI_STATUS_BUFFER_TOO_SMALL boltffi_status_from_code(2)
#define FFI_STATUS_INVALID_ARG boltffi_status_from_code(3)
#define FFI_STATUS_CANCELLED boltffi_status_from_code(4)
#define FFI_STATUS_INTERNAL_ERROR boltffi_status_from_code(100)
#else
#define FFI_STATUS_OK ((FfiStatus){0})
#define FFI_STATUS_NULL_POINTER ((FfiStatus){1})
#define FFI_STATUS_BUFFER_TOO_SMALL ((FfiStatus){2})
#define FFI_STATUS_INVALID_ARG ((FfiStatus){3})
#define FFI_STATUS_CANCELLED ((FfiStatus){4})
#define FFI_STATUS_INTERNAL_ERROR ((FfiStatus){100})
#endif

typedef struct {
    uint8_t *ptr;
    uintptr_t len;
    uintptr_t cap;
    uintptr_t align;
} FfiBuf_u8;

typedef struct {
    uint8_t *ptr;
    uintptr_t len;
    uintptr_t cap;
} FfiString;

typedef struct {
    FfiString message;
} FfiError;

typedef struct {
    const uint8_t *ptr;
    uintptr_t len;
} FfiSpan;

typedef const void *RustFutureHandle;
typedef int8_t StreamPollResult;
typedef int32_t WaitResult;
typedef void (*RustFutureContinuationCallback)(uint64_t callback_data, int8_t poll_result);
typedef void (*StreamContinuationCallback)(uint64_t callback_data, StreamPollResult result);

#if defined(_MSC_VER)
static inline bool boltffi_atomic_u8_cas(uint8_t *state, uint8_t expected, uint8_t desired) {
    return _InterlockedCompareExchange8((volatile char *)state, (char)desired, (char)expected) == (char)expected;
}

static inline uint64_t boltffi_atomic_u64_exchange(uint64_t *slot, uint64_t value) {
    return (uint64_t)_InterlockedExchange64((volatile __int64 *)slot, (__int64)value);
}

static inline bool boltffi_atomic_u64_cas(uint64_t *slot, uint64_t expected, uint64_t desired) {
    return (uint64_t)_InterlockedCompareExchange64((volatile __int64 *)slot, (__int64)desired, (__int64)expected) == expected;
}

static inline uint64_t boltffi_atomic_u64_load(uint64_t *slot) {
    return (uint64_t)_InterlockedCompareExchange64((volatile __int64 *)slot, 0, 0);
}
#elif defined(__cplusplus) && (defined(__clang__) || defined(__GNUC__))
static inline bool boltffi_atomic_u8_cas(uint8_t *state, uint8_t expected, uint8_t desired) {
    return __atomic_compare_exchange_n(state, &expected, desired, false, __ATOMIC_ACQ_REL, __ATOMIC_ACQUIRE);
}

static inline uint64_t boltffi_atomic_u64_exchange(uint64_t *slot, uint64_t value) {
    return __atomic_exchange_n(slot, value, __ATOMIC_ACQ_REL);
}

static inline bool boltffi_atomic_u64_cas(uint64_t *slot, uint64_t expected, uint64_t desired) {
    return __atomic_compare_exchange_n(slot, &expected, desired, false, __ATOMIC_ACQ_REL, __ATOMIC_ACQUIRE);
}

static inline uint64_t boltffi_atomic_u64_load(uint64_t *slot) {
    return __atomic_load_n(slot, __ATOMIC_ACQUIRE);
}
#elif defined(__cplusplus)
#error "BoltFFI C++ atomics require GCC, Clang, or MSVC"
#else
static inline bool boltffi_atomic_u8_cas(uint8_t *state, uint8_t expected, uint8_t desired) {
    return atomic_compare_exchange_strong_explicit((_Atomic uint8_t *)state, &expected, desired, memory_order_acq_rel, memory_order_acquire);
}

static inline uint64_t boltffi_atomic_u64_exchange(uint64_t *slot, uint64_t value) {
    return atomic_exchange_explicit((_Atomic uint64_t *)slot, value, memory_order_acq_rel);
}

static inline bool boltffi_atomic_u64_cas(uint64_t *slot, uint64_t expected, uint64_t desired) {
    return atomic_compare_exchange_strong_explicit((_Atomic uint64_t *)slot, &expected, desired, memory_order_acq_rel, memory_order_acquire);
}

static inline uint64_t boltffi_atomic_u64_load(uint64_t *slot) {
    return atomic_load_explicit((_Atomic uint64_t *)slot, memory_order_acquire);
}
#endif

typedef struct {
    uint64_t handle;
    const void *vtable;
} BoltFFICallbackHandle;

void boltffi_free_string(FfiString string);
void boltffi_free_buf(FfiBuf_u8 buf);
FfiString boltffi_buf_into_string(FfiBuf_u8 buf);
FfiBuf_u8 boltffi_buf_from_bytes(const uint8_t *ptr, uintptr_t len);
FfiBuf_u8 boltffi_buf_with_len(uintptr_t len);
FfiBuf_u8 boltffi_callback_error(const uint8_t *message, uintptr_t length);
FfiStatus boltffi_last_error_message(FfiString *out);
void boltffi_clear_last_error(void);
typedef uint32_t ___FfiConstValue;
#define FFI_CONST_VALUE_INT ((___FfiConstValue)0)
#define FFI_CONST_VALUE_U_INT ((___FfiConstValue)1)
#define FFI_CONST_VALUE_FLOAT ((___FfiConstValue)2)
#define FFI_CONST_VALUE_BOOL ((___FfiConstValue)3)
#define FFI_CONST_VALUE_STRING ((___FfiConstValue)4)
#define FFI_CONST_VALUE_DECIMAL ((___FfiConstValue)5)
#define FFI_CONST_VALUE_DATE ((___FfiConstValue)6)
#define FFI_CONST_VALUE_TIME ((___FfiConstValue)7)
#define FFI_CONST_VALUE_INT_LIST ((___FfiConstValue)8)
#define FFI_CONST_VALUE_FLOAT_LIST ((___FfiConstValue)9)
#define FFI_CONST_VALUE_STRING_LIST ((___FfiConstValue)10)
typedef int32_t ___RowFieldKind;
#define ROW_FIELD_KIND_BOOL ((___RowFieldKind)0)
#define ROW_FIELD_KIND_INT8 ((___RowFieldKind)1)
#define ROW_FIELD_KIND_INT16 ((___RowFieldKind)2)
#define ROW_FIELD_KIND_INT32 ((___RowFieldKind)3)
#define ROW_FIELD_KIND_INT64 ((___RowFieldKind)4)
#define ROW_FIELD_KIND_U_INT8 ((___RowFieldKind)5)
#define ROW_FIELD_KIND_U_INT16 ((___RowFieldKind)6)
#define ROW_FIELD_KIND_U_INT32 ((___RowFieldKind)7)
#define ROW_FIELD_KIND_U_INT64 ((___RowFieldKind)8)
#define ROW_FIELD_KIND_FLOAT32 ((___RowFieldKind)9)
#define ROW_FIELD_KIND_FLOAT64 ((___RowFieldKind)10)
#define ROW_FIELD_KIND_DATE ((___RowFieldKind)11)
#define ROW_FIELD_KIND_TIME ((___RowFieldKind)12)
#define ROW_FIELD_KIND_DATETIME_MS ((___RowFieldKind)13)
#define ROW_FIELD_KIND_DATETIME_US ((___RowFieldKind)14)
#define ROW_FIELD_KIND_DATETIME_NS ((___RowFieldKind)15)
#define ROW_FIELD_KIND_DURATION_MS ((___RowFieldKind)16)
#define ROW_FIELD_KIND_DURATION_US ((___RowFieldKind)17)
#define ROW_FIELD_KIND_DURATION_NS ((___RowFieldKind)18)
#define ROW_FIELD_KIND_STRING ((___RowFieldKind)19)
#define ROW_FIELD_KIND_CATEGORICAL ((___RowFieldKind)20)
void boltffi_release_class_13ringstate_ffi11BatchEngine(uint64_t handle);
uint64_t boltffi_init_class_13ringstate_ffi11BatchEngine5build(uint64_t plan);
FfiBuf_u8 boltffi_init_class_13ringstate_ffi11BatchEngine7compile(const uint8_t *script_ptr, uintptr_t script_len, const uint8_t *options_ptr, uintptr_t options_len, uint64_t *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi11BatchEngine4eval(uint64_t receiver, const uint8_t *ipc_bytes_ptr, uintptr_t ipc_bytes_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col(uint64_t receiver);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi11BatchEngine8time_col(uint64_t receiver);
uint64_t boltffi_method_class_13ringstate_ffi11BatchEngine4plan(uint64_t receiver);
void boltffi_release_class_13ringstate_ffi10LiveEngine(uint64_t handle);
FfiBuf_u8 boltffi_init_class_13ringstate_ffi10LiveEngine5build(uint64_t plan, uint64_t *return_out);
FfiBuf_u8 boltffi_init_class_13ringstate_ffi10LiveEngine7compile(const uint8_t *script_ptr, uintptr_t script_len, const uint8_t *options_ptr, uintptr_t options_len, uint64_t *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi10LiveEngine3put(uint64_t receiver, const uint8_t *ipc_bytes_ptr, uintptr_t ipc_bytes_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout(uint64_t receiver);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire(uint64_t receiver, const uint8_t *row_bytes_ptr, uintptr_t row_bytes_len, bool return_ipc, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi10LiveEngine6commit(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at(uint64_t receiver, int64_t ts, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi10LiveEngine4step(uint64_t receiver, const uint8_t *ipc_bytes_ptr, uintptr_t ipc_bytes_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities(uint64_t receiver, uint64_t *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi10LiveEngine5dumps(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi10LiveEngine5loads(uint64_t receiver, const uint8_t *bytes_ptr, uintptr_t bytes_len);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col(uint64_t receiver);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi10LiveEngine8time_col(uint64_t receiver);
uint64_t boltffi_method_class_13ringstate_ffi10LiveEngine4plan(uint64_t receiver);
void boltffi_release_class_13ringstate_ffi4Plan(uint64_t handle);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi4Plan10entity_col(uint64_t receiver);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi4Plan8time_col(uint64_t receiver);
bool boltffi_method_class_13ringstate_ffi4Plan12is_streaming(uint64_t receiver);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi4Plan11verify_lean(uint64_t receiver);
void boltffi_release_class_13ringstate_ffi12StreamEngine(uint64_t handle);
FfiBuf_u8 boltffi_init_class_13ringstate_ffi12StreamEngine5build(uint64_t plan, uint64_t *return_out);
FfiBuf_u8 boltffi_init_class_13ringstate_ffi12StreamEngine7compile(const uint8_t *script_ptr, uintptr_t script_len, const uint8_t *options_ptr, uintptr_t options_len, uint64_t *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi12StreamEngine4step(uint64_t receiver, const uint8_t *ipc_bytes_ptr, uintptr_t ipc_bytes_len, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col(uint64_t receiver);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi12StreamEngine8time_col(uint64_t receiver);
uint64_t boltffi_method_class_13ringstate_ffi12StreamEngine4plan(uint64_t receiver);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi12StreamEngine5dumps(uint64_t receiver, FfiBuf_u8 *return_out);
FfiBuf_u8 boltffi_method_class_13ringstate_ffi12StreamEngine5loads(uint64_t receiver, const uint8_t *bytes_ptr, uintptr_t bytes_len);
FfiBuf_u8 boltffi_function_13ringstate_ffi7compile(const uint8_t *script_ptr, uintptr_t script_len, const uint8_t *options_ptr, uintptr_t options_len, uint64_t *return_out);
FfiBuf_u8 boltffi_function_13ringstate_ffi11lsp_analyze(const uint8_t *script_ptr, uintptr_t script_len);
FfiBuf_u8 boltffi_function_13ringstate_ffi12lsp_complete(const uint8_t *script_ptr, uintptr_t script_len, uint32_t byte_offset);
FfiBuf_u8 boltffi_function_13ringstate_ffi9lsp_hover(const uint8_t *script_ptr, uintptr_t script_len, uint32_t byte_offset);
FfiBuf_u8 boltffi_function_13ringstate_ffi18lsp_list_operators(void);
FfiBuf_u8 boltffi_function_13ringstate_ffi18lsp_signature_help(const uint8_t *script_ptr, uintptr_t script_len, uint32_t byte_offset);

#ifdef __cplusplus
}
#endif