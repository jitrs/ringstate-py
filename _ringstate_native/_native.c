#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <float.h>
#include <limits.h>
#include <math.h>
#include <string.h>

#include "../boltffi.h"

#ifdef _WIN32
#include <windows.h>
#else
#include <dlfcn.h>
#endif
typedef void (*boltffi_python_boltffi_free_string_fn)(FfiString);
static boltffi_python_boltffi_free_string_fn boltffi_python_boltffi_free_string = NULL;
typedef void (*boltffi_python_boltffi_free_buf_fn)(FfiBuf_u8);
static boltffi_python_boltffi_free_buf_fn boltffi_python_boltffi_free_buf = NULL;
typedef FfiString (*boltffi_python_boltffi_buf_into_string_fn)(FfiBuf_u8);
static boltffi_python_boltffi_buf_into_string_fn boltffi_python_boltffi_buf_into_string = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_buf_from_bytes_fn)(const uint8_t *, uintptr_t);
static boltffi_python_boltffi_buf_from_bytes_fn boltffi_python_boltffi_buf_from_bytes = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_buf_with_len_fn)(uintptr_t);
static boltffi_python_boltffi_buf_with_len_fn boltffi_python_boltffi_buf_with_len = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_callback_error_fn)(const uint8_t *, uintptr_t);
static boltffi_python_boltffi_callback_error_fn boltffi_python_boltffi_callback_error = NULL;
typedef FfiStatus (*boltffi_python_boltffi_last_error_message_fn)(FfiString *);
static boltffi_python_boltffi_last_error_message_fn boltffi_python_boltffi_last_error_message = NULL;
typedef void (*boltffi_python_boltffi_clear_last_error_fn)(void);
static boltffi_python_boltffi_clear_last_error_fn boltffi_python_boltffi_clear_last_error = NULL;
typedef void (*boltffi_python_boltffi_release_class_13ringstate_ffi11BatchEngine_fn)(uint64_t);
static boltffi_python_boltffi_release_class_13ringstate_ffi11BatchEngine_fn boltffi_python_boltffi_release_class_13ringstate_ffi11BatchEngine = NULL;
typedef uint64_t (*boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine5build_fn)(uint64_t);
static boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine5build_fn boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine5build = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine7compile_fn)(const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, uint64_t *);
static boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine7compile_fn boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine7compile = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4eval_fn)(uint64_t, const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4eval_fn boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4eval = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc_fn boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc_fn boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col_fn)(uint64_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col_fn boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine8time_col_fn)(uint64_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine8time_col_fn boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine8time_col = NULL;
typedef uint64_t (*boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4plan_fn)(uint64_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4plan_fn boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4plan = NULL;
typedef void (*boltffi_python_boltffi_release_class_13ringstate_ffi10LiveEngine_fn)(uint64_t);
static boltffi_python_boltffi_release_class_13ringstate_ffi10LiveEngine_fn boltffi_python_boltffi_release_class_13ringstate_ffi10LiveEngine = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine5build_fn)(uint64_t, uint64_t *);
static boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine5build_fn boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine5build = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine7compile_fn)(const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, uint64_t *);
static boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine7compile_fn boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine7compile = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine3put_fn)(uint64_t, const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine3put_fn boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine3put = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout_fn)(uint64_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout_fn boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire_fn)(uint64_t, const uint8_t *, uintptr_t, bool, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire_fn boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine6commit_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine6commit_fn boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine6commit = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at_fn)(uint64_t, int64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at_fn boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4step_fn)(uint64_t, const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4step_fn boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4step = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities_fn)(uint64_t, uint64_t *);
static boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities_fn boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5dumps_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5dumps_fn boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5dumps = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5loads_fn)(uint64_t, const uint8_t *, uintptr_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5loads_fn boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5loads = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc_fn boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc_fn boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col_fn)(uint64_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col_fn boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine8time_col_fn)(uint64_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine8time_col_fn boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine8time_col = NULL;
typedef uint64_t (*boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4plan_fn)(uint64_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4plan_fn boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4plan = NULL;
typedef void (*boltffi_python_boltffi_release_class_13ringstate_ffi4Plan_fn)(uint64_t);
static boltffi_python_boltffi_release_class_13ringstate_ffi4Plan_fn boltffi_python_boltffi_release_class_13ringstate_ffi4Plan = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc_fn boltffi_python_boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc_fn boltffi_python_boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi4Plan10entity_col_fn)(uint64_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi4Plan10entity_col_fn boltffi_python_boltffi_method_class_13ringstate_ffi4Plan10entity_col = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi4Plan8time_col_fn)(uint64_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi4Plan8time_col_fn boltffi_python_boltffi_method_class_13ringstate_ffi4Plan8time_col = NULL;
typedef bool (*boltffi_python_boltffi_method_class_13ringstate_ffi4Plan12is_streaming_fn)(uint64_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi4Plan12is_streaming_fn boltffi_python_boltffi_method_class_13ringstate_ffi4Plan12is_streaming = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi4Plan11verify_lean_fn)(uint64_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi4Plan11verify_lean_fn boltffi_python_boltffi_method_class_13ringstate_ffi4Plan11verify_lean = NULL;
typedef void (*boltffi_python_boltffi_release_class_13ringstate_ffi12StreamEngine_fn)(uint64_t);
static boltffi_python_boltffi_release_class_13ringstate_ffi12StreamEngine_fn boltffi_python_boltffi_release_class_13ringstate_ffi12StreamEngine = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine5build_fn)(uint64_t, uint64_t *);
static boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine5build_fn boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine5build = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine7compile_fn)(const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, uint64_t *);
static boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine7compile_fn boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine7compile = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4step_fn)(uint64_t, const uint8_t *, uintptr_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4step_fn boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4step = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc_fn boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc_fn boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col_fn)(uint64_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col_fn boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine8time_col_fn)(uint64_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine8time_col_fn boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine8time_col = NULL;
typedef uint64_t (*boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4plan_fn)(uint64_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4plan_fn boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4plan = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5dumps_fn)(uint64_t, FfiBuf_u8 *);
static boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5dumps_fn boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5dumps = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5loads_fn)(uint64_t, const uint8_t *, uintptr_t);
static boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5loads_fn boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5loads = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_function_13ringstate_ffi7compile_fn)(const uint8_t *, uintptr_t, const uint8_t *, uintptr_t, uint64_t *);
static boltffi_python_boltffi_function_13ringstate_ffi7compile_fn boltffi_python_boltffi_function_13ringstate_ffi7compile = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_function_13ringstate_ffi11lsp_analyze_fn)(const uint8_t *, uintptr_t);
static boltffi_python_boltffi_function_13ringstate_ffi11lsp_analyze_fn boltffi_python_boltffi_function_13ringstate_ffi11lsp_analyze = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_function_13ringstate_ffi12lsp_complete_fn)(const uint8_t *, uintptr_t, uint32_t);
static boltffi_python_boltffi_function_13ringstate_ffi12lsp_complete_fn boltffi_python_boltffi_function_13ringstate_ffi12lsp_complete = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_function_13ringstate_ffi9lsp_hover_fn)(const uint8_t *, uintptr_t, uint32_t);
static boltffi_python_boltffi_function_13ringstate_ffi9lsp_hover_fn boltffi_python_boltffi_function_13ringstate_ffi9lsp_hover = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_function_13ringstate_ffi18lsp_list_operators_fn)(void);
static boltffi_python_boltffi_function_13ringstate_ffi18lsp_list_operators_fn boltffi_python_boltffi_function_13ringstate_ffi18lsp_list_operators = NULL;
typedef FfiBuf_u8 (*boltffi_python_boltffi_function_13ringstate_ffi18lsp_signature_help_fn)(const uint8_t *, uintptr_t, uint32_t);
static boltffi_python_boltffi_function_13ringstate_ffi18lsp_signature_help_fn boltffi_python_boltffi_function_13ringstate_ffi18lsp_signature_help = NULL;

#ifdef _WIN32
static HMODULE boltffi_python_library_handle = NULL;
#else
static void *boltffi_python_library_handle = NULL;
#endif

static void boltffi_python_release_host_state(void);
static int boltffi_python_bind_host_state(void);

static void boltffi_python_clear_symbols(void) {
    boltffi_python_boltffi_free_string = NULL;
    boltffi_python_boltffi_free_buf = NULL;
    boltffi_python_boltffi_buf_into_string = NULL;
    boltffi_python_boltffi_buf_from_bytes = NULL;
    boltffi_python_boltffi_buf_with_len = NULL;
    boltffi_python_boltffi_callback_error = NULL;
    boltffi_python_boltffi_last_error_message = NULL;
    boltffi_python_boltffi_clear_last_error = NULL;
    boltffi_python_boltffi_release_class_13ringstate_ffi11BatchEngine = NULL;
    boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine5build = NULL;
    boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine7compile = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4eval = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine8time_col = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4plan = NULL;
    boltffi_python_boltffi_release_class_13ringstate_ffi10LiveEngine = NULL;
    boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine5build = NULL;
    boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine7compile = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine3put = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine6commit = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4step = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5dumps = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5loads = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine8time_col = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4plan = NULL;
    boltffi_python_boltffi_release_class_13ringstate_ffi4Plan = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan10entity_col = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan8time_col = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan12is_streaming = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan11verify_lean = NULL;
    boltffi_python_boltffi_release_class_13ringstate_ffi12StreamEngine = NULL;
    boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine5build = NULL;
    boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine7compile = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4step = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine8time_col = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4plan = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5dumps = NULL;
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5loads = NULL;
    boltffi_python_boltffi_function_13ringstate_ffi7compile = NULL;
    boltffi_python_boltffi_function_13ringstate_ffi11lsp_analyze = NULL;
    boltffi_python_boltffi_function_13ringstate_ffi12lsp_complete = NULL;
    boltffi_python_boltffi_function_13ringstate_ffi9lsp_hover = NULL;
    boltffi_python_boltffi_function_13ringstate_ffi18lsp_list_operators = NULL;
    boltffi_python_boltffi_function_13ringstate_ffi18lsp_signature_help = NULL;
}

static void boltffi_python_unload_library(void) {
    boltffi_python_clear_symbols();
    if (boltffi_python_library_handle == NULL) {
        return;
    }
#ifdef _WIN32
    FreeLibrary(boltffi_python_library_handle);
#else
    dlclose(boltffi_python_library_handle);
#endif
    boltffi_python_library_handle = NULL;
}

static int boltffi_python_load_library(PyObject *library_path) {
#ifdef _WIN32
    wchar_t *wide_library_path = NULL;
#else
    const char *utf8_library_path = NULL;
    const char *loader_error = NULL;
#endif
    if (!PyUnicode_Check(library_path)) {
        PyErr_SetString(PyExc_TypeError, "expected str library path");
        return 0;
    }
#ifdef _WIN32
    wide_library_path = PyUnicode_AsWideCharString(library_path, NULL);
    if (wide_library_path == NULL) {
        return 0;
    }
    boltffi_python_library_handle = LoadLibraryW(wide_library_path);
    PyMem_Free(wide_library_path);
    if (boltffi_python_library_handle == NULL) {
        PyErr_Format(PyExc_ImportError, "failed to load native library from %S", library_path);
        return 0;
    }
#else
    utf8_library_path = PyUnicode_AsUTF8(library_path);
    if (utf8_library_path == NULL) {
        return 0;
    }
    dlerror();
    boltffi_python_library_handle = dlopen(utf8_library_path, RTLD_NOW | RTLD_LOCAL);
    if (boltffi_python_library_handle == NULL) {
        loader_error = dlerror();
        if (loader_error == NULL) {
            PyErr_Format(PyExc_ImportError, "failed to load native library from %S", library_path);
        } else {
            PyErr_Format(PyExc_ImportError, "failed to load native library from %S: %s", library_path, loader_error);
        }
        return 0;
    }
#endif
    return 1;
}

