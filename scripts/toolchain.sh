#!/usr/bin/env bash
# Source this file from a non-root Linux x86_64 shell.
set -eu
export SP_CAD="${SP_CAD:-$HOME/.local/share/siliconproof/oss-cad-suite}"
if [ "$(id -u)" = 0 ] || [ "$(uname -sm)" != "Linux x86_64" ]; then
  echo "Use an unprivileged Linux x86_64 account" >&2
  return 1
fi
if [ ! -x "$SP_CAD/bin/yosys" ]; then
  mkdir -p "$SP_CAD"
  (
    cd "$SP_CAD"
    curl -fL --retry 3 -o bundle.tgz https://github.com/YosysHQ/oss-cad-suite-build/releases/download/2026-12-11/oss-cad-suite-linux-x64-20261211.tgz
    echo '3785d19e74ea2fece2366f6778c313aef08910e5097d9f685ace2b5ab90dcfa9  bundle.tgz' | sha256sum -c -
    tar xzf bundle.tgz --strip-components=1
  )
fi
export PATH="$PATH:$SP_CAD/bin"
bwrap --unshare-all --ro-bind /usr /usr --symlink usr/lib lib --symlink usr/lib64 lib64 /usr/bin/true
yosys -V
sby --version
