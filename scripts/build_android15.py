#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Build the isolated M5k draw-only adapter and passive probe, without adb."""
from build_draw import SDK35, build


if __name__ == '__main__':
    build(SDK35)
