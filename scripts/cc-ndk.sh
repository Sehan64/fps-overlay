#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

set -eu
toolchain="${FPS_NDK_TOOLCHAIN:-$HOME/android-sdk/ndk/android-ndk-r30/toolchains/llvm/prebuilt/linux-aarch64}"
exec "$toolchain/bin/aarch64-linux-android30-clang" "$@"
