#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

# No device libraries, platform headers or shim. Keep the normal release intact.
set -eu
cd "$(dirname "$0")/.."
export CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER="$PWD/scripts/cc-ndk.sh"
cargo build --offline --locked --release --no-default-features --target aarch64-linux-android --target-dir target/m6/terminal
bin=target/m6/terminal/aarch64-linux-android/release/fps-overlay
PYTHONPATH=scripts python3 -B - "$bin" <<'PY'
from pathlib import Path
import sys
from loader_bundle import audit_launcher
audit_launcher(Path(sys.argv[1]))
PY
echo "terminal build: $bin"