static int boltffi_python_bind_symbols(void) {
#ifdef _WIN32
    boltffi_python_boltffi_free_string = (boltffi_python_boltffi_free_string_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_free_string");
#else
    boltffi_python_boltffi_free_string = (boltffi_python_boltffi_free_string_fn)dlsym(boltffi_python_library_handle, "boltffi_free_string");
#endif
    if (boltffi_python_boltffi_free_string == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_free_string");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_free_buf = (boltffi_python_boltffi_free_buf_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_free_buf");
#else
    boltffi_python_boltffi_free_buf = (boltffi_python_boltffi_free_buf_fn)dlsym(boltffi_python_library_handle, "boltffi_free_buf");
#endif
    if (boltffi_python_boltffi_free_buf == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_free_buf");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_buf_into_string = (boltffi_python_boltffi_buf_into_string_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_buf_into_string");
#else
    boltffi_python_boltffi_buf_into_string = (boltffi_python_boltffi_buf_into_string_fn)dlsym(boltffi_python_library_handle, "boltffi_buf_into_string");
#endif
    if (boltffi_python_boltffi_buf_into_string == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_buf_into_string");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_buf_from_bytes = (boltffi_python_boltffi_buf_from_bytes_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_buf_from_bytes");
#else
    boltffi_python_boltffi_buf_from_bytes = (boltffi_python_boltffi_buf_from_bytes_fn)dlsym(boltffi_python_library_handle, "boltffi_buf_from_bytes");
#endif
    if (boltffi_python_boltffi_buf_from_bytes == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_buf_from_bytes");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_buf_with_len = (boltffi_python_boltffi_buf_with_len_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_buf_with_len");
#else
    boltffi_python_boltffi_buf_with_len = (boltffi_python_boltffi_buf_with_len_fn)dlsym(boltffi_python_library_handle, "boltffi_buf_with_len");
#endif
    if (boltffi_python_boltffi_buf_with_len == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_buf_with_len");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_callback_error = (boltffi_python_boltffi_callback_error_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_callback_error");
#else
    boltffi_python_boltffi_callback_error = (boltffi_python_boltffi_callback_error_fn)dlsym(boltffi_python_library_handle, "boltffi_callback_error");
#endif
    if (boltffi_python_boltffi_callback_error == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_callback_error");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_last_error_message = (boltffi_python_boltffi_last_error_message_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_last_error_message");
#else
    boltffi_python_boltffi_last_error_message = (boltffi_python_boltffi_last_error_message_fn)dlsym(boltffi_python_library_handle, "boltffi_last_error_message");
#endif
    if (boltffi_python_boltffi_last_error_message == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_last_error_message");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_clear_last_error = (boltffi_python_boltffi_clear_last_error_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_clear_last_error");
#else
    boltffi_python_boltffi_clear_last_error = (boltffi_python_boltffi_clear_last_error_fn)dlsym(boltffi_python_library_handle, "boltffi_clear_last_error");
#endif
    if (boltffi_python_boltffi_clear_last_error == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_clear_last_error");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_release_class_13ringstate_ffi11BatchEngine = (boltffi_python_boltffi_release_class_13ringstate_ffi11BatchEngine_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_release_class_13ringstate_ffi11BatchEngine");
#else
    boltffi_python_boltffi_release_class_13ringstate_ffi11BatchEngine = (boltffi_python_boltffi_release_class_13ringstate_ffi11BatchEngine_fn)dlsym(boltffi_python_library_handle, "boltffi_release_class_13ringstate_ffi11BatchEngine");
#endif
    if (boltffi_python_boltffi_release_class_13ringstate_ffi11BatchEngine == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_release_class_13ringstate_ffi11BatchEngine");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine5build = (boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine5build_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_init_class_13ringstate_ffi11BatchEngine5build");
#else
    boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine5build = (boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine5build_fn)dlsym(boltffi_python_library_handle, "boltffi_init_class_13ringstate_ffi11BatchEngine5build");
#endif
    if (boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine5build == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_init_class_13ringstate_ffi11BatchEngine5build");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine7compile = (boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine7compile_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_init_class_13ringstate_ffi11BatchEngine7compile");
#else
    boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine7compile = (boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine7compile_fn)dlsym(boltffi_python_library_handle, "boltffi_init_class_13ringstate_ffi11BatchEngine7compile");
#endif
    if (boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine7compile == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_init_class_13ringstate_ffi11BatchEngine7compile");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4eval = (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4eval_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi11BatchEngine4eval");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4eval = (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4eval_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi11BatchEngine4eval");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4eval == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi11BatchEngine4eval");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col = (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col = (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine8time_col = (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine8time_col_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi11BatchEngine8time_col");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine8time_col = (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine8time_col_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi11BatchEngine8time_col");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine8time_col == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi11BatchEngine8time_col");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4plan = (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4plan_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi11BatchEngine4plan");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4plan = (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4plan_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi11BatchEngine4plan");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4plan == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi11BatchEngine4plan");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_release_class_13ringstate_ffi10LiveEngine = (boltffi_python_boltffi_release_class_13ringstate_ffi10LiveEngine_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_release_class_13ringstate_ffi10LiveEngine");
#else
    boltffi_python_boltffi_release_class_13ringstate_ffi10LiveEngine = (boltffi_python_boltffi_release_class_13ringstate_ffi10LiveEngine_fn)dlsym(boltffi_python_library_handle, "boltffi_release_class_13ringstate_ffi10LiveEngine");
#endif
    if (boltffi_python_boltffi_release_class_13ringstate_ffi10LiveEngine == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_release_class_13ringstate_ffi10LiveEngine");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine5build = (boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine5build_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_init_class_13ringstate_ffi10LiveEngine5build");
#else
    boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine5build = (boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine5build_fn)dlsym(boltffi_python_library_handle, "boltffi_init_class_13ringstate_ffi10LiveEngine5build");
#endif
    if (boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine5build == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_init_class_13ringstate_ffi10LiveEngine5build");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine7compile = (boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine7compile_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_init_class_13ringstate_ffi10LiveEngine7compile");
#else
    boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine7compile = (boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine7compile_fn)dlsym(boltffi_python_library_handle, "boltffi_init_class_13ringstate_ffi10LiveEngine7compile");
#endif
    if (boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine7compile == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_init_class_13ringstate_ffi10LiveEngine7compile");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine3put = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine3put_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine3put");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine3put = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine3put_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine3put");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine3put == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi10LiveEngine3put");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine6commit = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine6commit_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine6commit");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine6commit = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine6commit_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine6commit");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine6commit == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi10LiveEngine6commit");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4step = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4step_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine4step");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4step = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4step_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine4step");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4step == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi10LiveEngine4step");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5dumps = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5dumps_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine5dumps");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5dumps = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5dumps_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine5dumps");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5dumps == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi10LiveEngine5dumps");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5loads = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5loads_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine5loads");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5loads = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5loads_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine5loads");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5loads == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi10LiveEngine5loads");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine8time_col = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine8time_col_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine8time_col");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine8time_col = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine8time_col_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine8time_col");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine8time_col == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi10LiveEngine8time_col");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4plan = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4plan_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine4plan");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4plan = (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4plan_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi10LiveEngine4plan");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4plan == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi10LiveEngine4plan");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_release_class_13ringstate_ffi4Plan = (boltffi_python_boltffi_release_class_13ringstate_ffi4Plan_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_release_class_13ringstate_ffi4Plan");
#else
    boltffi_python_boltffi_release_class_13ringstate_ffi4Plan = (boltffi_python_boltffi_release_class_13ringstate_ffi4Plan_fn)dlsym(boltffi_python_library_handle, "boltffi_release_class_13ringstate_ffi4Plan");
#endif
    if (boltffi_python_boltffi_release_class_13ringstate_ffi4Plan == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_release_class_13ringstate_ffi4Plan");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan10entity_col = (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan10entity_col_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi4Plan10entity_col");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan10entity_col = (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan10entity_col_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi4Plan10entity_col");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan10entity_col == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi4Plan10entity_col");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan8time_col = (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan8time_col_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi4Plan8time_col");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan8time_col = (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan8time_col_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi4Plan8time_col");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan8time_col == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi4Plan8time_col");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan12is_streaming = (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan12is_streaming_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi4Plan12is_streaming");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan12is_streaming = (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan12is_streaming_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi4Plan12is_streaming");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan12is_streaming == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi4Plan12is_streaming");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan11verify_lean = (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan11verify_lean_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi4Plan11verify_lean");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi4Plan11verify_lean = (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan11verify_lean_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi4Plan11verify_lean");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan11verify_lean == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi4Plan11verify_lean");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_release_class_13ringstate_ffi12StreamEngine = (boltffi_python_boltffi_release_class_13ringstate_ffi12StreamEngine_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_release_class_13ringstate_ffi12StreamEngine");
#else
    boltffi_python_boltffi_release_class_13ringstate_ffi12StreamEngine = (boltffi_python_boltffi_release_class_13ringstate_ffi12StreamEngine_fn)dlsym(boltffi_python_library_handle, "boltffi_release_class_13ringstate_ffi12StreamEngine");
#endif
    if (boltffi_python_boltffi_release_class_13ringstate_ffi12StreamEngine == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_release_class_13ringstate_ffi12StreamEngine");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine5build = (boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine5build_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_init_class_13ringstate_ffi12StreamEngine5build");
#else
    boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine5build = (boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine5build_fn)dlsym(boltffi_python_library_handle, "boltffi_init_class_13ringstate_ffi12StreamEngine5build");
#endif
    if (boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine5build == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_init_class_13ringstate_ffi12StreamEngine5build");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine7compile = (boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine7compile_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_init_class_13ringstate_ffi12StreamEngine7compile");
#else
    boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine7compile = (boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine7compile_fn)dlsym(boltffi_python_library_handle, "boltffi_init_class_13ringstate_ffi12StreamEngine7compile");
#endif
    if (boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine7compile == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_init_class_13ringstate_ffi12StreamEngine7compile");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4step = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4step_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine4step");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4step = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4step_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine4step");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4step == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi12StreamEngine4step");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine8time_col = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine8time_col_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine8time_col");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine8time_col = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine8time_col_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine8time_col");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine8time_col == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi12StreamEngine8time_col");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4plan = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4plan_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine4plan");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4plan = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4plan_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine4plan");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4plan == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi12StreamEngine4plan");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5dumps = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5dumps_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine5dumps");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5dumps = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5dumps_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine5dumps");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5dumps == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi12StreamEngine5dumps");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5loads = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5loads_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine5loads");
#else
    boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5loads = (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5loads_fn)dlsym(boltffi_python_library_handle, "boltffi_method_class_13ringstate_ffi12StreamEngine5loads");
#endif
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5loads == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_method_class_13ringstate_ffi12StreamEngine5loads");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_function_13ringstate_ffi7compile = (boltffi_python_boltffi_function_13ringstate_ffi7compile_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_function_13ringstate_ffi7compile");
#else
    boltffi_python_boltffi_function_13ringstate_ffi7compile = (boltffi_python_boltffi_function_13ringstate_ffi7compile_fn)dlsym(boltffi_python_library_handle, "boltffi_function_13ringstate_ffi7compile");
#endif
    if (boltffi_python_boltffi_function_13ringstate_ffi7compile == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_function_13ringstate_ffi7compile");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_function_13ringstate_ffi11lsp_analyze = (boltffi_python_boltffi_function_13ringstate_ffi11lsp_analyze_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_function_13ringstate_ffi11lsp_analyze");
#else
    boltffi_python_boltffi_function_13ringstate_ffi11lsp_analyze = (boltffi_python_boltffi_function_13ringstate_ffi11lsp_analyze_fn)dlsym(boltffi_python_library_handle, "boltffi_function_13ringstate_ffi11lsp_analyze");
#endif
    if (boltffi_python_boltffi_function_13ringstate_ffi11lsp_analyze == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_function_13ringstate_ffi11lsp_analyze");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_function_13ringstate_ffi12lsp_complete = (boltffi_python_boltffi_function_13ringstate_ffi12lsp_complete_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_function_13ringstate_ffi12lsp_complete");
#else
    boltffi_python_boltffi_function_13ringstate_ffi12lsp_complete = (boltffi_python_boltffi_function_13ringstate_ffi12lsp_complete_fn)dlsym(boltffi_python_library_handle, "boltffi_function_13ringstate_ffi12lsp_complete");
#endif
    if (boltffi_python_boltffi_function_13ringstate_ffi12lsp_complete == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_function_13ringstate_ffi12lsp_complete");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_function_13ringstate_ffi9lsp_hover = (boltffi_python_boltffi_function_13ringstate_ffi9lsp_hover_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_function_13ringstate_ffi9lsp_hover");
#else
    boltffi_python_boltffi_function_13ringstate_ffi9lsp_hover = (boltffi_python_boltffi_function_13ringstate_ffi9lsp_hover_fn)dlsym(boltffi_python_library_handle, "boltffi_function_13ringstate_ffi9lsp_hover");
#endif
    if (boltffi_python_boltffi_function_13ringstate_ffi9lsp_hover == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_function_13ringstate_ffi9lsp_hover");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_function_13ringstate_ffi18lsp_list_operators = (boltffi_python_boltffi_function_13ringstate_ffi18lsp_list_operators_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_function_13ringstate_ffi18lsp_list_operators");
#else
    boltffi_python_boltffi_function_13ringstate_ffi18lsp_list_operators = (boltffi_python_boltffi_function_13ringstate_ffi18lsp_list_operators_fn)dlsym(boltffi_python_library_handle, "boltffi_function_13ringstate_ffi18lsp_list_operators");
#endif
    if (boltffi_python_boltffi_function_13ringstate_ffi18lsp_list_operators == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_function_13ringstate_ffi18lsp_list_operators");
        return 0;
    }
#ifdef _WIN32
    boltffi_python_boltffi_function_13ringstate_ffi18lsp_signature_help = (boltffi_python_boltffi_function_13ringstate_ffi18lsp_signature_help_fn)GetProcAddress(boltffi_python_library_handle, "boltffi_function_13ringstate_ffi18lsp_signature_help");
#else
    boltffi_python_boltffi_function_13ringstate_ffi18lsp_signature_help = (boltffi_python_boltffi_function_13ringstate_ffi18lsp_signature_help_fn)dlsym(boltffi_python_library_handle, "boltffi_function_13ringstate_ffi18lsp_signature_help");
#endif
    if (boltffi_python_boltffi_function_13ringstate_ffi18lsp_signature_help == NULL) {
        boltffi_python_unload_library();
        PyErr_SetString(PyExc_ImportError, "failed to resolve native symbol " "boltffi_function_13ringstate_ffi18lsp_signature_help");
        return 0;
    }
    return 1;
}

static PyObject *boltffi_python_initialize_loader(PyObject *self, PyObject *library_path) {
    (void)self;
    if (boltffi_python_library_handle != NULL) {
        Py_RETURN_NONE;
    }
    if (!boltffi_python_load_library(library_path)) {
        return NULL;
    }
    if (!boltffi_python_bind_symbols()) {
        return NULL;
    }
    if (!boltffi_python_bind_host_state()) {
        return NULL;
    }
    Py_RETURN_NONE;
}

static void boltffi_python_free_module(void *module) {
    (void)module;
    boltffi_python_release_host_state();
    boltffi_python_unload_library();
}static FfiBuf_u8 boltffi_python_callback_error(void) {
    PyObject *exception_type = NULL;
    PyObject *exception = NULL;
    PyObject *traceback = NULL;
    PyErr_Fetch(&exception_type, &exception, &traceback);
    PyErr_NormalizeException(&exception_type, &exception, &traceback);
    PyObject *message = exception != NULL ? PyObject_Str(exception) : NULL;
    Py_ssize_t length = 0;
    const char *bytes = message != NULL ? PyUnicode_AsUTF8AndSize(message, &length) : NULL;
    FfiBuf_u8 error = boltffi_python_boltffi_callback_error((const uint8_t *)bytes, (uintptr_t)length);
    Py_XDECREF(message);
    Py_XDECREF(exception_type);
    Py_XDECREF(exception);
    Py_XDECREF(traceback);
    PyErr_Clear();
    return error;
}



static void boltffi_python_write_u16_le(uint8_t *buffer, uint16_t value) {
    buffer[0] = (uint8_t)(value & 0xffu);
    buffer[1] = (uint8_t)((value >> 8) & 0xffu);
}

static void boltffi_python_write_u32_le(uint8_t *buffer, uint32_t value) {
    buffer[0] = (uint8_t)(value & 0xffu);
    buffer[1] = (uint8_t)((value >> 8) & 0xffu);
    buffer[2] = (uint8_t)((value >> 16) & 0xffu);
    buffer[3] = (uint8_t)((value >> 24) & 0xffu);
}

static void boltffi_python_write_u64_le(uint8_t *buffer, uint64_t value) {
    buffer[0] = (uint8_t)(value & 0xffu);
    buffer[1] = (uint8_t)((value >> 8) & 0xffu);
    buffer[2] = (uint8_t)((value >> 16) & 0xffu);
    buffer[3] = (uint8_t)((value >> 24) & 0xffu);
    buffer[4] = (uint8_t)((value >> 32) & 0xffu);
    buffer[5] = (uint8_t)((value >> 40) & 0xffu);
    buffer[6] = (uint8_t)((value >> 48) & 0xffu);
    buffer[7] = (uint8_t)((value >> 56) & 0xffu);
}

static int boltffi_python_wire_fixed(const uint8_t *payload, Py_ssize_t payload_len, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = PyBytes_FromStringAndSize((const char *)payload, payload_len);
    if (wire == NULL) {
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)payload_len;
    return 1;
}

