// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Test build for issue 2441 only, not for merge: records how a received call's link control (LC) was read from the
// HR_C6000, so a wrong talkgroup can be traced to the read, the chip or the air. Lines start with "q" (i2441.c).
#ifndef I2441_H
#define I2441_H

#ifndef ISSUE_2441
#define ISSUE_2441	0
#endif

#if ISSUE_2441
#include "hrc6000_dmr.h"

#define I2441_LABEL	"2441-test1"

// From the modem interrupts: a burst taken (after the driver's own reads), a timeslot interrupt
void i2441_burst(hrc6000_dmr_t *e, const hrc6000_rx_status_t *s, const dmr_burst_t *b, uint32_t tick, uint8_t dms);
void i2441_tick(hrc6000_dmr_t *e);
// From the DMR task, at least every 10 ms
void i2441_poll(hrc6000_dmr_t *e);
// The platform's: a page read with about 1 us per half clock
bool i2441_slow_read(void *ctx, const uint8_t *hdr, uint8_t hdr_len, uint8_t *rx, uint16_t len);
void i2441_clock(uint32_t k[3]);	// the core clock in Hz, RCC CR and CFGR
#endif

#endif
