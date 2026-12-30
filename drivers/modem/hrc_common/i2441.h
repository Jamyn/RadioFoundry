// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Test build 2 for issue 2441 only, not for merge. On one radio, reads of the HR_C6000's RX RAM (page 2) return some
// bits of the octet at address ^ 1. This build works around it, logs what it did and varies one condition at a time to
// find out why. Lines start with "q" (i2441.c).
#ifndef I2441_H
#define I2441_H

#ifndef ISSUE_2441
#define ISSUE_2441	0
#endif

#if ISSUE_2441
#include "hrc6000_dmr.h"

#define I2441_LABEL	"2441-test2"

// From the modem interrupts.
// A header, PI header or terminator just read from page 2: when its check fails, the raw burst decoded in its place
void i2441_payload(hrc6000_dmr_t *e, const hrc6000_rx_status_t *s, dmr_burst_t *nb);
// The tap's embedded LC at burst E (a dmr_emb_result_t), and each read of a tap field: settled or not
void i2441_tap(hrc6000_dmr_t *e, int result, const uint8_t lc[9]);
void i2441_tap_read(bool settled);
// An embedded LC taken from page 2, which has no check of its own: kept only when the tap or the call's LC agrees
void i2441_check(hrc6000_dmr_t *e, dmr_burst_t *b, bool given);
void i2441_burst(hrc6000_dmr_t *e, const hrc6000_rx_status_t *s, const dmr_burst_t *b, uint32_t tick, uint8_t dms);
// From the DMR task, at least every 10 ms
void i2441_poll(hrc6000_dmr_t *e);
// The platform's: a page read with about 1 us per half clock, the battery in mV, the modem interrupts on or off (on:
// false, and nothing done, when the radio left DMR meanwhile)
bool i2441_slow_read(void *ctx, const uint8_t *hdr, uint8_t hdr_len, uint8_t *rx, uint16_t len);
bool i2441_irq(bool on);
uint16_t i2441_mv(void);
#endif

#endif