static int boltffi_python_wire_payload(const uint8_t *payload, Py_ssize_t payload_len, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    if (payload_len < 0 || (uint64_t)payload_len > UINT32_MAX || payload_len > PY_SSIZE_T_MAX - 4) {
        PyErr_SetString(PyExc_OverflowError, "payload is too large");
        return 0;
    }
    Py_ssize_t wire_len = payload_len + 4;
    PyObject *wire = PyBytes_FromStringAndSize(NULL, wire_len);
    if (wire == NULL) {
        return 0;
    }
    uint8_t *bytes = (uint8_t *)PyBytes_AS_STRING(wire);
    boltffi_python_write_u32_le(bytes, (uint32_t)payload_len);
    if (payload_len > 0) {
        memcpy(bytes + 4, payload, (size_t)payload_len);
    }
    *out_wire = wire;
    *out_ptr = bytes;
    *out_len = (uintptr_t)wire_len;
    return 1;
}


static int boltffi_python_wire_string(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    Py_ssize_t len = 0;
    const char *utf8 = PyUnicode_AsUTF8AndSize(value, &len);
    if (utf8 == NULL) {
        return 0;
    }
    return boltffi_python_wire_payload((const uint8_t *)utf8, len, out_wire, out_ptr, out_len);
}


static int boltffi_python_wire_bytes(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    Py_buffer view;
    if (PyObject_GetBuffer(value, &view, PyBUF_CONTIG_RO) < 0) {
        return 0;
    }
    int ok = boltffi_python_wire_payload((const uint8_t *)view.buf, view.len, out_wire, out_ptr, out_len);
    PyBuffer_Release(&view);
    return ok;
}


static int boltffi_python_wire_raw(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    Py_buffer view;
    if (PyObject_GetBuffer(value, &view, PyBUF_CONTIG_RO) < 0) {
        return 0;
    }
    int ok = boltffi_python_wire_fixed((const uint8_t *)view.buf, view.len, out_wire, out_ptr, out_len);
    PyBuffer_Release(&view);
    return ok;
}


static PyObject *boltffi_python_wire_codecs = NULL;

static int boltffi_python_validate_codec_bytes(const uint8_t *ptr, uintptr_t len) {
    if (ptr == NULL && len != 0) {
        PyErr_SetString(PyExc_RuntimeError, "native callback argument contains an invalid buffer");
        return 0;
    }
    if (len > PY_SSIZE_T_MAX) {
        PyErr_SetString(PyExc_OverflowError, "native callback argument is too large");
        return 0;
    }
    return 1;
}

static PyObject *boltffi_python_register_wire_codec(PyObject *self, PyObject *args) {
    const char *key = NULL;
    PyObject *callable = NULL;
    (void)self;
    if (!PyArg_ParseTuple(args, "sO", &key, &callable)) {
        return NULL;
    }
    if (!PyCallable_Check(callable)) {
        PyErr_SetString(PyExc_TypeError, "wire codec must be callable");
        return NULL;
    }
    if (boltffi_python_wire_codecs == NULL) {
        boltffi_python_wire_codecs = PyDict_New();
        if (boltffi_python_wire_codecs == NULL) {
            return NULL;
        }
    }
    if (PyDict_SetItemString(boltffi_python_wire_codecs, key, callable) < 0) {
        return NULL;
    }
    Py_RETURN_NONE;
}

static PyObject *boltffi_python_wire_codec(const char *key) {
    PyObject *callable = NULL;
    if (boltffi_python_wire_codecs == NULL) {
        PyErr_SetString(PyExc_RuntimeError, "wire codec registry is not initialized");
        return NULL;
    }
    callable = PyDict_GetItemString(boltffi_python_wire_codecs, key);
    if (callable == NULL) {
        PyErr_Format(PyExc_RuntimeError, "wire codec %s is not registered", key);
        return NULL;
    }
    return callable;
}

static PyObject *boltffi_python_decode_wire_codec(const char *key, const uint8_t *ptr, uintptr_t len) {
    PyObject *callable = NULL;
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_codec_bytes(ptr, len)) {
        return NULL;
    }
    callable = boltffi_python_wire_codec(key);
    if (callable == NULL) {
        return NULL;
    }
    wire = PyBytes_FromStringAndSize((const char *)ptr, (Py_ssize_t)len);
    if (wire == NULL) {
        return NULL;
    }
    result = PyObject_CallOneArg(callable, wire);
    Py_DECREF(wire);
    return result;
}

static int boltffi_python_encode_wire_codec(const char *key, PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *callable = boltffi_python_wire_codec(key);
    PyObject *wire = NULL;
    if (callable == NULL) {
        return 0;
    }
    wire = PyObject_CallOneArg(callable, value);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "wire codec must return bytes");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}


static PyObject *boltffi_python_decode_read_34a7cde8603a4160(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_34a7cde8603a4160", ptr, len);
}

static PyObject *boltffi_python_decode_read_0de21504f16dc720(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_0de21504f16dc720", ptr, len);
}

static PyObject *boltffi_python_decode_read_89cd31291d2aefa4(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_89cd31291d2aefa4", ptr, len);
}

static PyObject *boltffi_python_decode_read_10f089c0d25967f7(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_10f089c0d25967f7", ptr, len);
}

static PyObject *boltffi_python_decode_read_d4a279f0b66ffdf1(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_d4a279f0b66ffdf1", ptr, len);
}

static PyObject *boltffi_python_decode_read_8d2d829a1f45e1bf(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_8d2d829a1f45e1bf", ptr, len);
}

static PyObject *boltffi_python_decode_read_ed32d691c910252e(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_ed32d691c910252e", ptr, len);
}

static PyObject *boltffi_python_decode_read_f0e08dd9d4fa9daa(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_f0e08dd9d4fa9daa", ptr, len);
}

static PyObject *boltffi_python_decode_read_4d382a8972da689d(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_4d382a8972da689d", ptr, len);
}

static PyObject *boltffi_python_decode_read_d0fb31b025edeed5(const uint8_t *ptr, uintptr_t len) {
    return boltffi_python_decode_wire_codec("read_d0fb31b025edeed5", ptr, len);
}


static int boltffi_python_encode_write_7cf4c304d4c7a5ce(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_7cf4c304d4c7a5ce", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_f5eec98f979feeb7(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_f5eec98f979feeb7", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_6864fe2eb04c3198(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_6864fe2eb04c3198", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_4184e9807b62824a(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_4184e9807b62824a", value, out_wire, out_ptr, out_len);
}

static int boltffi_python_encode_write_af047352c661dda4(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    return boltffi_python_encode_wire_codec("write_af047352c661dda4", value, out_wire, out_ptr, out_len);
}



static uint16_t boltffi_python_read_u16_le(const uint8_t *buffer) {
    return ((uint16_t)buffer[0])
        | ((uint16_t)buffer[1] << 8);
}

static uint32_t boltffi_python_read_u32_le(const uint8_t *buffer) {
    return ((uint32_t)buffer[0])
        | ((uint32_t)buffer[1] << 8)
        | ((uint32_t)buffer[2] << 16)
        | ((uint32_t)buffer[3] << 24);
}

static uint64_t boltffi_python_read_u64_le(const uint8_t *buffer) {
    return ((uint64_t)buffer[0])
        | ((uint64_t)buffer[1] << 8)
        | ((uint64_t)buffer[2] << 16)
        | ((uint64_t)buffer[3] << 24)
        | ((uint64_t)buffer[4] << 32)
        | ((uint64_t)buffer[5] << 40)
        | ((uint64_t)buffer[6] << 48)
        | ((uint64_t)buffer[7] << 56);
}

typedef struct {
    const uint8_t *ptr;
    uintptr_t len;
    uintptr_t offset;
} boltffi_python_wire_reader;

typedef struct {
    uint8_t *ptr;
    uintptr_t len;
    uintptr_t offset;
} boltffi_python_wire_writer;

static int boltffi_python_wire_add(uintptr_t *size, uintptr_t amount) {
    if (amount > (uintptr_t)PY_SSIZE_T_MAX - *size) {
        PyErr_SetString(PyExc_OverflowError, "wire payload is too large");
        return 0;
    }
    *size += amount;
    return 1;
}

static int boltffi_python_wire_reader_read(boltffi_python_wire_reader *reader, uintptr_t count, const uint8_t **out) {
    if (count > reader->len - reader->offset) {
        PyErr_SetString(PyExc_ValueError, "truncated BoltFFI wire bytes");
        return 0;
    }
    *out = reader->ptr + reader->offset;
    reader->offset += count;
    return 1;
}

static int boltffi_python_wire_reader_u8(boltffi_python_wire_reader *reader, uint8_t *out) {
    const uint8_t *bytes = NULL;
    if (!boltffi_python_wire_reader_read(reader, 1, &bytes)) {
        return 0;
    }
    *out = bytes[0];
    return 1;
}

static int boltffi_python_wire_reader_u16(boltffi_python_wire_reader *reader, uint16_t *out) {
    const uint8_t *bytes = NULL;
    if (!boltffi_python_wire_reader_read(reader, 2, &bytes)) {
        return 0;
    }
    *out = boltffi_python_read_u16_le(bytes);
    return 1;
}

static int boltffi_python_wire_reader_u32(boltffi_python_wire_reader *reader, uint32_t *out) {
    const uint8_t *bytes = NULL;
    if (!boltffi_python_wire_reader_read(reader, 4, &bytes)) {
        return 0;
    }
    *out = boltffi_python_read_u32_le(bytes);
    return 1;
}

static int boltffi_python_wire_reader_u64(boltffi_python_wire_reader *reader, uint64_t *out) {
    const uint8_t *bytes = NULL;
    if (!boltffi_python_wire_reader_read(reader, 8, &bytes)) {
        return 0;
    }
    *out = boltffi_python_read_u64_le(bytes);
    return 1;
}

static int boltffi_python_wire_writer_write(boltffi_python_wire_writer *writer, const uint8_t *payload, uintptr_t len) {
    if (len > writer->len - writer->offset) {
        PyErr_SetString(PyExc_RuntimeError, "wire writer overflow");
        return 0;
    }
    if (len != 0) {
        memcpy(writer->ptr + writer->offset, payload, (size_t)len);
    }
    writer->offset += len;
    return 1;
}

static int boltffi_python_wire_writer_u8(boltffi_python_wire_writer *writer, uint8_t value) {
    return boltffi_python_wire_writer_write(writer, &value, 1);
}

static int boltffi_python_wire_writer_u16(boltffi_python_wire_writer *writer, uint16_t value) {
    uint8_t bytes[2];
    boltffi_python_write_u16_le(bytes, value);
    return boltffi_python_wire_writer_write(writer, bytes, 2);
}

static int boltffi_python_wire_writer_u32(boltffi_python_wire_writer *writer, uint32_t value) {
    uint8_t bytes[4];
    boltffi_python_write_u32_le(bytes, value);
    return boltffi_python_wire_writer_write(writer, bytes, 4);
}

static int boltffi_python_wire_writer_u64(boltffi_python_wire_writer *writer, uint64_t value) {
    uint8_t bytes[8];
    boltffi_python_write_u64_le(bytes, value);
    return boltffi_python_wire_writer_write(writer, bytes, 8);
}

static int boltffi_python_validate_owned_memory(FfiBuf_u8 buffer) {
    if (buffer.ptr == NULL && buffer.len != 0) {
        PyErr_SetString(PyExc_RuntimeError, "native function returned invalid buffer");
        return 0;
    }
    if (buffer.len > PY_SSIZE_T_MAX) {
        PyErr_SetString(PyExc_OverflowError, "native buffer is too large");
        return 0;
    }
    return 1;
}

static int boltffi_python_validate_owned_buffer(FfiBuf_u8 buffer) {
    if (!boltffi_python_validate_owned_memory(buffer)) {
        return 0;
    }
    if (buffer.len < 4) {
        PyErr_SetString(PyExc_RuntimeError, "native function returned truncated wire buffer");
        return 0;
    }
    return 1;
}

static int boltffi_python_validate_owned_fixed_buffer(FfiBuf_u8 buffer, uintptr_t expected_len) {
    if (!boltffi_python_validate_owned_memory(buffer)) {
        return 0;
    }
    if (buffer.len != expected_len) {
        PyErr_SetString(PyExc_RuntimeError, "native function returned wrong fixed wire size");
        return 0;
    }
    return 1;
}

static void boltffi_python_release_owned_buffer(FfiBuf_u8 buffer) {
    boltffi_python_boltffi_free_buf(buffer);
}



static PyObject *boltffi_python_decode_owned_utf8(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_buffer(buffer)) {
        goto done;
    }
    uint32_t len = boltffi_python_read_u32_le(buffer.ptr);
    if ((uintptr_t)len > buffer.len - 4) {
        PyErr_SetString(PyExc_RuntimeError, "native function returned truncated string buffer");
        goto done;
    }
    if (len > (uint32_t)PY_SSIZE_T_MAX) {
        PyErr_SetString(PyExc_OverflowError, "native string is too large");
        goto done;
    }
    result = PyUnicode_FromStringAndSize((const char *)(buffer.ptr + 4), (Py_ssize_t)len);
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_decode_owned_bytes(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_buffer(buffer)) {
        goto done;
    }
    uint32_t len = boltffi_python_read_u32_le(buffer.ptr);
    if ((uintptr_t)len > buffer.len - 4) {
        PyErr_SetString(PyExc_RuntimeError, "native function returned truncated bytes buffer");
        goto done;
    }
    if (len > (uint32_t)PY_SSIZE_T_MAX) {
        PyErr_SetString(PyExc_OverflowError, "native bytes are too large");
        goto done;
    }
    result = PyBytes_FromStringAndSize((const char *)(buffer.ptr + 4), (Py_ssize_t)len);
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_decode_owned_raw_wire(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    result = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}



static int boltffi_python_validate_registered_type_object(PyObject *type_object, const char *type_name) {
    if (!PyType_Check(type_object)) {
        PyErr_Format(PyExc_TypeError, "expected type for %s", type_name);
        return 0;
    }
    return 1;
}

static int boltffi_python_store_registered_type(PyObject **type_slot, PyObject *type_object, const char *type_name) {
    if (!boltffi_python_validate_registered_type_object(type_object, type_name)) {
        return 0;
    }
    Py_INCREF(type_object);
    Py_XDECREF(*type_slot);
    *type_slot = type_object;
    return 1;
}

static int boltffi_python_expect_registered_type(PyObject *type_object, const char *type_name) {
    if (type_object != NULL) {
        return 1;
    }
    PyErr_Format(PyExc_ImportError, "native type %s is not registered", type_name);
    return 0;
}

static int boltffi_python_expect_type_instance(PyObject *value, PyObject *type_object, const char *type_name) {
    int is_instance = 0;
    if (!boltffi_python_expect_registered_type(type_object, type_name)) {
        return 0;
    }
    is_instance = PyObject_IsInstance(value, type_object);
    if (is_instance < 0) {
        return 0;
    }
    if (is_instance == 0) {
        PyErr_Format(PyExc_TypeError, "expected %s", type_name);
        return 0;
    }
    return 1;
}

static PyObject *boltffi_python_get_record_field(PyObject *value, const char *record_name, const char *field_name) {
    PyObject *field_value = PyObject_GetAttrString(value, field_name);
    if (field_value == NULL && PyErr_ExceptionMatches(PyExc_AttributeError)) {
        PyErr_Clear();
        PyErr_Format(PyExc_TypeError, "%s is missing field %s", record_name, field_name);
    }
    return field_value;
}

