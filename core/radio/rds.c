// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// RDS / RBDS group decoder (rds.h; docs/spec/airband-and-broadcast.md 4.7)
#include "config.h"

#if CONFIG_BCAST_RDS	// the whole file
#include <string.h>
#include "radio/rds.h"

#define RT_END		0x0Du	// RadioText ends here when shorter than its 64 (32) characters

// A new PI counts after this many groups in a row: soon when none is known, but only after about a second when one is,
// because receivers pass damaged groups as good ones and a change clears the name and the text
#define PI_FIRST	3u
#define PI_CHANGE	12u

void rds_reset(rds_t *r)
{
	uint8_t serial = r->info.rt_serial;	// goes on, so the next station's text counts as a new one
	memset(r, 0, sizeof(*r));
	r->info.rt_serial = serial;
}

// One segment (1 or 2 blocks of 2 characters) of a text of size characters. A block C or D isn't graded, so a segment
// is taken into text only when it arrives the same twice in a row. Once text is whole it goes to out without its
// trailing spaces, and a change of one segment starts a new text, so out never mixes two: stations send words in turn
// as their name. Only RadioText (rt) has an end mark. True when out changed
static bool take_segment(char *out, char *text, uint16_t *heard, unsigned size, unsigned seg, const uint16_t *blk,
	unsigned blocks, bool rt)
{
	// What was heard last is kept as 16 bits: the block itself, or a check of the two
	uint16_t h = blk[0];
	if (blocks == 2) {
		h ^= (uint16_t)((blk[1] << 5) | (blk[1] >> 11));
	}
	if (heard[seg] != h) {
		heard[seg] = h;
		return false;
	}
	// The standard's characters are ASCII from 0x20 to 0x7E, bar a few symbols. The fonts have no glyph for the rest
	char c[4], *at = text + seg * blocks * 2u;
	for (unsigned i = 0; i < blocks * 2u; i++) {
		unsigned u = (i & 1u) != 0 ? blk[i / 2u] & 0xFFu : blk[i / 2u] >> 8;
		c[i] = (char)(u >= 0x7Fu ? '?' : u < 0x20u && !(rt && u == RT_END) ? ' ' : u);
	}
	if (*at != 0 && memcmp(at, c, blocks * 2u) != 0) {
		memset(text, 0, size);
	}
	memcpy(at, c, blocks * 2u);
	unsigned n = 0;
	while (n < size && text[n] != 0 && text[n] != RT_END) {
		n++;
	}
	if (n < size && text[n] == 0) {
		return false;	// 0: a segment not taken yet
	}
	while (n > 0 && text[n - 1] == ' ') {
		n--;
	}
	if (memcmp(out, text, n) == 0 && out[n] == 0) {
		return false;
	}
	memcpy(out, text, n);
	out[n] = 0;
	return true;
}

// The program identification in block A. False: the group is another station's than the one shown
static bool take_pi(rds_t *r, uint16_t pi)
{
	if (pi == r->info.pi) {
		r->pi_run = 0;
		return true;
	}
	if (pi != r->pi_cand) {
		r->pi_cand = pi;
		r->pi_run = 0;
	}
	if (++r->pi_run < (r->info.pi != 0 ? PI_CHANGE : PI_FIRST)) {
		return r->info.pi == 0;	// the text builds while the first PI is confirmed
	}
	if (r->info.pi != 0) {
		rds_reset(r);	// none of the old station's text is the new one's
	}
	r->info.pi = pi;
	return true;
}

bool rds_group(rds_t *r, const uint16_t blk[4], uint8_t err_a, uint8_t err_b)
{
	if (err_b > RDS_ERR_SMALL) {
		return false;	// the group type itself is in doubt
	}
	uint16_t old_pi = r->info.pi;
	if (err_a > RDS_ERR_SMALL ? r->info.pi != 0 && r->pi_run != 0 : !take_pi(r, blk[0])) {
		return false;	// another station's, or perhaps so: no PI while another one is being counted
	}
	bool changed = r->info.pi != old_pi;
	// Block B: group type b15:12, version b11 (1 = B), TP b10, PTY b9:5; then per group type
	unsigned b = blk[1], type = b >> 12;
	r->info.groups++;
	r->info.tp = (b >> 10) & 1u;
	r->info.pty = (b >> 5) & 0x1Fu;
	if (type == 0) {	// the name: TA b4, segment b1:0, its characters in block D
		r->info.ta = (b >> 4) & 1u;
		changed |= take_segment(r->info.ps, r->ps_text, r->ps_heard, RDS_PS_LEN, b & 3u, blk + 3, 1, false);
	} else if (type == 2) {	// RadioText: text A/B flag b4, segment b3:0, its characters in C and D (2B: in D)
		uint8_t kind = (b >> 4) & 0x81u;	// the version and the A/B flag: another one starts a new text
		if (kind != r->rt_kind) {
			r->rt_kind = kind;
			memset(r->rt_heard, 0, sizeof r->rt_heard);
			memset(r->rt_text, 0, sizeof r->rt_text);
		}
		unsigned blocks = (kind & 0x80u) != 0 ? 1 : 2;
		if (take_segment(r->info.rt, r->rt_text, r->rt_heard, blocks * 32u, b & 0xFu, blk + 4 - blocks, blocks,
		    true)) {
			r->info.rt_serial++;
			changed = true;
		}
	}
	return changed;
}

#endif	// CONFIG_BCAST_RDS
