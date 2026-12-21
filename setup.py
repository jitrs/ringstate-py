import sys

from setuptools import Extension, setup

extension_compile_args = (
    ["/std:c11", "/experimental:c11atomics"] if sys.platform == "win32" else []
)

native_lib = "ringstate_ffi.dll" if sys.platform == "win32" else "libringstate_ffi.so"

setup(
    name="ringstate",
    version="0.1.5",
    python_requires=">=3.11",
    packages=["ringstate", "_ringstate_native"],
    package_data={
        "ringstate": ["py.typed"],
        "_ringstate_native": ["py.typed", "*.pyi", native_lib],
    },
    ext_modules=[
        Extension(
            "_ringstate_native._native",
            sources=["_ringstate_native/_native.c"],
            extra_compile_args=extension_compile_args,
        ),
    ],
    zip_safe=False,
)