static PyObject *boltffi_python_box_registered_record(PyObject *type_object, PyObject *constructor_args, const char *record_name) {
    PyObject *record_value = NULL;
    if (constructor_args == NULL) {
        return NULL;
    }
    if (!boltffi_python_expect_registered_type(type_object, record_name)) {
        Py_DECREF(constructor_args);
        return NULL;
    }
    record_value = PyObject_CallObject(type_object, constructor_args);
    Py_DECREF(constructor_args);
    return record_value;
}


typedef PyObject *(*boltffi_python_load_c_style_enum_member_fn)(PyObject *, Py_ssize_t);

typedef struct boltffi_python_c_style_enum_registration {
    PyObject *type_object;
    Py_ssize_t member_count;
    PyObject **members_by_wire_tag;
} boltffi_python_c_style_enum_registration;

static void boltffi_python_release_registered_enum_members(PyObject **members_by_wire_tag, Py_ssize_t member_count) {
    Py_ssize_t member_index = 0;
    for (member_index = 0; member_index < member_count; member_index += 1) {
        Py_XDECREF(members_by_wire_tag[member_index]);
        members_by_wire_tag[member_index] = NULL;
    }
}

static void boltffi_python_clear_c_style_enum_registration(
    boltffi_python_c_style_enum_registration *registration
) {
    Py_XDECREF(registration->type_object);
    registration->type_object = NULL;
    boltffi_python_release_registered_enum_members(
        registration->members_by_wire_tag,
        registration->member_count
    );
}

static PyObject *boltffi_python_load_c_style_enum_member(
    PyObject *type_object,
    const char *enum_name,
    const char *member_name,
    PyObject *native_value
) {
    PyObject *named_member = NULL;
    PyObject *resolved_member = NULL;
    if (native_value == NULL) {
        return NULL;
    }
    named_member = PyObject_GetAttrString(type_object, member_name);
    if (named_member == NULL) {
        return NULL;
    }
    resolved_member = PyObject_CallOneArg(type_object, native_value);
    if (resolved_member == NULL) {
        Py_DECREF(named_member);
        return NULL;
    }
    if (named_member != resolved_member) {
        PyErr_Format(PyExc_ValueError, "native enum %s member %s has the wrong value", enum_name, member_name);
        Py_DECREF(named_member);
        Py_DECREF(resolved_member);
        return NULL;
    }
    Py_DECREF(resolved_member);
    return named_member;
}

static int boltffi_python_store_c_style_enum_registration(
    boltffi_python_c_style_enum_registration *registration,
    PyObject *type_object,
    const char *enum_name,
    boltffi_python_load_c_style_enum_member_fn load_member
) {
    PyObject **loaded_members = NULL;
    Py_ssize_t member_index = 0;
    if (!boltffi_python_validate_registered_type_object(type_object, enum_name)) {
        return 0;
    }
    loaded_members = PyMem_Calloc((size_t)registration->member_count, sizeof(PyObject *));
    if (loaded_members == NULL) {
        PyErr_NoMemory();
        return 0;
    }
    for (member_index = 0; member_index < registration->member_count; member_index += 1) {
        loaded_members[member_index] = load_member(type_object, member_index);
        if (loaded_members[member_index] == NULL) {
            boltffi_python_release_registered_enum_members(loaded_members, registration->member_count);
            PyMem_Free(loaded_members);
            return 0;
        }
    }
    boltffi_python_clear_c_style_enum_registration(registration);
    if (!boltffi_python_store_registered_type(&registration->type_object, type_object, enum_name)) {
        boltffi_python_release_registered_enum_members(loaded_members, registration->member_count);
        PyMem_Free(loaded_members);
        return 0;
    }
    for (member_index = 0; member_index < registration->member_count; member_index += 1) {
        registration->members_by_wire_tag[member_index] = loaded_members[member_index];
    }
    PyMem_Free(loaded_members);
    return 1;
}

static int boltffi_python_expect_enum_instance(
    PyObject *value,
    const boltffi_python_c_style_enum_registration *registration,
    const char *enum_name
) {
    return boltffi_python_expect_type_instance(value, registration->type_object, enum_name);
}

static PyObject *boltffi_python_box_registered_enum_member(
    const boltffi_python_c_style_enum_registration *registration,
    Py_ssize_t member_index,
    const char *enum_name
) {
    PyObject *member = NULL;
    if (!boltffi_python_expect_registered_type(registration->type_object, enum_name)) {
        return NULL;
    }
    if (member_index < 0 || member_index >= registration->member_count) {
        PyErr_SetString(PyExc_RuntimeError, "native enum member index is invalid");
        return NULL;
    }
    if (registration->members_by_wire_tag[member_index] == NULL) {
        PyErr_Format(PyExc_ImportError, "native enum %s member cache is not initialized", enum_name);
        return NULL;
    }
    member = registration->members_by_wire_tag[member_index];
    Py_INCREF(member);
    return member;
}



static int boltffi_python_parse_bool(PyObject *value, bool *out) {
    if (!PyBool_Check(value)) {
        PyErr_SetString(PyExc_TypeError, "expected bool");
        return 0;
    }
    *out = value == Py_True;
    return 1;
}

static PyObject *boltffi_python_box_bool(bool value) {
    return PyBool_FromLong(value ? 1 : 0);
}




















static int boltffi_python_parse_i32(PyObject *value, int32_t *out) {
    long long parsed = PyLong_AsLongLong(value);
    if (parsed == -1 && PyErr_Occurred()) {
        return 0;
    }
    if (parsed < INT32_MIN || parsed > INT32_MAX) {
        PyErr_SetString(PyExc_OverflowError, "expected i32");
        return 0;
    }
    *out = (int32_t)parsed;
    return 1;
}

static PyObject *boltffi_python_box_i32(int32_t value) {
    return PyLong_FromLong((long)value);
}
















static int boltffi_python_parse_u32(PyObject *value, uint32_t *out) {
    unsigned long long parsed = PyLong_AsUnsignedLongLong(value);
    if (parsed == (unsigned long long)-1 && PyErr_Occurred()) {
        return 0;
    }
    if (parsed > UINT32_MAX) {
        PyErr_SetString(PyExc_OverflowError, "expected u32");
        return 0;
    }
    *out = (uint32_t)parsed;
    return 1;
}

static PyObject *boltffi_python_box_u32(uint32_t value) {
    return PyLong_FromUnsignedLong((unsigned long)value);
}
















static int boltffi_python_parse_i64(PyObject *value, int64_t *out) {
    long long parsed = PyLong_AsLongLong(value);
    if (parsed == -1 && PyErr_Occurred()) {
        return 0;
    }
    *out = (int64_t)parsed;
    return 1;
}

static PyObject *boltffi_python_box_i64(int64_t value) {
    return PyLong_FromLongLong((long long)value);
}
















static int boltffi_python_parse_u64(PyObject *value, uint64_t *out) {
    unsigned long long parsed = PyLong_AsUnsignedLongLong(value);
    if (parsed == (unsigned long long)-1 && PyErr_Occurred()) {
        return 0;
    }
    *out = (uint64_t)parsed;
    return 1;
}

static PyObject *boltffi_python_box_u64(uint64_t value) {
    return PyLong_FromUnsignedLongLong((unsigned long long)value);
}











static PyObject *boltffi_python_compile_options_type = NULL;

static PyObject *boltffi_python_wrapper_register_compile_options(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_compile_options() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_compile_options_type, args[0], "CompileOptions")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_compile_options(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_compile_options_type, "CompileOptions")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "CompileOptions._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "CompileOptions wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_compile_options(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_compile_options_type, "CompileOptions")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_compile_options_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_ffi_const_entry_type = NULL;

static PyObject *boltffi_python_wrapper_register_ffi_const_entry(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_ffi_const_entry() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_ffi_const_entry_type, args[0], "FfiConstEntry")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_ffi_const_entry(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_ffi_const_entry_type, "FfiConstEntry")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "FfiConstEntry._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "FfiConstEntry wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_ffi_const_entry(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_ffi_const_entry_type, "FfiConstEntry")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_ffi_const_entry_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_ffi_error_type = NULL;

static PyObject *boltffi_python_wrapper_register_ffi_error(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_ffi_error() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_ffi_error_type, args[0], "FfiError")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_ffi_error(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    uint8_t *bytes = NULL;
    uintptr_t wire_len = 0;
    boltffi_python_wire_writer writer = {0};
    int ok = 0;
    PyObject *message_value = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_ffi_error_type, "FfiError")) {
        goto done;
    }
    message_value = boltffi_python_get_record_field(value, "FfiError", "message");
    if (message_value == NULL) {
        goto done;
    }
    {
        PyObject *field_value = message_value;
        Py_ssize_t utf8_len = 0;
        if (PyUnicode_AsUTF8AndSize(field_value, &utf8_len) == NULL) {
            goto done;
        }
        if (utf8_len > UINT32_MAX) {
            PyErr_SetString(PyExc_OverflowError, "string field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4 + (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    wire = PyBytes_FromStringAndSize(NULL, (Py_ssize_t)wire_len);
    if (wire == NULL) {
        goto done;
    }
    bytes = (uint8_t *)PyBytes_AS_STRING(wire);
    writer.ptr = bytes;
    writer.len = wire_len;
    writer.offset = 0;
    {
        PyObject *field_value = message_value;
        Py_ssize_t utf8_len = 0;
        const char *utf8 = PyUnicode_AsUTF8AndSize(field_value, &utf8_len);
        if (utf8 == NULL) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)utf8_len)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_write(&writer, (const uint8_t *)utf8, (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    if (writer.offset != writer.len) {
        PyErr_SetString(PyExc_RuntimeError, "wire writer produced wrong byte count");
        goto done;
    }
    *out_wire = wire;
    *out_ptr = bytes;
    *out_len = wire_len;
    wire = NULL;
    ok = 1;
done:
    Py_XDECREF(wire);
    Py_XDECREF(message_value);
    return ok;
}

static PyObject *boltffi_python_decode_owned_ffi_error_read(boltffi_python_wire_reader *reader) {
    PyObject *result = NULL;
    PyObject *values[1] = {0};
    {
        uint32_t len = 0;
        const uint8_t *bytes = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &len)) {
            goto done;
        }
        if (!boltffi_python_wire_reader_read(reader, len, &bytes)) {
            goto done;
        }
        values[0] = PyUnicode_FromStringAndSize((const char *)bytes, (Py_ssize_t)len);
        if (values[0] == NULL) {
            goto done;
        }
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_ffi_error_type, "FfiError")) {
        goto done;
    }
    result = PyObject_Vectorcall(boltffi_python_ffi_error_type, values, 1, NULL);
done:
    Py_XDECREF(values[0]);
    return result;
}

static PyObject *boltffi_python_decode_owned_ffi_error(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    boltffi_python_wire_reader reader = {0};
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    reader.ptr = buffer.ptr;
    reader.len = buffer.len;
    reader.offset = 0;
    result = boltffi_python_decode_owned_ffi_error_read(&reader);
    if (result != NULL && reader.offset != reader.len) {
        Py_CLEAR(result);
        PyErr_SetString(PyExc_ValueError, "trailing BoltFFI wire bytes");
    }
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_ffi_lean_verification_type = NULL;

static PyObject *boltffi_python_wrapper_register_ffi_lean_verification(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_ffi_lean_verification() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_ffi_lean_verification_type, args[0], "FfiLeanVerification")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_ffi_lean_verification(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    uint8_t *bytes = NULL;
    uintptr_t wire_len = 0;
    boltffi_python_wire_writer writer = {0};
    int ok = 0;
    PyObject *passed_value = NULL;
    PyObject *issues_value = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_ffi_lean_verification_type, "FfiLeanVerification")) {
        goto done;
    }
    passed_value = boltffi_python_get_record_field(value, "FfiLeanVerification", "passed");
    if (passed_value == NULL) {
        goto done;
    }
    issues_value = boltffi_python_get_record_field(value, "FfiLeanVerification", "issues");
    if (issues_value == NULL) {
        goto done;
    }
    {
        PyObject *field_value = passed_value;
        if (!boltffi_python_wire_add(&wire_len, 1)) {
            goto done;
        }
    }
    {
        PyObject *field_value = issues_value;
        PyObject *sequence = PySequence_Fast(field_value, "expected sequence");
        Py_ssize_t item_count = 0;
        Py_ssize_t index = 0;
        if (sequence == NULL) {
            goto done;
        }
        item_count = PySequence_Fast_GET_SIZE(sequence);
        if (item_count > UINT32_MAX) {
            Py_DECREF(sequence);
            PyErr_SetString(PyExc_OverflowError, "sequence field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4)) {
            Py_DECREF(sequence);
            goto done;
        }
        for (index = 0; index < item_count; index += 1) {
            PyObject *item = PySequence_Fast_GET_ITEM(sequence, index);
            Py_ssize_t utf8_len = 0;
            if (PyUnicode_AsUTF8AndSize(item, &utf8_len) == NULL) {
                Py_DECREF(sequence);
                goto done;
            }
            if (utf8_len > UINT32_MAX) {
                Py_DECREF(sequence);
                PyErr_SetString(PyExc_OverflowError, "string item is too large");
                goto done;
            }
            if (!boltffi_python_wire_add(&wire_len, 4 + (uintptr_t)utf8_len)) {
                Py_DECREF(sequence);
                goto done;
            }
        }
        Py_DECREF(sequence);
    }
    wire = PyBytes_FromStringAndSize(NULL, (Py_ssize_t)wire_len);
    if (wire == NULL) {
        goto done;
    }
    bytes = (uint8_t *)PyBytes_AS_STRING(wire);
    writer.ptr = bytes;
    writer.len = wire_len;
    writer.offset = 0;
    {
        PyObject *field_value = passed_value;
        bool parsed = 0;
        if (!boltffi_python_parse_bool(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u8(&writer, parsed ? 1 : 0)) {
            goto done;
        }
    }
    {
        PyObject *field_value = issues_value;
        PyObject *sequence = PySequence_Fast(field_value, "expected sequence");
        Py_ssize_t item_count = 0;
        Py_ssize_t index = 0;
        if (sequence == NULL) {
            goto done;
        }
        item_count = PySequence_Fast_GET_SIZE(sequence);
        if (item_count > UINT32_MAX) {
            Py_DECREF(sequence);
            PyErr_SetString(PyExc_OverflowError, "sequence too large to encode");
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)item_count)) {
            Py_DECREF(sequence);
            goto done;
        }
        for (index = 0; index < item_count; index += 1) {
            PyObject *item = PySequence_Fast_GET_ITEM(sequence, index);
            Py_ssize_t utf8_len = 0;
            const char *utf8 = PyUnicode_AsUTF8AndSize(item, &utf8_len);
            if (utf8 == NULL) {
                Py_DECREF(sequence);
                goto done;
            }
            if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)utf8_len)) {
                Py_DECREF(sequence);
                goto done;
            }
            if (!boltffi_python_wire_writer_write(&writer, (const uint8_t *)utf8, (uintptr_t)utf8_len)) {
                Py_DECREF(sequence);
                goto done;
            }
        }
        Py_DECREF(sequence);
    }
    if (writer.offset != writer.len) {
        PyErr_SetString(PyExc_RuntimeError, "wire writer produced wrong byte count");
        goto done;
    }
    *out_wire = wire;
    *out_ptr = bytes;
    *out_len = wire_len;
    wire = NULL;
    ok = 1;
