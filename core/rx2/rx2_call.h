// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The call stack's settings for a DMR channel the second receiver's SoC is given (docs/spec/rx2-link.md 2.1). Portable:
// no RTOS, no board headers, so the host tests run what the receiver runs
#ifndef RX2_CALL_H
#define RX2_CALL_H

#include <stdint.h>
#include "hal_rx2.h"
#include "dmr/call/dmr_call.h"

// Plays calls to the talk group, the listen list or our ID. groups keeps the listen list: the call stack reads it for
// as long as the settings are used
void rx2_call_config(const rx2_tune_t *t, uint32_t groups[RX2_GROUPS], dmr_call_config_t *cfg);

#endif
