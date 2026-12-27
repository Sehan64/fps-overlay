#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

# Build the standalone, zero-private-dep cross-device compatibility probe.
# Output: target/probes/fps-overlay-compat (API 24+, links only libc/libdl/libz).
set -eu
cd "$(dirname "$0")/.."
NDK_BIN="${FPS_NDK_TOOLCHAIN:-$HOME/android-sdk/ndk/android-ndk-r30/toolchains/llvm/prebuilt/linux-aarch64}/bin"
NDK_CC="${NDK_CC:-$NDK_BIN/aarch64-linux-android24-clang}"
OUT=${2:-target/probes/fps-overlay-compat}
mkdir -p "$(dirname "$OUT")"
artifact=${1:-target/m6/aarch64-linux-android/release/fps-overlay}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 scripts/compat_manifest.py "$artifact" > "$tmp/compat_manifest.h"

"$NDK_CC" -O2 -Wall -Wextra -Werror -DFPS_NO_MAIN \
  -I"$tmp" -Wl,-z,max-page-size=16384 -o "$OUT" \
  probes/compat_probe.c resolver/fps_resolve.c \
  -ldl -lz

echo "== readelf -d $OUT"
readelf -d "$OUT" | grep -E 'NEEDED|RUNPATH|RPATH' || true
ls -lh "$OUT"
