// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

#pragma once
#include <stddef.h>
#include <stdbool.h>
#include <stdint.h>

bool fps_module_matches(unsigned index, const uint8_t *data, size_t length);

// Main thread only, before Binder startup. A null result means all required
// direct imports were observed in the matching system libraries on disk.
// The report and any error are borrowed until the next call.
const char *fps_attest(unsigned variant);
const char *fps_attest_report(void);