done:
    Py_XDECREF(wire);
    Py_XDECREF(passed_value);
    Py_XDECREF(issues_value);
    return ok;
}

static PyObject *boltffi_python_decode_owned_ffi_lean_verification_read(boltffi_python_wire_reader *reader) {
    PyObject *result = NULL;
    PyObject *values[2] = {0};
    {
        bool decoded = 0;
        uint8_t byte = 0;
        if (!boltffi_python_wire_reader_u8(reader, &byte)) {
            goto done;
        }
        if (byte > 1) {
            PyErr_SetString(PyExc_ValueError, "invalid BoltFFI bool");
            goto done;
        }
        decoded = byte == 1;
        values[0] = boltffi_python_box_bool(decoded);
        if (values[0] == NULL) {
            goto done;
        }
    }
    {
        uint32_t count = 0;
        Py_ssize_t index = 0;
        PyObject *item = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &count)) {
            goto done;
        }
        if (count > (uint32_t)PY_SSIZE_T_MAX) {
            PyErr_SetString(PyExc_OverflowError, "native sequence is too large");
            goto done;
        }
        values[1] = PyList_New((Py_ssize_t)count);
        if (values[1] == NULL) {
            goto done;
        }
        for (index = 0; index < (Py_ssize_t)count; index += 1) {
            uint32_t len = 0;
            const uint8_t *bytes = NULL;
            if (!boltffi_python_wire_reader_u32(reader, &len)) {
                goto done;
            }
            if (!boltffi_python_wire_reader_read(reader, len, &bytes)) {
                goto done;
            }
            item = PyUnicode_FromStringAndSize((const char *)bytes, (Py_ssize_t)len);
            if (item == NULL) {
                goto done;
            }
            PyList_SET_ITEM(values[1], index, item);
            item = NULL;
        }
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_ffi_lean_verification_type, "FfiLeanVerification")) {
        goto done;
    }
    result = PyObject_Vectorcall(boltffi_python_ffi_lean_verification_type, values, 2, NULL);
done:
    Py_XDECREF(values[0]);
    Py_XDECREF(values[1]);
    return result;
}

static PyObject *boltffi_python_decode_owned_ffi_lean_verification(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    boltffi_python_wire_reader reader = {0};
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    reader.ptr = buffer.ptr;
    reader.len = buffer.len;
    reader.offset = 0;
    result = boltffi_python_decode_owned_ffi_lean_verification_read(&reader);
    if (result != NULL && reader.offset != reader.len) {
        Py_CLEAR(result);
        PyErr_SetString(PyExc_ValueError, "trailing BoltFFI wire bytes");
    }
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_lsp_completion_item_type = NULL;

static PyObject *boltffi_python_wrapper_register_lsp_completion_item(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_lsp_completion_item() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_lsp_completion_item_type, args[0], "LspCompletionItem")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_lsp_completion_item(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    uint8_t *bytes = NULL;
    uintptr_t wire_len = 0;
    boltffi_python_wire_writer writer = {0};
    int ok = 0;
    PyObject *label_value = NULL;
    PyObject *kind_value = NULL;
    PyObject *detail_value = NULL;
    PyObject *documentation_value = NULL;
    PyObject *insert_text_value = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_lsp_completion_item_type, "LspCompletionItem")) {
        goto done;
    }
    label_value = boltffi_python_get_record_field(value, "LspCompletionItem", "label");
    if (label_value == NULL) {
        goto done;
    }
    kind_value = boltffi_python_get_record_field(value, "LspCompletionItem", "kind");
    if (kind_value == NULL) {
        goto done;
    }
    detail_value = boltffi_python_get_record_field(value, "LspCompletionItem", "detail");
    if (detail_value == NULL) {
        goto done;
    }
    documentation_value = boltffi_python_get_record_field(value, "LspCompletionItem", "documentation");
    if (documentation_value == NULL) {
        goto done;
    }
    insert_text_value = boltffi_python_get_record_field(value, "LspCompletionItem", "insert_text");
    if (insert_text_value == NULL) {
        goto done;
    }
    {
        PyObject *field_value = label_value;
        Py_ssize_t utf8_len = 0;
        if (PyUnicode_AsUTF8AndSize(field_value, &utf8_len) == NULL) {
            goto done;
        }
        if (utf8_len > UINT32_MAX) {
            PyErr_SetString(PyExc_OverflowError, "string field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4 + (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = kind_value;
        if (!boltffi_python_wire_add(&wire_len, 4)) {
            goto done;
        }
    }
    {
        PyObject *field_value = detail_value;
        Py_ssize_t utf8_len = 0;
        if (PyUnicode_AsUTF8AndSize(field_value, &utf8_len) == NULL) {
            goto done;
        }
        if (utf8_len > UINT32_MAX) {
            PyErr_SetString(PyExc_OverflowError, "string field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4 + (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = documentation_value;
        Py_ssize_t utf8_len = 0;
        if (PyUnicode_AsUTF8AndSize(field_value, &utf8_len) == NULL) {
            goto done;
        }
        if (utf8_len > UINT32_MAX) {
            PyErr_SetString(PyExc_OverflowError, "string field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4 + (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = insert_text_value;
        Py_ssize_t utf8_len = 0;
        if (PyUnicode_AsUTF8AndSize(field_value, &utf8_len) == NULL) {
            goto done;
        }
        if (utf8_len > UINT32_MAX) {
            PyErr_SetString(PyExc_OverflowError, "string field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4 + (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    wire = PyBytes_FromStringAndSize(NULL, (Py_ssize_t)wire_len);
    if (wire == NULL) {
        goto done;
    }
    bytes = (uint8_t *)PyBytes_AS_STRING(wire);
    writer.ptr = bytes;
    writer.len = wire_len;
    writer.offset = 0;
    {
        PyObject *field_value = label_value;
        Py_ssize_t utf8_len = 0;
        const char *utf8 = PyUnicode_AsUTF8AndSize(field_value, &utf8_len);
        if (utf8 == NULL) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)utf8_len)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_write(&writer, (const uint8_t *)utf8, (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = kind_value;
        uint32_t parsed = 0;
        if (!boltffi_python_parse_u32(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)parsed)) {
            goto done;
        }
    }
    {
        PyObject *field_value = detail_value;
        Py_ssize_t utf8_len = 0;
        const char *utf8 = PyUnicode_AsUTF8AndSize(field_value, &utf8_len);
        if (utf8 == NULL) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)utf8_len)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_write(&writer, (const uint8_t *)utf8, (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = documentation_value;
        Py_ssize_t utf8_len = 0;
        const char *utf8 = PyUnicode_AsUTF8AndSize(field_value, &utf8_len);
        if (utf8 == NULL) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)utf8_len)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_write(&writer, (const uint8_t *)utf8, (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = insert_text_value;
        Py_ssize_t utf8_len = 0;
        const char *utf8 = PyUnicode_AsUTF8AndSize(field_value, &utf8_len);
        if (utf8 == NULL) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)utf8_len)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_write(&writer, (const uint8_t *)utf8, (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    if (writer.offset != writer.len) {
        PyErr_SetString(PyExc_RuntimeError, "wire writer produced wrong byte count");
        goto done;
    }
    *out_wire = wire;
    *out_ptr = bytes;
    *out_len = wire_len;
    wire = NULL;
    ok = 1;
done:
    Py_XDECREF(wire);
    Py_XDECREF(label_value);
    Py_XDECREF(kind_value);
    Py_XDECREF(detail_value);
    Py_XDECREF(documentation_value);
    Py_XDECREF(insert_text_value);
    return ok;
}

static PyObject *boltffi_python_decode_owned_lsp_completion_item_read(boltffi_python_wire_reader *reader) {
    PyObject *result = NULL;
    PyObject *values[5] = {0};
    {
        uint32_t len = 0;
        const uint8_t *bytes = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &len)) {
            goto done;
        }
        if (!boltffi_python_wire_reader_read(reader, len, &bytes)) {
            goto done;
        }
        values[0] = PyUnicode_FromStringAndSize((const char *)bytes, (Py_ssize_t)len);
        if (values[0] == NULL) {
            goto done;
        }
    }
    {
        uint32_t decoded = 0;
        uint32_t bytes = 0;
        if (!boltffi_python_wire_reader_u32(reader, &bytes)) {
            goto done;
        }
        decoded = bytes;
        values[1] = boltffi_python_box_u32(decoded);
        if (values[1] == NULL) {
            goto done;
        }
    }
    {
        uint32_t len = 0;
        const uint8_t *bytes = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &len)) {
            goto done;
        }
        if (!boltffi_python_wire_reader_read(reader, len, &bytes)) {
            goto done;
        }
        values[2] = PyUnicode_FromStringAndSize((const char *)bytes, (Py_ssize_t)len);
        if (values[2] == NULL) {
            goto done;
        }
    }
    {
        uint32_t len = 0;
        const uint8_t *bytes = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &len)) {
            goto done;
        }
        if (!boltffi_python_wire_reader_read(reader, len, &bytes)) {
            goto done;
        }
        values[3] = PyUnicode_FromStringAndSize((const char *)bytes, (Py_ssize_t)len);
        if (values[3] == NULL) {
            goto done;
        }
    }
    {
        uint32_t len = 0;
        const uint8_t *bytes = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &len)) {
            goto done;
        }
        if (!boltffi_python_wire_reader_read(reader, len, &bytes)) {
            goto done;
        }
        values[4] = PyUnicode_FromStringAndSize((const char *)bytes, (Py_ssize_t)len);
        if (values[4] == NULL) {
            goto done;
        }
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_lsp_completion_item_type, "LspCompletionItem")) {
        goto done;
    }
    result = PyObject_Vectorcall(boltffi_python_lsp_completion_item_type, values, 5, NULL);
done:
    Py_XDECREF(values[0]);
    Py_XDECREF(values[1]);
    Py_XDECREF(values[2]);
    Py_XDECREF(values[3]);
    Py_XDECREF(values[4]);
    return result;
}

static PyObject *boltffi_python_decode_owned_lsp_completion_item(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    boltffi_python_wire_reader reader = {0};
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    reader.ptr = buffer.ptr;
    reader.len = buffer.len;
    reader.offset = 0;
    result = boltffi_python_decode_owned_lsp_completion_item_read(&reader);
    if (result != NULL && reader.offset != reader.len) {
        Py_CLEAR(result);
        PyErr_SetString(PyExc_ValueError, "trailing BoltFFI wire bytes");
    }
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_lsp_diagnostic_type = NULL;

static PyObject *boltffi_python_wrapper_register_lsp_diagnostic(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_lsp_diagnostic() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_lsp_diagnostic_type, args[0], "LspDiagnostic")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_lsp_diagnostic(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_lsp_diagnostic_type, "LspDiagnostic")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "LspDiagnostic._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "LspDiagnostic wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_lsp_diagnostic(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_lsp_diagnostic_type, "LspDiagnostic")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_lsp_diagnostic_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_lsp_hover_type = NULL;

static PyObject *boltffi_python_wrapper_register_lsp_hover(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_lsp_hover() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_lsp_hover_type, args[0], "LspHover")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_lsp_hover(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    uint8_t *bytes = NULL;
    uintptr_t wire_len = 0;
    boltffi_python_wire_writer writer = {0};
    int ok = 0;
    PyObject *contents_markdown_value = NULL;
    PyObject *start_byte_value = NULL;
    PyObject *end_byte_value = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_lsp_hover_type, "LspHover")) {
        goto done;
    }
    contents_markdown_value = boltffi_python_get_record_field(value, "LspHover", "contents_markdown");
    if (contents_markdown_value == NULL) {
        goto done;
    }
    start_byte_value = boltffi_python_get_record_field(value, "LspHover", "start_byte");
    if (start_byte_value == NULL) {
        goto done;
    }
    end_byte_value = boltffi_python_get_record_field(value, "LspHover", "end_byte");
    if (end_byte_value == NULL) {
        goto done;
    }
    {
        PyObject *field_value = contents_markdown_value;
        Py_ssize_t utf8_len = 0;
        if (PyUnicode_AsUTF8AndSize(field_value, &utf8_len) == NULL) {
            goto done;
        }
        if (utf8_len > UINT32_MAX) {
            PyErr_SetString(PyExc_OverflowError, "string field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4 + (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = start_byte_value;
        if (!boltffi_python_wire_add(&wire_len, 4)) {
            goto done;
        }
    }
    {
        PyObject *field_value = end_byte_value;
        if (!boltffi_python_wire_add(&wire_len, 4)) {
            goto done;
        }
    }
    wire = PyBytes_FromStringAndSize(NULL, (Py_ssize_t)wire_len);
    if (wire == NULL) {
        goto done;
    }
    bytes = (uint8_t *)PyBytes_AS_STRING(wire);
    writer.ptr = bytes;
    writer.len = wire_len;
    writer.offset = 0;
    {
        PyObject *field_value = contents_markdown_value;
        Py_ssize_t utf8_len = 0;
        const char *utf8 = PyUnicode_AsUTF8AndSize(field_value, &utf8_len);
        if (utf8 == NULL) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)utf8_len)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_write(&writer, (const uint8_t *)utf8, (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = start_byte_value;
        uint32_t parsed = 0;
        if (!boltffi_python_parse_u32(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)parsed)) {
            goto done;
        }
    }
    {
        PyObject *field_value = end_byte_value;
        uint32_t parsed = 0;
        if (!boltffi_python_parse_u32(field_value, &parsed)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)parsed)) {
            goto done;
        }
    }
    if (writer.offset != writer.len) {
        PyErr_SetString(PyExc_RuntimeError, "wire writer produced wrong byte count");
        goto done;
    }
    *out_wire = wire;
    *out_ptr = bytes;
    *out_len = wire_len;
    wire = NULL;
    ok = 1;
done:
    Py_XDECREF(wire);
    Py_XDECREF(contents_markdown_value);
    Py_XDECREF(start_byte_value);
    Py_XDECREF(end_byte_value);
    return ok;
}

static PyObject *boltffi_python_decode_owned_lsp_hover_read(boltffi_python_wire_reader *reader) {
    PyObject *result = NULL;
    PyObject *values[3] = {0};
    {
        uint32_t len = 0;
        const uint8_t *bytes = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &len)) {
            goto done;
        }
        if (!boltffi_python_wire_reader_read(reader, len, &bytes)) {
            goto done;
        }
        values[0] = PyUnicode_FromStringAndSize((const char *)bytes, (Py_ssize_t)len);
        if (values[0] == NULL) {
            goto done;
        }
    }
    {
        uint32_t decoded = 0;
        uint32_t bytes = 0;
        if (!boltffi_python_wire_reader_u32(reader, &bytes)) {
            goto done;
        }
        decoded = bytes;
        values[1] = boltffi_python_box_u32(decoded);
        if (values[1] == NULL) {
            goto done;
        }
    }
    {
        uint32_t decoded = 0;
        uint32_t bytes = 0;
        if (!boltffi_python_wire_reader_u32(reader, &bytes)) {
            goto done;
        }
        decoded = bytes;
        values[2] = boltffi_python_box_u32(decoded);
        if (values[2] == NULL) {
            goto done;
        }
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_lsp_hover_type, "LspHover")) {
        goto done;
    }
    result = PyObject_Vectorcall(boltffi_python_lsp_hover_type, values, 3, NULL);
