#!/usr/bin/env bash
# Install a rebuilt archive beside conda-forge build 100 and run CPython's HTTP header tests.
# Usage: check.sh SUBDIR ARCHIVE
set -euo pipefail
subdir=$1
archive=$(realpath "$2")
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

install() {
  local name=$1 spec=$2
  mkdir -p "$work/$name"
  cat > "$work/$name/pixi.toml" <<TOML
[workspace]
name = "$name"
channels = ["conda-forge"]
platforms = ["$subdir"]

[dependencies]
python = $spec
TOML
  pixi install --manifest-path "$work/$name/pixi.toml" >/dev/null
  echo "$work/$name/.pixi/envs/default/bin/python"
}

patched=$(install patched "{ path = \"$archive\" }")
original=$(install original '{ version = "==3.14.11", build-number = "==100" }')
cp "$here/tests/test_httplib.py" "$work/"
cd "$work"
"$patched" -c 'import platform, sys; print(sys.version, platform.machine())'
"$patched" -m unittest -v test_httplib.HeaderTests
if "$original" -m unittest test_httplib.HeaderTests.test_inconsistent_content_lengths_refused 2>/dev/null; then
  echo "build 100 unexpectedly accepted conflicting Content-Length values" >&2
  exit 1
fi
echo "build 100 accepts conflicting Content-Length values; build 101 refuses them"
