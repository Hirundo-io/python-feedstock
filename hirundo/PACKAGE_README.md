# Python 3.14.11 build 102 for Linux x86-64, Linux ARM64 and Apple Silicon

These archives are conda-forge's Python 3.14.11 build 100 with two CPython 3.14
fixes:

- [CVE-2026-147483](https://github.com/python/cpython/commit/03cc8bb1ea4d62d069124cebba437e2c7145021c):
  `http.client` refuses responses with conflicting `Content-Length` values.
- [CVE-2026-19552](https://github.com/python/cpython/commit/e71fc0b3e4b3c65630396a0dab7ca347ccb6ef62):
  `ssl.get_server_certificate` checks the hostname when it gets `ca_certs`.

They are maintained separately from conda-forge. Return to conda-forge once it
publishes a 3.14 build that contains both fixes.

Only `lib/python3.14/http/client.py`, `lib/python3.14/ssl.py` and their bytecode
differ from the source archives. The build string and number changed, and the
patches are in `info/recipe/hirundo`. Interpreter binaries, dependencies and the
exact `libpython` pin are unchanged. [provenance.json](provenance.json) records
the source archives, their SHA-256 values, the patches and the recipe commit.

Each archive passed CPython's `HeaderTests` from the gh-163335 commit and a
hostname test for `ssl.get_server_certificate` on its native platform, and build
100 failed the new checks. The archives have SHA-256 checksums and no independent
signature. Pin them by full commit ID and SHA-256, and resolve `libpython` and
other dependencies from conda-forge.