done:
    Py_XDECREF(values[0]);
    Py_XDECREF(values[1]);
    Py_XDECREF(values[2]);
    return result;
}

static PyObject *boltffi_python_decode_owned_lsp_hover(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    boltffi_python_wire_reader reader = {0};
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    reader.ptr = buffer.ptr;
    reader.len = buffer.len;
    reader.offset = 0;
    result = boltffi_python_decode_owned_lsp_hover_read(&reader);
    if (result != NULL && reader.offset != reader.len) {
        Py_CLEAR(result);
        PyErr_SetString(PyExc_ValueError, "trailing BoltFFI wire bytes");
    }
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_lsp_operator_doc_type = NULL;

static PyObject *boltffi_python_wrapper_register_lsp_operator_doc(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_lsp_operator_doc() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_lsp_operator_doc_type, args[0], "LspOperatorDoc")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_lsp_operator_doc(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_lsp_operator_doc_type, "LspOperatorDoc")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "LspOperatorDoc._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "LspOperatorDoc wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_lsp_operator_doc(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_lsp_operator_doc_type, "LspOperatorDoc")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_lsp_operator_doc_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_lsp_param_info_type = NULL;

static PyObject *boltffi_python_wrapper_register_lsp_param_info(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_lsp_param_info() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_lsp_param_info_type, args[0], "LspParamInfo")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_lsp_param_info(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    uint8_t *bytes = NULL;
    uintptr_t wire_len = 0;
    boltffi_python_wire_writer writer = {0};
    int ok = 0;
    PyObject *label_value = NULL;
    PyObject *documentation_value = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_lsp_param_info_type, "LspParamInfo")) {
        goto done;
    }
    label_value = boltffi_python_get_record_field(value, "LspParamInfo", "label");
    if (label_value == NULL) {
        goto done;
    }
    documentation_value = boltffi_python_get_record_field(value, "LspParamInfo", "documentation");
    if (documentation_value == NULL) {
        goto done;
    }
    {
        PyObject *field_value = label_value;
        Py_ssize_t utf8_len = 0;
        if (PyUnicode_AsUTF8AndSize(field_value, &utf8_len) == NULL) {
            goto done;
        }
        if (utf8_len > UINT32_MAX) {
            PyErr_SetString(PyExc_OverflowError, "string field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4 + (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = documentation_value;
        Py_ssize_t utf8_len = 0;
        if (PyUnicode_AsUTF8AndSize(field_value, &utf8_len) == NULL) {
            goto done;
        }
        if (utf8_len > UINT32_MAX) {
            PyErr_SetString(PyExc_OverflowError, "string field is too large");
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, 4 + (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    wire = PyBytes_FromStringAndSize(NULL, (Py_ssize_t)wire_len);
    if (wire == NULL) {
        goto done;
    }
    bytes = (uint8_t *)PyBytes_AS_STRING(wire);
    writer.ptr = bytes;
    writer.len = wire_len;
    writer.offset = 0;
    {
        PyObject *field_value = label_value;
        Py_ssize_t utf8_len = 0;
        const char *utf8 = PyUnicode_AsUTF8AndSize(field_value, &utf8_len);
        if (utf8 == NULL) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)utf8_len)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_write(&writer, (const uint8_t *)utf8, (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    {
        PyObject *field_value = documentation_value;
        Py_ssize_t utf8_len = 0;
        const char *utf8 = PyUnicode_AsUTF8AndSize(field_value, &utf8_len);
        if (utf8 == NULL) {
            goto done;
        }
        if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)utf8_len)) {
            goto done;
        }
        if (!boltffi_python_wire_writer_write(&writer, (const uint8_t *)utf8, (uintptr_t)utf8_len)) {
            goto done;
        }
    }
    if (writer.offset != writer.len) {
        PyErr_SetString(PyExc_RuntimeError, "wire writer produced wrong byte count");
        goto done;
    }
    *out_wire = wire;
    *out_ptr = bytes;
    *out_len = wire_len;
    wire = NULL;
    ok = 1;
done:
    Py_XDECREF(wire);
    Py_XDECREF(label_value);
    Py_XDECREF(documentation_value);
    return ok;
}

static PyObject *boltffi_python_decode_owned_lsp_param_info_read(boltffi_python_wire_reader *reader) {
    PyObject *result = NULL;
    PyObject *values[2] = {0};
    {
        uint32_t len = 0;
        const uint8_t *bytes = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &len)) {
            goto done;
        }
        if (!boltffi_python_wire_reader_read(reader, len, &bytes)) {
            goto done;
        }
        values[0] = PyUnicode_FromStringAndSize((const char *)bytes, (Py_ssize_t)len);
        if (values[0] == NULL) {
            goto done;
        }
    }
    {
        uint32_t len = 0;
        const uint8_t *bytes = NULL;
        if (!boltffi_python_wire_reader_u32(reader, &len)) {
            goto done;
        }
        if (!boltffi_python_wire_reader_read(reader, len, &bytes)) {
            goto done;
        }
        values[1] = PyUnicode_FromStringAndSize((const char *)bytes, (Py_ssize_t)len);
        if (values[1] == NULL) {
            goto done;
        }
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_lsp_param_info_type, "LspParamInfo")) {
        goto done;
    }
    result = PyObject_Vectorcall(boltffi_python_lsp_param_info_type, values, 2, NULL);
done:
    Py_XDECREF(values[0]);
    Py_XDECREF(values[1]);
    return result;
}

static PyObject *boltffi_python_decode_owned_lsp_param_info(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    boltffi_python_wire_reader reader = {0};
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    reader.ptr = buffer.ptr;
    reader.len = buffer.len;
    reader.offset = 0;
    result = boltffi_python_decode_owned_lsp_param_info_read(&reader);
    if (result != NULL && reader.offset != reader.len) {
        Py_CLEAR(result);
        PyErr_SetString(PyExc_ValueError, "trailing BoltFFI wire bytes");
    }
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_lsp_signature_help_type = NULL;

static PyObject *boltffi_python_wrapper_register_lsp_signature_help(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_lsp_signature_help() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_lsp_signature_help_type, args[0], "LspSignatureHelp")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_lsp_signature_help(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_lsp_signature_help_type, "LspSignatureHelp")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "LspSignatureHelp._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "LspSignatureHelp wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_lsp_signature_help(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_lsp_signature_help_type, "LspSignatureHelp")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_lsp_signature_help_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_row_field_spec_type = NULL;

static PyObject *boltffi_python_wrapper_register_row_field_spec(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_row_field_spec() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_row_field_spec_type, args[0], "RowFieldSpec")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_row_field_spec(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_row_field_spec_type, "RowFieldSpec")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "RowFieldSpec._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "RowFieldSpec wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_row_field_spec(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_row_field_spec_type, "RowFieldSpec")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_row_field_spec_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}


static PyObject *boltffi_python_row_layout_type = NULL;

static PyObject *boltffi_python_wrapper_register_row_layout(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_row_layout() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_row_layout_type, args[0], "RowLayout")) {
        return NULL;
    }
    Py_RETURN_NONE;
}


static int boltffi_python_wire_row_layout(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_row_layout_type, "RowLayout")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "RowLayout._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "RowLayout wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_row_layout(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_row_layout_type, "RowLayout")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_row_layout_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}




static int boltffi_python_wire_vec_lsp_completion_item(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    typedef struct {
        PyObject *wire;
        const uint8_t *ptr;
        uintptr_t len;
    } item_wire;
    PyObject *sequence = NULL;
    item_wire *items = NULL;
    PyObject *wire = NULL;
    boltffi_python_wire_writer writer;
    uintptr_t wire_len = 4;
    Py_ssize_t item_count = 0;
    Py_ssize_t index = 0;
    int ok = 0;
    sequence = PySequence_Fast(value, "expected sequence");
    if (sequence == NULL) {
        return 0;
    }
    item_count = PySequence_Fast_GET_SIZE(sequence);
    if (item_count > UINT32_MAX) {
        PyErr_SetString(PyExc_OverflowError, "sequence too large to encode");
        goto done;
    }
    if (item_count > 0) {
        items = PyMem_Calloc((size_t)item_count, sizeof(item_wire));
        if (items == NULL) {
            PyErr_NoMemory();
            goto done;
        }
    }
    for (index = 0; index < item_count; index += 1) {
        if (!boltffi_python_wire_lsp_completion_item(PySequence_Fast_GET_ITEM(sequence, index), &items[index].wire, &items[index].ptr, &items[index].len)) {
            goto done;
        }
        if (!boltffi_python_wire_add(&wire_len, items[index].len)) {
            goto done;
        }
    }
    wire = PyBytes_FromStringAndSize(NULL, (Py_ssize_t)wire_len);
    if (wire == NULL) {
        goto done;
    }
    writer.ptr = (uint8_t *)PyBytes_AS_STRING(wire);
    writer.len = wire_len;
    writer.offset = 0;
    if (!boltffi_python_wire_writer_u32(&writer, (uint32_t)item_count)) {
        goto done;
    }
    for (index = 0; index < item_count; index += 1) {
        if (!boltffi_python_wire_writer_write(&writer, items[index].ptr, items[index].len)) {
            goto done;
        }
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = wire_len;
    wire = NULL;
    ok = 1;
done:
    Py_XDECREF(wire);
    if (items != NULL) {
        for (index = 0; index < item_count; index += 1) {
            Py_XDECREF(items[index].wire);
        }
        PyMem_Free(items);
    }
    Py_DECREF(sequence);
    return ok;
}

static PyObject *boltffi_python_decode_owned_vec_lsp_completion_item(FfiBuf_u8 buffer) {
    boltffi_python_wire_reader reader;
    PyObject *result = NULL;
    PyObject *item = NULL;
    uint32_t item_count = 0;
    Py_ssize_t count = 0;
    Py_ssize_t index = 0;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    reader.ptr = buffer.ptr;
    reader.len = buffer.len;
    reader.offset = 0;
    if (!boltffi_python_wire_reader_u32(&reader, &item_count)) {
        goto done;
    }
    if (item_count > (uint32_t)PY_SSIZE_T_MAX) {
        PyErr_SetString(PyExc_OverflowError, "native sequence is too large");
        goto done;
    }
    count = (Py_ssize_t)item_count;
    result = PyList_New(count);
    if (result == NULL) {
        goto done;
    }
    for (index = 0; index < count; index += 1) {
        item = boltffi_python_decode_owned_lsp_completion_item_read(&reader);
        if (item == NULL) {
            Py_CLEAR(result);
            goto done;
        }
        PyList_SET_ITEM(result, index, item);
        item = NULL;
    }
    if (reader.offset != reader.len) {
        PyErr_SetString(PyExc_ValueError, "trailing BoltFFI wire bytes");
        Py_CLEAR(result);
    }
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}



static PyObject *boltffi_python_ffi_const_value_type = NULL;

static PyObject *boltffi_python_wrapper_register_ffi_const_value(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_ffi_const_value() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_registered_type(&boltffi_python_ffi_const_value_type, args[0], "FfiConstValue")) {
        return NULL;
    }
    Py_RETURN_NONE;
}

static int boltffi_python_wire_ffi_const_value(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    PyObject *wire = NULL;
    if (!boltffi_python_expect_type_instance(value, boltffi_python_ffi_const_value_type, "FfiConstValue")) {
        return 0;
    }
    wire = PyObject_CallMethod(value, "_boltffi_wire", NULL);
    if (wire == NULL) {
        return 0;
    }
    if (!PyBytes_Check(wire)) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_TypeError, "FfiConstValue._boltffi_wire() must return bytes");
        return 0;
    }
    if (PyBytes_GET_SIZE(wire) > PY_SSIZE_T_MAX) {
        Py_DECREF(wire);
        PyErr_SetString(PyExc_OverflowError, "FfiConstValue wire payload is too large");
        return 0;
    }
    *out_wire = wire;
    *out_ptr = (const uint8_t *)PyBytes_AS_STRING(wire);
    *out_len = (uintptr_t)PyBytes_GET_SIZE(wire);
    return 1;
}

static PyObject *boltffi_python_decode_owned_ffi_const_value(FfiBuf_u8 buffer) {
    PyObject *wire = NULL;
    PyObject *result = NULL;
    if (!boltffi_python_validate_owned_memory(buffer)) {
        goto done;
    }
    wire = PyBytes_FromStringAndSize((const char *)buffer.ptr, (Py_ssize_t)buffer.len);
    if (wire == NULL) {
        goto done;
    }
    if (!boltffi_python_expect_registered_type(boltffi_python_ffi_const_value_type, "FfiConstValue")) {
        goto done;
    }
    result = PyObject_CallMethod(boltffi_python_ffi_const_value_type, "_boltffi_from_wire", "O", wire);
done:
    Py_XDECREF(wire);
    boltffi_python_release_owned_buffer(buffer);
    return result;
}

static PyObject *boltffi_python_row_field_kind_members_by_wire_tag[21] = {NULL};
static const char *boltffi_python_row_field_kind_member_names[21] = {
    "BOOL",
    "INT8",
    "INT16",
    "INT32",
    "INT64",
    "U_INT8",
    "U_INT16",
    "U_INT32",
    "U_INT64",
    "FLOAT32",
    "FLOAT64",
    "DATE",
    "TIME",
    "DATETIME_MS",
    "DATETIME_US",
    "DATETIME_NS",
    "DURATION_MS",
    "DURATION_US",
    "DURATION_NS",
    "STRING",
    "CATEGORICAL"
};
static const ___RowFieldKind boltffi_python_row_field_kind_member_native_values[21] = {
    0,
    1,
    2,
    3,
    4,
    5,
    6,
    7,
    8,
    9,
    10,
    11,
    12,
    13,
    14,
    15,
    16,
    17,
    18,
    19,
    20
};
static boltffi_python_c_style_enum_registration boltffi_python_row_field_kind_registration = {
    NULL,
    21,
    boltffi_python_row_field_kind_members_by_wire_tag,
};

static PyObject *boltffi_python_load_row_field_kind_member(PyObject *type_object, Py_ssize_t member_index) {
    PyObject *native_value = NULL;
    PyObject *member = NULL;
    native_value = boltffi_python_box_i32(boltffi_python_row_field_kind_member_native_values[member_index]);
    member = boltffi_python_load_c_style_enum_member(
        type_object,
        "RowFieldKind",
        boltffi_python_row_field_kind_member_names[member_index],
        native_value
    );
    Py_XDECREF(native_value);
    return member;
}

static PyObject *boltffi_python_wrapper_register_row_field_kind(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_register_row_field_kind() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (!boltffi_python_store_c_style_enum_registration(
        &boltffi_python_row_field_kind_registration,
        args[0],
        "RowFieldKind",
        boltffi_python_load_row_field_kind_member
    )) {
        return NULL;
    }
    Py_RETURN_NONE;
}

static int boltffi_python_parse_row_field_kind(PyObject *value, ___RowFieldKind *out) {
    if (!boltffi_python_expect_enum_instance(value, &boltffi_python_row_field_kind_registration, "RowFieldKind")) {
        return 0;
    }
    return boltffi_python_parse_i32(value, out);
}

