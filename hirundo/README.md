# Python 3.14.11 with fixes for CVE-2026-147483 and CVE-2026-19552

This branch rebuilds conda-forge's Python 3.14.11 build 100 for Linux x86-64,
Linux ARM64 and Apple Silicon as build 102. It applies two CPython 3.14 fixes:

- [gh-163335](https://github.com/python/cpython/commit/03cc8bb1ea4d62d069124cebba437e2c7145021c)
  (CVE-2026-147483): `http.client` refuses responses with conflicting
  `Content-Length` values.
- [gh-161503](https://github.com/python/cpython/commit/e71fc0b3e4b3c65630396a0dab7ca347ccb6ef62)
  (CVE-2026-19552): `ssl.get_server_certificate` checks the hostname when it
  gets `ca_certs`. Only the `Lib/ssl.py` part of the commit is applied.

The next CPython 3.14 release includes both, and conda-forge builds should
replace these archives once they ship them.

`repack.py` downloads the conda-forge archive, checks its SHA-256, applies the
patches in `patches/` and regenerates the patched modules' bytecode. It updates
`info/paths.json` and the build string, and copies the patches to
`info/recipe/hirundo`. Every other file, including the interpreter and its
`libpython` pin, stays byte-identical.

```bash
for subdir in linux-64 linux-aarch64 osx-arm64; do
  pixi exec -s python==3.14.11 -s conda-package-handling -s patch -- \
    python -I hirundo/repack.py --subdir "$subdir" --out dist
done
pixi exec -s python==3.14.11 -s conda-package-handling -- python -E -s hirundo/stage.py --dist dist --out staged
```

`check.sh` installs a rebuilt archive beside build 100 on its native platform.
It runs `tests/test_httplib.py`, CPython's test module from the gh-163335 commit,
and `tests/test_ssl_hostname.py`, which serves CPython's `localhost` test
certificate. `HeaderTests` and both hostname tests pass on build 102. Build 100
accepts conflicting lengths and returns the certificate for `127.0.0.1`.
