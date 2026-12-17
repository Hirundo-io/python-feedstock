# Python 3.14.11 with the CVE-2026-147483 fix

This branch rebuilds conda-forge's Python 3.14.11 build 100 for Linux x86-64 and
Apple Silicon as build 101. It applies CPython's
[3.14 fix for gh-163335](https://github.com/python/cpython/commit/03cc8bb1ea4d62d069124cebba437e2c7145021c),
which makes `http.client` refuse responses with conflicting `Content-Length`
values. The next CPython 3.14 release includes it, and conda-forge builds should
replace these archives once they ship it.

`repack.py` downloads the conda-forge archive, checks its SHA-256, applies
`patches/gh-163335-http-client.patch` and regenerates that module's bytecode. It
updates `info/paths.json` and the build string, and copies the patch to
`info/recipe/hirundo`. Every other file, including the interpreter and its
`libpython` pin, stays byte-identical.

```bash
for subdir in linux-64 osx-arm64; do
  pixi exec -s python==3.14.11 -s conda-package-handling -s patch -- \
    python -I hirundo/repack.py --subdir "$subdir" --out dist
done
pixi exec -s python==3.14.11 -s conda-package-handling -- python -E -s hirundo/stage.py --dist dist --out staged
```

`tests/test_httplib.py` is CPython's test module from the same commit. Run it from
its own directory with the rebuilt interpreter. `HeaderTests` pass on build 101
and its three new conflicting-length cases fail on build 100. The package omits
`test.ssl_servers`, so five HTTPS tests cannot import on either build.