static int boltffi_python_row_field_kind_native_to_wire_tag(___RowFieldKind value, int32_t *out) {
    switch (value) {
        case 0:
            *out = 0;
            return 1;
        case 1:
            *out = 1;
            return 1;
        case 2:
            *out = 2;
            return 1;
        case 3:
            *out = 3;
            return 1;
        case 4:
            *out = 4;
            return 1;
        case 5:
            *out = 5;
            return 1;
        case 6:
            *out = 6;
            return 1;
        case 7:
            *out = 7;
            return 1;
        case 8:
            *out = 8;
            return 1;
        case 9:
            *out = 9;
            return 1;
        case 10:
            *out = 10;
            return 1;
        case 11:
            *out = 11;
            return 1;
        case 12:
            *out = 12;
            return 1;
        case 13:
            *out = 13;
            return 1;
        case 14:
            *out = 14;
            return 1;
        case 15:
            *out = 15;
            return 1;
        case 16:
            *out = 16;
            return 1;
        case 17:
            *out = 17;
            return 1;
        case 18:
            *out = 18;
            return 1;
        case 19:
            *out = 19;
            return 1;
        case 20:
            *out = 20;
            return 1;
        default:
            PyErr_SetString(PyExc_ValueError, "invalid RowFieldKind value");
            return 0;
    }
}

static int boltffi_python_wire_row_field_kind(PyObject *value, PyObject **out_wire, const uint8_t **out_ptr, uintptr_t *out_len) {
    ___RowFieldKind native_value = 0;
    uint8_t bytes[4] = {0};
    if (!boltffi_python_parse_row_field_kind(value, &native_value)) {
        return 0;
    }
    boltffi_python_write_u32_le(bytes, (uint32_t)native_value);
    return boltffi_python_wire_fixed(bytes, 4, out_wire, out_ptr, out_len);
}

static PyObject *boltffi_python_box_row_field_kind_from_wire_tag(int32_t wire_tag) {
    switch (wire_tag) {
        case 0:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                0,
                "RowFieldKind"
            );
        case 1:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                1,
                "RowFieldKind"
            );
        case 2:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                2,
                "RowFieldKind"
            );
        case 3:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                3,
                "RowFieldKind"
            );
        case 4:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                4,
                "RowFieldKind"
            );
        case 5:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                5,
                "RowFieldKind"
            );
        case 6:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                6,
                "RowFieldKind"
            );
        case 7:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                7,
                "RowFieldKind"
            );
        case 8:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                8,
                "RowFieldKind"
            );
        case 9:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                9,
                "RowFieldKind"
            );
        case 10:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                10,
                "RowFieldKind"
            );
        case 11:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                11,
                "RowFieldKind"
            );
        case 12:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                12,
                "RowFieldKind"
            );
        case 13:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                13,
                "RowFieldKind"
            );
        case 14:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                14,
                "RowFieldKind"
            );
        case 15:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                15,
                "RowFieldKind"
            );
        case 16:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                16,
                "RowFieldKind"
            );
        case 17:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                17,
                "RowFieldKind"
            );
        case 18:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                18,
                "RowFieldKind"
            );
        case 19:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                19,
                "RowFieldKind"
            );
        case 20:
            return boltffi_python_box_registered_enum_member(
                &boltffi_python_row_field_kind_registration,
                20,
                "RowFieldKind"
            );
        default:
            PyErr_SetString(PyExc_RuntimeError, "native enum wire tag is invalid");
            return NULL;
    }
}

static PyObject *boltffi_python_box_row_field_kind(___RowFieldKind value) {
    int32_t wire_tag = 0;
    if (!boltffi_python_row_field_kind_native_to_wire_tag(value, &wire_tag)) {
        return NULL;
    }
    return boltffi_python_box_row_field_kind_from_wire_tag(wire_tag);
}

static PyObject *boltffi_python_decode_owned_row_field_kind(FfiBuf_u8 buffer) {
    PyObject *result = NULL;
    ___RowFieldKind native_value = 0;
    if (!boltffi_python_validate_owned_fixed_buffer(buffer, 4)) {
        goto done;
    }
    native_value = (___RowFieldKind)boltffi_python_read_u32_le(buffer.ptr);
    result = boltffi_python_box_row_field_kind(native_value);
done:
    boltffi_python_release_owned_buffer(buffer);
    return result;
}



