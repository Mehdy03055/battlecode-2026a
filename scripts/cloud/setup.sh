#!/usr/bin/env bash
# Prepare a Claude Code cloud session for the Sprint 2 work (branch claude/sprint2-cloud).
#   bash scripts/cloud/setup.sh
# Installs cambc 3.0.4 (engine 1.0.2), pre-fills its toolchain cache with curl (cambc's own TLS client rejects
# the certificate of the session's HTTPS proxy: "invalid peer certificate: UnknownIssuer"), refreshes the SDK
# (cambc init) and copies the pool maps of 21/10 (maps/pool-2026-10-21) to work/pool, where scripts/gauntlet.py
# looks for them. Safe to run twice.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
cd "$ROOT"

if ! command -v cambc >/dev/null 2>&1 || ! cambc --version | grep -q '^cambc 3\.'; then
  python3 -m pip install --upgrade cambc 2>&1 | tail -2 || pip install --break-system-packages --upgrade cambc 2>&1 | tail -2
fi
cambc --version

C="$HOME/.cache/cambc"
mkdir -p "$C"
if [ ! -x "$C/wasi-sdk-33/bin/clang++" ]; then
  echo "downloading wasi-sdk 33.0"
  curl -sSL https://github.com/WebAssembly/wasi-sdk/releases/download/wasi-sdk-33/wasi-sdk-33.0-x86_64-linux.tar.gz | tar -xz -C /tmp
  rm -rf "$C/wasi-sdk-33" && mv /tmp/wasi-sdk-33.0-x86_64-linux "$C/wasi-sdk-33"
fi
if [ ! -x "$C/cmake-3.31.8-linux-x86_64/bin/cmake" ]; then
  echo "downloading cmake 3.31.8"
  curl -sSL https://github.com/Kitware/CMake/releases/download/v3.31.8/cmake-3.31.8-linux-x86_64.tar.gz | tar -xz -C "$C"
fi
if [ ! -x "$C/ninja-1.12.1-linux-x86_64/ninja" ]; then
  echo "downloading ninja 1.12.1"
  mkdir -p "$C/ninja-1.12.1-linux-x86_64"
  curl -sSL -o /tmp/ninja-linux.zip https://github.com/ninja-build/ninja/releases/download/v1.12.1/ninja-linux.zip
  python3 -c "import zipfile; zipfile.ZipFile('/tmp/ninja-linux.zip').extractall('$C/ninja-1.12.1-linux-x86_64')"
  chmod +x "$C/ninja-1.12.1-linux-x86_64/ninja"
fi

# SDK 3.0.4 (adds heart_of_ruin, golem and ability_dash). Rewrites sdk/ and cambc.toml in this checkout:
# the platform compiles submissions with the new SDK anyway.
CAMBC_NO_UPDATE_CHECK=1 cambc init --yes 2>&1 | grep -v '^bots/' | tail -4 || true

mkdir -p work/pool
cp maps/pool-2026-10-21/*.map26a work/pool/
echo "pool: $(ls work/pool | wc -l) maps in work/pool"

# Smoke test: build the server bot and play one game.
export CAMBC_NO_UPDATE_CHECK=1
cambc build tune-ref --release 2>&1 | tail -1
cambc run tune-ref wolves-v68 --map work/pool/01elk_arena.map26a --release --log-limit 0 --out-dir /tmp/smoke 2>&1 | grep -E "wins|finished" | head -2
