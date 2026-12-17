# Python 3.14.11 build 101 for Linux x86-64 and Apple Silicon

These archives are conda-forge's Python 3.14.11 build 100 with CPython's
[3.14 fix for CVE-2026-147483](https://github.com/python/cpython/commit/03cc8bb1ea4d62d069124cebba437e2c7145021c).
`http.client` now refuses responses with conflicting `Content-Length` values.
They are maintained separately from conda-forge. Return to conda-forge once it
publishes a 3.14 build that contains the fix.

Only `lib/python3.14/http/client.py` and its bytecode differ from the source
archives. The build string and number changed, and the patch is in
`info/recipe/hirundo`. Interpreter binaries, dependencies and the exact
`libpython` pin are unchanged. [provenance.json](provenance.json) records the
source archives, their SHA-256 values, the patch and the recipe commit.

CPython's own `HeaderTests` from the fix commit pass on the Linux archive, and
the three new conflicting-length cases fail on build 100. The downstream archives
have SHA-256 checksums and no independent signature. Pin them by full commit ID
and SHA-256, and resolve `libpython` and other dependencies from conda-forge.