static PyObject *boltffi_python_callable_wrapper_boltffi_release_class_13ringstate_ffi11BatchEngine(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t handle;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_batch_engine_release() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (boltffi_python_boltffi_release_class_13ringstate_ffi11BatchEngine == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        return NULL;
    }
    if (!boltffi_python_parse_u64(args[0], &handle)) {
        return NULL;
    }
    boltffi_python_boltffi_release_class_13ringstate_ffi11BatchEngine(handle);
    Py_RETURN_NONE;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_init_class_13ringstate_ffi11BatchEngine5build(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t plan = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_batch_engine_build() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine5build == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "plan has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &plan);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_box_u64(boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine5build(plan));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_init_class_13ringstate_ffi11BatchEngine7compile(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *script_wire = NULL;
    const uint8_t *script_ptr = NULL;
    uintptr_t script_len = 0;
    PyObject *options_wire = NULL;
    const uint8_t *options_ptr = NULL;
    uintptr_t options_len = 0;
    uint64_t return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_batch_engine_compile() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine7compile == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &script_wire, &script_ptr, &script_len)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[1], &options_wire, &options_ptr, &options_len)) {
        goto done;
    }

    return_error = boltffi_python_boltffi_init_class_13ringstate_ffi11BatchEngine7compile(script_ptr, script_len, options_ptr, options_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_box_u64(return_success);
done:
    Py_XDECREF(script_wire);
    Py_XDECREF(options_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi11BatchEngine4eval(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *ipc_bytes_wire = NULL;
    const uint8_t *ipc_bytes_ptr = NULL;
    uintptr_t ipc_bytes_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_batch_engine_eval() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4eval == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_bytes(args[1], &ipc_bytes_wire, &ipc_bytes_ptr, &ipc_bytes_len)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4eval(receiver, ipc_bytes_ptr, ipc_bytes_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(ipc_bytes_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_batch_engine_input_schema_ipc() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_batch_engine_output_schema_ipc() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_batch_engine_entity_col() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_decode_owned_utf8(boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col(receiver));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi11BatchEngine8time_col(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_batch_engine_time_col() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine8time_col == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_decode_owned_utf8(boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine8time_col(receiver));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi11BatchEngine4plan(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_batch_engine_plan() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4plan == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_box_u64(boltffi_python_boltffi_method_class_13ringstate_ffi11BatchEngine4plan(receiver));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_release_class_13ringstate_ffi10LiveEngine(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t handle;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_release() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (boltffi_python_boltffi_release_class_13ringstate_ffi10LiveEngine == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        return NULL;
    }
    if (!boltffi_python_parse_u64(args[0], &handle)) {
        return NULL;
    }
    boltffi_python_boltffi_release_class_13ringstate_ffi10LiveEngine(handle);
    Py_RETURN_NONE;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_init_class_13ringstate_ffi10LiveEngine5build(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t plan = {0};
    uint64_t return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_build() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine5build == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "plan has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &plan);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine5build(plan, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_box_u64(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_init_class_13ringstate_ffi10LiveEngine7compile(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *script_wire = NULL;
    const uint8_t *script_ptr = NULL;
    uintptr_t script_len = 0;
    PyObject *options_wire = NULL;
    const uint8_t *options_ptr = NULL;
    uintptr_t options_len = 0;
    uint64_t return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_compile() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine7compile == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &script_wire, &script_ptr, &script_len)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[1], &options_wire, &options_ptr, &options_len)) {
        goto done;
    }

    return_error = boltffi_python_boltffi_init_class_13ringstate_ffi10LiveEngine7compile(script_ptr, script_len, options_ptr, options_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_box_u64(return_success);
done:
    Py_XDECREF(script_wire);
    Py_XDECREF(options_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine3put(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *ipc_bytes_wire = NULL;
    const uint8_t *ipc_bytes_ptr = NULL;
    uintptr_t ipc_bytes_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_put() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine3put == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_bytes(args[1], &ipc_bytes_wire, &ipc_bytes_ptr, &ipc_bytes_len)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine3put(receiver, ipc_bytes_ptr, ipc_bytes_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(ipc_bytes_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_row_layout() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_decode_owned_raw_wire(boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout(receiver));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *row_bytes_wire = NULL;
    const uint8_t *row_bytes_ptr = NULL;
    uintptr_t row_bytes_len = 0;
    bool return_ipc;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 3) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_put_row_wire() takes 3 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_bytes(args[1], &row_bytes_wire, &row_bytes_ptr, &row_bytes_len)) {
        goto done;
    }
    if (!boltffi_python_parse_bool(args[2], &return_ipc)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire(receiver, row_bytes_ptr, row_bytes_len, return_ipc, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(row_bytes_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine6commit(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_commit() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine6commit == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine6commit(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    int64_t ts;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_commit_at() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_parse_i64(args[1], &ts)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at(receiver, ts, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine4step(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *ipc_bytes_wire = NULL;
    const uint8_t *ipc_bytes_ptr = NULL;
    uintptr_t ipc_bytes_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_step() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4step == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_bytes(args[1], &ipc_bytes_wire, &ipc_bytes_ptr, &ipc_bytes_len)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4step(receiver, ipc_bytes_ptr, ipc_bytes_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(ipc_bytes_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    uint64_t return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_num_entities() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_box_u64(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine5dumps(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_dumps() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5dumps == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5dumps(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine5loads(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *bytes_wire = NULL;
    const uint8_t *bytes_ptr = NULL;
    uintptr_t bytes_len = 0;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_loads() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5loads == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_bytes(args[1], &bytes_wire, &bytes_ptr, &bytes_len)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine5loads(receiver, bytes_ptr, bytes_len);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    Py_INCREF(Py_None);
    result = Py_None;
done:
    Py_XDECREF(bytes_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_input_schema_ipc() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_output_schema_ipc() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_entity_col() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_decode_owned_utf8(boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col(receiver));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine8time_col(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_time_col() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine8time_col == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_decode_owned_utf8(boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine8time_col(receiver));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine4plan(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_live_engine_plan() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4plan == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_box_u64(boltffi_python_boltffi_method_class_13ringstate_ffi10LiveEngine4plan(receiver));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_release_class_13ringstate_ffi4Plan(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t handle;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_plan_release() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (boltffi_python_boltffi_release_class_13ringstate_ffi4Plan == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        return NULL;
    }
    if (!boltffi_python_parse_u64(args[0], &handle)) {
        return NULL;
    }
    boltffi_python_boltffi_release_class_13ringstate_ffi4Plan(handle);
    Py_RETURN_NONE;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_plan_input_schema_ipc() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_plan_output_schema_ipc() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi4Plan10entity_col(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_plan_entity_col() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan10entity_col == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_decode_owned_utf8(boltffi_python_boltffi_method_class_13ringstate_ffi4Plan10entity_col(receiver));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi4Plan8time_col(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_plan_time_col() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan8time_col == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_decode_owned_utf8(boltffi_python_boltffi_method_class_13ringstate_ffi4Plan8time_col(receiver));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi4Plan12is_streaming(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_plan_is_streaming() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan12is_streaming == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_box_bool(boltffi_python_boltffi_method_class_13ringstate_ffi4Plan12is_streaming(receiver));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi4Plan11verify_lean(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_plan_verify_lean() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi4Plan11verify_lean == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_decode_owned_ffi_lean_verification(boltffi_python_boltffi_method_class_13ringstate_ffi4Plan11verify_lean(receiver));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_release_class_13ringstate_ffi12StreamEngine(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t handle;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_stream_engine_release() takes 1 positional argument but %zd were given", nargs);
        return NULL;
    }
    if (boltffi_python_boltffi_release_class_13ringstate_ffi12StreamEngine == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        return NULL;
    }
    if (!boltffi_python_parse_u64(args[0], &handle)) {
        return NULL;
    }
    boltffi_python_boltffi_release_class_13ringstate_ffi12StreamEngine(handle);
    Py_RETURN_NONE;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_init_class_13ringstate_ffi12StreamEngine5build(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t plan = {0};
    uint64_t return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_stream_engine_build() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine5build == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "plan has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &plan);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine5build(plan, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_box_u64(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_init_class_13ringstate_ffi12StreamEngine7compile(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *script_wire = NULL;
    const uint8_t *script_ptr = NULL;
    uintptr_t script_len = 0;
    PyObject *options_wire = NULL;
    const uint8_t *options_ptr = NULL;
    uintptr_t options_len = 0;
    uint64_t return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_stream_engine_compile() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine7compile == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &script_wire, &script_ptr, &script_len)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[1], &options_wire, &options_ptr, &options_len)) {
        goto done;
    }

    return_error = boltffi_python_boltffi_init_class_13ringstate_ffi12StreamEngine7compile(script_ptr, script_len, options_ptr, options_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_box_u64(return_success);
done:
    Py_XDECREF(script_wire);
    Py_XDECREF(options_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine4step(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *ipc_bytes_wire = NULL;
    const uint8_t *ipc_bytes_ptr = NULL;
    uintptr_t ipc_bytes_len = 0;
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_stream_engine_step() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4step == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_bytes(args[1], &ipc_bytes_wire, &ipc_bytes_ptr, &ipc_bytes_len)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4step(receiver, ipc_bytes_ptr, ipc_bytes_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(ipc_bytes_wire);
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_stream_engine_input_schema_ipc() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_stream_engine_output_schema_ipc() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_stream_engine_entity_col() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_decode_owned_utf8(boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col(receiver));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine8time_col(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_stream_engine_time_col() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine8time_col == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_decode_owned_utf8(boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine8time_col(receiver));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine4plan(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_stream_engine_plan() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4plan == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    result = boltffi_python_box_u64(boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine4plan(receiver));
done:
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine5dumps(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    FfiBuf_u8 return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "_boltffi_stream_engine_dumps() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5dumps == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5dumps(receiver, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_decode_owned_bytes(return_success);
done:
    Py_XDECREF(error);
    return result;
}

static PyObject *boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine5loads(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    uint64_t receiver = {0};
    PyObject *bytes_wire = NULL;
    const uint8_t *bytes_ptr = NULL;
    uintptr_t bytes_len = 0;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "_boltffi_stream_engine_loads() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5loads == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_bytes(args[1], &bytes_wire, &bytes_ptr, &bytes_len)) {
        goto done;
    }

    {
        PyObject *__boltffi_class_owner = args[0];
        PyObject *__boltffi_class_handle = PyObject_GetAttrString(__boltffi_class_owner, "_handle");
        if (__boltffi_class_handle == NULL) goto done;
        if (__boltffi_class_handle == Py_None) {
            Py_DECREF(__boltffi_class_handle);
            PyErr_SetString(PyExc_ValueError, "receiver has been moved or released");
            goto done;
        }
        int __boltffi_class_valid = boltffi_python_parse_u64(__boltffi_class_handle, &receiver);
        Py_DECREF(__boltffi_class_handle);
        if (!__boltffi_class_valid) goto done;
    }
    return_error = boltffi_python_boltffi_method_class_13ringstate_ffi12StreamEngine5loads(receiver, bytes_ptr, bytes_len);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    Py_INCREF(Py_None);
    result = Py_None;
done:
    Py_XDECREF(bytes_wire);
    Py_XDECREF(error);
    return result;
}


static int boltffi_python_bind_host_state(void) {
    return 1;
}

static void boltffi_python_release_host_state(void) {
    Py_CLEAR(boltffi_python_compile_options_type);
    Py_CLEAR(boltffi_python_ffi_const_entry_type);
    Py_CLEAR(boltffi_python_ffi_error_type);
    Py_CLEAR(boltffi_python_ffi_lean_verification_type);
    Py_CLEAR(boltffi_python_lsp_completion_item_type);
    Py_CLEAR(boltffi_python_lsp_diagnostic_type);
    Py_CLEAR(boltffi_python_lsp_hover_type);
    Py_CLEAR(boltffi_python_lsp_operator_doc_type);
    Py_CLEAR(boltffi_python_lsp_param_info_type);
    Py_CLEAR(boltffi_python_lsp_signature_help_type);
    Py_CLEAR(boltffi_python_row_field_spec_type);
    Py_CLEAR(boltffi_python_row_layout_type);
    Py_CLEAR(boltffi_python_ffi_const_value_type);
    boltffi_python_clear_c_style_enum_registration(&boltffi_python_row_field_kind_registration);

    Py_CLEAR(boltffi_python_wire_codecs);

}


static PyObject *boltffi_python_callable_wrapper_boltffi_function_13ringstate_ffi7compile(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *script_wire = NULL;
    const uint8_t *script_ptr = NULL;
    uintptr_t script_len = 0;
    PyObject *options_wire = NULL;
    const uint8_t *options_ptr = NULL;
    uintptr_t options_len = 0;
    uint64_t return_success;
    FfiBuf_u8 return_error = {0};
    PyObject *error = NULL;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "compile() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_function_13ringstate_ffi7compile == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &script_wire, &script_ptr, &script_len)) {
        goto done;
    }
    if (!boltffi_python_wire_raw(args[1], &options_wire, &options_ptr, &options_len)) {
        goto done;
    }

    return_error = boltffi_python_boltffi_function_13ringstate_ffi7compile(script_ptr, script_len, options_ptr, options_len, &return_success);
    if (return_error.len != 0) {
        error = boltffi_python_decode_owned_raw_wire(return_error);
        if (error != NULL) {
            PyErr_SetObject(PyExc_RuntimeError, error);
        }
        goto done;
    }
    result = boltffi_python_box_u64(return_success);
done:
    Py_XDECREF(script_wire);
    Py_XDECREF(options_wire);
    Py_XDECREF(error);
    return result;
}


static PyObject *boltffi_python_callable_wrapper_boltffi_function_13ringstate_ffi11lsp_analyze(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *script_wire = NULL;
    const uint8_t *script_ptr = NULL;
    uintptr_t script_len = 0;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 1) {
        PyErr_Format(PyExc_TypeError, "lsp_analyze() takes 1 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_function_13ringstate_ffi11lsp_analyze == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &script_wire, &script_ptr, &script_len)) {
        goto done;
    }

    result = boltffi_python_decode_owned_raw_wire(boltffi_python_boltffi_function_13ringstate_ffi11lsp_analyze(script_ptr, script_len));
done:
    Py_XDECREF(script_wire);
    return result;
}


static PyObject *boltffi_python_callable_wrapper_boltffi_function_13ringstate_ffi12lsp_complete(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *script_wire = NULL;
    const uint8_t *script_ptr = NULL;
    uintptr_t script_len = 0;
    uint32_t byte_offset;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "lsp_complete() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_function_13ringstate_ffi12lsp_complete == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &script_wire, &script_ptr, &script_len)) {
        goto done;
    }
    if (!boltffi_python_parse_u32(args[1], &byte_offset)) {
        goto done;
    }

    result = boltffi_python_decode_owned_vec_lsp_completion_item(boltffi_python_boltffi_function_13ringstate_ffi12lsp_complete(script_ptr, script_len, byte_offset));
done:
    Py_XDECREF(script_wire);
    return result;
}


static PyObject *boltffi_python_callable_wrapper_boltffi_function_13ringstate_ffi9lsp_hover(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *script_wire = NULL;
    const uint8_t *script_ptr = NULL;
    uintptr_t script_len = 0;
    uint32_t byte_offset;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "lsp_hover() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_function_13ringstate_ffi9lsp_hover == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &script_wire, &script_ptr, &script_len)) {
        goto done;
    }
    if (!boltffi_python_parse_u32(args[1], &byte_offset)) {
        goto done;
    }

    result = boltffi_python_decode_owned_raw_wire(boltffi_python_boltffi_function_13ringstate_ffi9lsp_hover(script_ptr, script_len, byte_offset));
done:
    Py_XDECREF(script_wire);
    return result;
}


static PyObject *boltffi_python_callable_wrapper_boltffi_function_13ringstate_ffi18lsp_list_operators(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *result = NULL;
    (void)self;
    if (nargs != 0) {
        PyErr_Format(PyExc_TypeError, "lsp_list_operators() takes 0 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_function_13ringstate_ffi18lsp_list_operators == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }

    result = boltffi_python_decode_owned_raw_wire(boltffi_python_boltffi_function_13ringstate_ffi18lsp_list_operators());
done:
    return result;
}


static PyObject *boltffi_python_callable_wrapper_boltffi_function_13ringstate_ffi18lsp_signature_help(PyObject *self, PyObject *const *args, Py_ssize_t nargs) {
    PyObject *script_wire = NULL;
    const uint8_t *script_ptr = NULL;
    uintptr_t script_len = 0;
    uint32_t byte_offset;
    PyObject *result = NULL;
    (void)self;
    if (nargs != 2) {
        PyErr_Format(PyExc_TypeError, "lsp_signature_help() takes 2 positional arguments but %zd were given", nargs);
        goto done;
    }
    if (boltffi_python_boltffi_function_13ringstate_ffi18lsp_signature_help == NULL) {
        PyErr_SetString(PyExc_ImportError, "native library is not initialized");
        goto done;
    }
    if (!boltffi_python_wire_string(args[0], &script_wire, &script_ptr, &script_len)) {
        goto done;
    }
    if (!boltffi_python_parse_u32(args[1], &byte_offset)) {
        goto done;
    }

    result = boltffi_python_decode_owned_raw_wire(boltffi_python_boltffi_function_13ringstate_ffi18lsp_signature_help(script_ptr, script_len, byte_offset));
done:
    Py_XDECREF(script_wire);
    return result;
}



static PyMethodDef boltffi_python_methods[] = {

    {"_register_wire_codec", (PyCFunction)boltffi_python_register_wire_codec, METH_VARARGS, NULL},

    {"_initialize_loader", (PyCFunction)boltffi_python_initialize_loader, METH_O, NULL},
    {"_register_compile_options", (PyCFunction)boltffi_python_wrapper_register_compile_options, METH_FASTCALL, NULL},
    {"_register_ffi_const_entry", (PyCFunction)boltffi_python_wrapper_register_ffi_const_entry, METH_FASTCALL, NULL},
    {"_register_ffi_error", (PyCFunction)boltffi_python_wrapper_register_ffi_error, METH_FASTCALL, NULL},
    {"_register_ffi_lean_verification", (PyCFunction)boltffi_python_wrapper_register_ffi_lean_verification, METH_FASTCALL, NULL},
    {"_register_lsp_completion_item", (PyCFunction)boltffi_python_wrapper_register_lsp_completion_item, METH_FASTCALL, NULL},
    {"_register_lsp_diagnostic", (PyCFunction)boltffi_python_wrapper_register_lsp_diagnostic, METH_FASTCALL, NULL},
    {"_register_lsp_hover", (PyCFunction)boltffi_python_wrapper_register_lsp_hover, METH_FASTCALL, NULL},
    {"_register_lsp_operator_doc", (PyCFunction)boltffi_python_wrapper_register_lsp_operator_doc, METH_FASTCALL, NULL},
    {"_register_lsp_param_info", (PyCFunction)boltffi_python_wrapper_register_lsp_param_info, METH_FASTCALL, NULL},
    {"_register_lsp_signature_help", (PyCFunction)boltffi_python_wrapper_register_lsp_signature_help, METH_FASTCALL, NULL},
    {"_register_row_field_spec", (PyCFunction)boltffi_python_wrapper_register_row_field_spec, METH_FASTCALL, NULL},
    {"_register_row_layout", (PyCFunction)boltffi_python_wrapper_register_row_layout, METH_FASTCALL, NULL},
    {"_register_ffi_const_value", (PyCFunction)boltffi_python_wrapper_register_ffi_const_value, METH_FASTCALL, NULL},
    {"_register_row_field_kind", (PyCFunction)boltffi_python_wrapper_register_row_field_kind, METH_FASTCALL, NULL},
    {"_boltffi_batch_engine_release", (PyCFunction)boltffi_python_callable_wrapper_boltffi_release_class_13ringstate_ffi11BatchEngine, METH_FASTCALL, NULL},
    {"_boltffi_batch_engine_build", (PyCFunction)boltffi_python_callable_wrapper_boltffi_init_class_13ringstate_ffi11BatchEngine5build, METH_FASTCALL, NULL},
    {"_boltffi_batch_engine_compile", (PyCFunction)boltffi_python_callable_wrapper_boltffi_init_class_13ringstate_ffi11BatchEngine7compile, METH_FASTCALL, NULL},
    {"_boltffi_batch_engine_eval", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi11BatchEngine4eval, METH_FASTCALL, NULL},
    {"_boltffi_batch_engine_input_schema_ipc", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi11BatchEngine16input_schema_ipc, METH_FASTCALL, NULL},
    {"_boltffi_batch_engine_output_schema_ipc", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi11BatchEngine17output_schema_ipc, METH_FASTCALL, NULL},
    {"_boltffi_batch_engine_entity_col", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi11BatchEngine10entity_col, METH_FASTCALL, NULL},
    {"_boltffi_batch_engine_time_col", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi11BatchEngine8time_col, METH_FASTCALL, NULL},
    {"_boltffi_batch_engine_plan", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi11BatchEngine4plan, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_release", (PyCFunction)boltffi_python_callable_wrapper_boltffi_release_class_13ringstate_ffi10LiveEngine, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_build", (PyCFunction)boltffi_python_callable_wrapper_boltffi_init_class_13ringstate_ffi10LiveEngine5build, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_compile", (PyCFunction)boltffi_python_callable_wrapper_boltffi_init_class_13ringstate_ffi10LiveEngine7compile, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_put", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine3put, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_row_layout", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine10row_layout, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_put_row_wire", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine12put_row_wire, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_commit", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine6commit, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_commit_at", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine9commit_at, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_step", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine4step, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_num_entities", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine12num_entities, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_dumps", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine5dumps, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_loads", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine5loads, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_input_schema_ipc", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine16input_schema_ipc, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_output_schema_ipc", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine17output_schema_ipc, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_entity_col", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine10entity_col, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_time_col", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine8time_col, METH_FASTCALL, NULL},
    {"_boltffi_live_engine_plan", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi10LiveEngine4plan, METH_FASTCALL, NULL},
    {"_boltffi_plan_release", (PyCFunction)boltffi_python_callable_wrapper_boltffi_release_class_13ringstate_ffi4Plan, METH_FASTCALL, NULL},
    {"_boltffi_plan_input_schema_ipc", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi4Plan16input_schema_ipc, METH_FASTCALL, NULL},
    {"_boltffi_plan_output_schema_ipc", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi4Plan17output_schema_ipc, METH_FASTCALL, NULL},
    {"_boltffi_plan_entity_col", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi4Plan10entity_col, METH_FASTCALL, NULL},
    {"_boltffi_plan_time_col", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi4Plan8time_col, METH_FASTCALL, NULL},
    {"_boltffi_plan_is_streaming", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi4Plan12is_streaming, METH_FASTCALL, NULL},
    {"_boltffi_plan_verify_lean", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi4Plan11verify_lean, METH_FASTCALL, NULL},
    {"_boltffi_stream_engine_release", (PyCFunction)boltffi_python_callable_wrapper_boltffi_release_class_13ringstate_ffi12StreamEngine, METH_FASTCALL, NULL},
    {"_boltffi_stream_engine_build", (PyCFunction)boltffi_python_callable_wrapper_boltffi_init_class_13ringstate_ffi12StreamEngine5build, METH_FASTCALL, NULL},
    {"_boltffi_stream_engine_compile", (PyCFunction)boltffi_python_callable_wrapper_boltffi_init_class_13ringstate_ffi12StreamEngine7compile, METH_FASTCALL, NULL},
    {"_boltffi_stream_engine_step", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine4step, METH_FASTCALL, NULL},
    {"_boltffi_stream_engine_input_schema_ipc", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine16input_schema_ipc, METH_FASTCALL, NULL},
    {"_boltffi_stream_engine_output_schema_ipc", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine17output_schema_ipc, METH_FASTCALL, NULL},
    {"_boltffi_stream_engine_entity_col", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine10entity_col, METH_FASTCALL, NULL},
    {"_boltffi_stream_engine_time_col", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine8time_col, METH_FASTCALL, NULL},
    {"_boltffi_stream_engine_plan", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine4plan, METH_FASTCALL, NULL},
    {"_boltffi_stream_engine_dumps", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine5dumps, METH_FASTCALL, NULL},
    {"_boltffi_stream_engine_loads", (PyCFunction)boltffi_python_callable_wrapper_boltffi_method_class_13ringstate_ffi12StreamEngine5loads, METH_FASTCALL, NULL},
    {"compile", (PyCFunction)boltffi_python_callable_wrapper_boltffi_function_13ringstate_ffi7compile, METH_FASTCALL, NULL},
    {"lsp_analyze", (PyCFunction)boltffi_python_callable_wrapper_boltffi_function_13ringstate_ffi11lsp_analyze, METH_FASTCALL, NULL},
    {"lsp_complete", (PyCFunction)boltffi_python_callable_wrapper_boltffi_function_13ringstate_ffi12lsp_complete, METH_FASTCALL, NULL},
    {"lsp_hover", (PyCFunction)boltffi_python_callable_wrapper_boltffi_function_13ringstate_ffi9lsp_hover, METH_FASTCALL, NULL},
    {"lsp_list_operators", (PyCFunction)boltffi_python_callable_wrapper_boltffi_function_13ringstate_ffi18lsp_list_operators, METH_FASTCALL, NULL},
    {"lsp_signature_help", (PyCFunction)boltffi_python_callable_wrapper_boltffi_function_13ringstate_ffi18lsp_signature_help, METH_FASTCALL, NULL},
    {NULL, NULL, 0, NULL}
};

static struct PyModuleDef boltffi_python_module = {
    PyModuleDef_HEAD_INIT,
    "_native",
    NULL,
    -1,
    boltffi_python_methods,
    NULL,
    NULL,
    NULL,
    boltffi_python_free_module
};

PyMODINIT_FUNC PyInit__native(void) {
    PyObject *module = PyModule_Create(&boltffi_python_module);
    if (module == NULL) {
        return NULL;
    }
    return module;
}