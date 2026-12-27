#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# SPDX-FileCopyrightText: 2026 Sehan64

"""Build the isolated M5p draw-only adapter and passive probe, without adb."""
import argparse

from build_draw import SDK33, build


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='download missing pinned sources')
    build(SDK33, fetch=parser.parse_args().fetch)
