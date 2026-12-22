// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// RDS / RBDS group decoder (CONFIG_BCAST_RDS; docs/spec/airband-and-broadcast.md 4.7). From the public standard
// (IEC 62106 / EN 50067; RBDS is NRSC-4 in the Americas, the same groups). The broadcast receiver chip does the
// demodulation, block sync and error correction; this takes its groups of four 16-bit blocks and keeps what a
// listener reads: the program identification, the program service name (groups 0A / 0B) and RadioText (2A / 2B).
//
// The chip reports errors for blocks A and B only, so a character is taken only when the same segment arrives twice
// with the same text: a wrong block C or D rarely repeats. Pure: no RTOS, no hardware; one caller.
#ifndef RDS_H
#define RDS_H

#include <stdint.h>
#include <stdbool.h>

#define RDS_PS_LEN	8	// program service name
#define RDS_RT_LEN	64	// RadioText (2A; 2B carries 32)

// Block error levels as the chip reports them
enum { RDS_ERR_NONE = 0, RDS_ERR_SMALL = 1, RDS_ERR_LARGE = 2, RDS_ERR_BAD = 3 };

// What the station sends, as the screen and the debug link read it. Text is printable ASCII, NUL terminated, trailing
// spaces dropped; empty until it has been received whole
typedef struct {
	uint16_t pi;			// program identification, 0 = none yet
	uint8_t pty;			// program type 0..31 (its name differs between RDS and RBDS)
	bool tp;			// traffic program
	bool ta;			// traffic announcement now
	char ps[RDS_PS_LEN + 1];
	char rt[RDS_RT_LEN + 1];
	uint8_t rt_serial;		// goes up with each change of rt
	uint16_t groups;		// groups taken from this station (wraps), for the debug link
} rds_info_t;

typedef struct {
	rds_info_t info;
	uint16_t pi_cand;		// another PI than info.pi, heard in the last pi_run groups
	uint8_t pi_run;
	uint8_t rt_kind;		// the RadioText being received: b7 in 2B groups, b0 its A/B flag
	// Per segment, what arrived last (take_segment); then the characters taken, 0 = not yet
	uint16_t ps_heard[RDS_PS_LEN / 2], rt_heard[RDS_RT_LEN / 4];
	char ps_text[RDS_PS_LEN], rt_text[RDS_RT_LEN];
} rds_t;

// Forget everything (a new frequency, the receiver off)
void rds_reset(rds_t *r);
// One group from the receiver: blocks A, B, C, D and the error levels of A and B (RDS_ERR_*). True when something shown
// changed (the PI, the name or the RadioText, not the flags or the group count)
bool rds_group(rds_t *r, const uint16_t blk[4], uint8_t err_a, uint8_t err_b);

#endif
