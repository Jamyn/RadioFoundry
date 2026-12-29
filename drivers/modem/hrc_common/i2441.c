// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Test build for issue 2441 (i2441.h). The driver's own reads stay first and unchanged; everything here comes after.
//
// Lines (all values hex unless said otherwise; LC = page 2's 9 octets):
//   q0 <label> clk <Hz> cr cfgr                    once at start, then the self test (the MCU's clock registers):
//   qR <reg> <16 octets>                           page 4 as read, by 16
//   qD n / s <reg> <first>><again>, then the counts  page 4 read again, normal and slow: octets that differ (decimal)
//   qQ <i> n<bad> s<bad> of 32 [first wrong]       pattern i written to the TX RAM and read back 32 times (page 6)
//   qH / qP / qT: header, PI header, terminator: q<kind> @<tick> <51><52> d<ms> t<slot> k<check> <12 octets>
//   qW <kind><area> <36 octets>                    ... the raw burst in each receive area
//   qF @<tick> <51><52> d<ms> t<slot> v<valid> g<given> e<EVM low>-<high> k<tap> <the driver's LC>
//   qN / qS / qB / qM <LC>                         read again at once: normal, slow, octet by octet, normal (if different)
//   q1 / q2 / q3 / q4 <LC>                         read 1, 10, 30 and 50 ms later (if different from the driver's)
//   qE <4 x 6 octets>                              the raw EMB fields of B-E (when changed); qL <LC> what they decode to
//   qC +<ms> <LC>                                  page 2 changing, superframes 3 and 4 of a call
//   q= <n>                                         superframes the same as the last one logged
//   qZ ... qY ... qX ...                           the call's totals, page 2 at rest, wrong bits by position
// check / tap: 0 good, 1 corrected (header) or bad checksum (tap), 2 not decodable, 3 fragments missing
#include "i2441.h"
#if ISSUE_2441
#include <string.h>
#include "debuglink/dlog.h"
#include "dmr/call/dmr_call.h"
#include "dmr/call/dmr_lc.h"
#include "dmr/fec/dmrFec.h"

#define N		9u	// an LC
#define QN		4u
#define DETAIL_MAX	10u	// superframes logged in full in a call; the totals count all
#define RAW_MAX		2u	// raw headers a call
#define CHANGES_MAX	12u
#define END_US		1200000u
#define TEST_AT_US	4000000u
#define EVM_REG		0x0Fu

typedef struct {
	char kind;	// F, H, P (PI header), T
	uint8_t r51, r52, dms, given, valid, fok, evm_lo, evm_hi;
	int8_t ts;
	bool raw_ok;
	uint32_t tick, us;
	uint8_t drv[12], n1[12], slow[12], byt[12], n2[12];
	uint8_t frag[4][6];
	uint8_t raw[2][36];
} rec_t;

static rec_t q[QN];
static volatile uint8_t q_in, q_out;
static volatile uint32_t q_lost;

// --- Interrupt side ---

static uint8_t frag[4][6], frag_ok, last_f[2][6], raw_n, evm_lo = 0xFF, evm_hi;
static volatile uint32_t burst_us;	// the last burst taken
static volatile bool heard;

static uint32_t now(hrc6000_dmr_t *e)
{
	return e->ops->now_us(e->ops->ctx);
}

// Time since the last burst; its interrupt may come between the two reads
static uint32_t quiet_us(hrc6000_dmr_t *e)
{
	uint32_t from = burst_us;
	return now(e) - from;
}

static bool p2(hrc6000_dmr_t *e, uint8_t at, uint8_t *buf, uint8_t n)
{
	return hrc_read_burst(e->dev, HRC_PAGE_DATA, at, buf, n);
}

static void slow(hrc6000_dmr_t *e, uint8_t page, uint8_t at, uint8_t *buf, uint8_t n)
{
	uint8_t hdr[2] = { (uint8_t)(0x80u | page), at };
	(void)i2441_slow_read(e->dev->bus->ctx, hdr, 2, buf, n);
}

void i2441_tick(hrc6000_dmr_t *e)
{
	uint8_t v;
	if (e->running && e->rx_any && e->tx_state == 0u && hrc_read(e->dev, HRC_PAGE_SYS, EVM_REG, &v)) {
		evm_lo = v < evm_lo ? v : evm_lo;
		evm_hi = v > evm_hi ? v : evm_hi;
	}
}

// Bursts B-E: the EMB field of the area that changed and whose LCSS fits
static void fragment(hrc6000_dmr_t *e, uint8_t idx)
{
	const hrc_chip_t *chip = hrc_chip(e->dev);
	int pick = -1;
	uint8_t f[2][6];

	if (idx == 1u) {
		frag_ok = 0;
	}
	for (int a = 0; a < 2; a++) {
		uint8_t cc, lcss;
		bool pi;
		uint8_t at = (uint8_t)(chip->tap_addr[a] + chip->tap_field);
		slow(e, HRC_PAGE_DATA, at, f[a], 6);	// the reference: not over the fast read under test
		bool fresh = memcmp(f[a], last_f[a], 6) != 0;
		memcpy(last_f[a], f[a], 6);
		if (fresh && dmrFecEmbDecode((uint16_t)((uint16_t)f[a][0] << 8 | f[a][5]), &cc, &pi, &lcss) >= 0 &&
		    lcss == dmr_emb_lcss(idx)) {
			pick = a;
		}
	}
	if (pick >= 0) {
		memcpy(frag[idx - 1u], f[pick], 6);
		frag_ok |= (uint8_t)(1u << (idx - 1u));
	}
}

void i2441_burst(hrc6000_dmr_t *e, const hrc6000_rx_status_t *s, const dmr_burst_t *b, uint32_t tick, uint8_t dms)
{
	char kind;

	if (e->tx_state != 0u) {
		return;
	}
	burst_us = now(e);
	heard = true;
	switch (s->kind) {
	case DMR_BURST_VOICE:
		if (s->voice_index >= 1u && s->voice_index <= 4u) {
			fragment(e, s->voice_index);
		}
		if (s->voice_index != 5u) {
			return;
		}
		kind = 'F';
		break;
	case DMR_BURST_VOICE_LC_HEADER: kind = 'H'; break;
	case DMR_BURST_PI_HEADER: kind = 'P'; break;
	case DMR_BURST_TERMINATOR_LC: kind = 'T'; break;
	default: return;
	}
	uint8_t in = q_in;
	if ((uint8_t)(in - q_out) >= QN) {
		q_lost++;
		return;
	}
	rec_t *r = &q[in % QN];
	uint8_t n = kind == 'F' ? N : 12u;
	memset(r, 0, sizeof(*r));
	r->kind = kind;
	r->r51 = e->st.last_r51;
	r->r52 = e->raw_r52;
	r->dms = dms;
	r->ts = b->ts;
	r->tick = tick;
	r->us = burst_us;
	r->valid = b->lc_valid;
	r->given = e->lc_given;
	memcpy(r->drv, kind == 'F' ? b->lc : b->payload, n);
	// Normal, slow, octet by octet, normal: a wrong read that only the slow one corrects is the bus, one that the
	// last corrects too is time
	(void)p2(e, 0, r->n1, n);
	slow(e, HRC_PAGE_DATA, 0, r->slow, n);
	for (uint8_t i = 0; i < n; i++) {
		(void)hrc_read(e->dev, HRC_PAGE_DATA, i, &r->byt[i]);
	}
	(void)p2(e, 0, r->n2, n);
	if (kind == 'F') {
		memcpy(r->frag, frag, sizeof(r->frag));
		r->fok = frag_ok;
		frag_ok = 0;
		raw_n = 0;
	} else if (kind != 'T' && raw_n < RAW_MAX + (kind == 'P' ? 1u : 0u)) {
		raw_n++;
		r->raw_ok = p2(e, hrc_chip(e->dev)->tap_addr[0], r->raw[0], 36) &&
			    p2(e, hrc_chip(e->dev)->tap_addr[1], r->raw[1], 36);
	}
	r->evm_lo = evm_lo;
	r->evm_hi = evm_hi;
	evm_lo = 0xFF;
	evm_hi = 0;
	q_in = (uint8_t)(in + 1u);
}

// --- Task side ---

enum { V_DRV, V_N1, V_SLOW, V_BYT, V_N2, V_1, V_10, V_30, V_50, V_COUNT };
static const uint16_t later_ms[4] = { 1, 10, 30, 50 };
static const char vname[V_COUNT] = { 'D', 'N', 'S', 'B', 'M', '1', '2', '3', '4' };

static struct {
	bool on, open;		// a call; a superframe waiting for its later reads
	rec_t r;
	uint8_t later[4][N];
	uint8_t later_n;
	uint8_t hdr[N];		// the call's LC from a header whose parity held
	bool hdr_ok;
	uint16_t sf, detail, same, changes;
	uint16_t bad[V_COUNT], cmp;	// reads that differ from the reference, superframes with one
	uint16_t dif[V_COUNT];		// reads that differ from the driver's
	uint16_t tap[4];
	uint8_t lost[72], gained[72];
	uint8_t last_drv[N], last_frag[4][6];
	bool last_any;
	uint8_t seen[N];	// page 2 as last seen (qC)
	uint8_t dms_lo, dms_hi;
	uint32_t t_f;
} c;
static uint8_t test_step;
static uint16_t test_i;
static uint32_t t_start;
static uint8_t regs[256];

static void hex(char *out, const uint8_t *in, uint8_t n)
{
	static const char d[] = "0123456789ABCDEF";
	for (uint8_t i = 0; i < n; i++) {
		*out++ = d[in[i] >> 4];
		*out++ = d[in[i] & 15u];
	}
	*out = '\0';
}

static void put_lc(char name, const uint8_t *lc)
{
	char h[2 * N + 1];
	hex(h, lc, N);
	dlog("q%c %s", name, h);
}

static uint8_t tap_decode(const rec_t *r, uint8_t lc[N])
{
	uint8_t bits[16];
	if (r->fok != 0x0Fu) {
		return 3;
	}
	for (int i = 0; i < 4; i++) {
		memcpy(&bits[4 * i], &r->frag[i][1], 4);
	}
	dmr_emb_result_t d = dmr_emb_lc_decode(bits, lc);
	return d == DMR_EMB_LC ? 0 : d == DMR_EMB_LC_BAD_CS ? 1 : 2;
}

static void same_flush(void)
{
	if (c.same != 0u) {
		dlog("q= %u", c.same);
		c.same = 0;
	}
}

// The superframe's reads are all in: count them against the reference, log it unless it is the last one again
static void f_close(void)
{
	const rec_t *r = &c.r;
	uint8_t tap[N];
	uint8_t k = tap_decode(r, tap);
	const uint8_t *ref = k == 0 ? tap : c.hdr_ok ? c.hdr : NULL;
	const uint8_t *v[V_COUNT] = { r->drv, r->n1, r->slow, r->byt, r->n2, c.later[0], c.later[1], c.later[2], c.later[3] };
	bool differ = false;

	c.open = false;
	c.tap[k]++;
	c.dms_lo = r->dms < c.dms_lo ? r->dms : c.dms_lo;
	c.dms_hi = r->dms > c.dms_hi ? r->dms : c.dms_hi;
	uint8_t have = (uint8_t)(V_1 + c.later_n);
	for (uint8_t i = 0; i < have; i++) {
		if (memcmp(v[i], r->drv, N) != 0) {
			differ = true;
			c.dif[i]++;
		}
		// An alias or GPS block is no copy of the header's LC
		if (ref != NULL && (k == 0 || dmr_lc_is_voice(r->drv))) {
			c.bad[i] += memcmp(v[i], ref, N) != 0;
		}
	}
	if (ref != NULL && (k == 0 || dmr_lc_is_voice(r->drv))) {
		c.cmp++;
		for (uint8_t i = 0; i < 72u; i++) {
			uint8_t m = (uint8_t)(0x80u >> (i & 7u)), want = ref[i / 8u] & m, got = r->n1[i / 8u] & m;
			if (want != got) {
				uint8_t *p = want != 0u ? &c.lost[i] : &c.gained[i];
				*p = *p < 255u ? (uint8_t)(*p + 1u) : *p;
			}
		}
		differ |= memcmp(r->drv, ref, N) != 0;
	}
	bool frags = !c.last_any || memcmp(c.last_frag, r->frag, sizeof(c.last_frag)) != 0;
	if (!differ && !frags && k == 0 && memcmp(c.last_drv, r->drv, N) == 0) {
		c.same++;
		return;
	}
	if (c.detail >= DETAIL_MAX) {
		return;
	}
	c.detail++;
	same_flush();
	char h[49];
	hex(h, r->drv, N);
	dlog("qF @%u %02X%02X d%u t%d v%u g%u e%u-%u k%u %s", (unsigned)r->tick, r->r51, r->r52, r->dms, r->ts, r->valid,
	     r->given, r->evm_lo, r->evm_hi, k, h);
	for (uint8_t i = V_N1; i < have; i++) {
		if (memcmp(v[i], r->drv, N) != 0) {
			put_lc(vname[i], v[i]);
		}
	}
	if (frags) {
		hex(h, &r->frag[0][0], 24);
		dlog("qE %x %s", r->fok, h);
	}
	if (k <= 1u && memcmp(tap, r->drv, N) != 0) {
		put_lc('L', tap);
	}
	memcpy(c.last_drv, r->drv, N);
	memcpy(c.last_frag, r->frag, sizeof(c.last_frag));
	c.last_any = true;
}

static void later_reads(hrc6000_dmr_t *e)
{
	uint8_t lc[N];
	uint32_t ms = (now(e) - c.r.us) / 1000u;

	if (c.open && c.later_n < 4u && ms >= later_ms[c.later_n] && p2(e, 0, lc, N)) {
		// A pass that came late stands for the last time due
		do {
			memcpy(c.later[c.later_n++], lc, N);
		} while (c.later_n < 4u && ms >= later_ms[c.later_n]);
	}
	if (c.open && c.later_n == 4u) {
		f_close();
	}
	if ((c.sf == 3u || c.sf == 4u) && !c.open && c.changes < CHANGES_MAX && p2(e, 0, lc, N) && memcmp(lc, c.seen, N) != 0) {
		char h[2 * N + 1];
		memcpy(c.seen, lc, N);
		c.changes++;
		hex(h, lc, N);
		dlog("qC +%u %s", (unsigned)ms, h);
	}
}

static void call_begin(void)
{
	memset(&c, 0, sizeof(c));
	c.on = true;
	c.dms_lo = 255;
	dlog("q> call");
}

static void header(const rec_t *r)
{
	char h[73];
	uint8_t lc[N], k;

	if (r->kind == 'P') {
		k = dmr_crc16_ok(r->drv, DMR_CRC_MASK_PI) ? 0 : 2;
	} else {
		int d = dmr_lc_decode_full(r->drv, r->kind == 'H' ? DMR_RS_MASK_VOICE_HEADER : DMR_RS_MASK_TERMINATOR, lc);
		k = d == 0 ? 0 : d > 0 ? 1 : 2;
		// The reference from the slow read when that one holds
		uint8_t from_slow[N];
		if (dmr_lc_decode_full(r->slow, r->kind == 'H' ? DMR_RS_MASK_VOICE_HEADER : DMR_RS_MASK_TERMINATOR,
				       from_slow) == 0) {
			memcpy(lc, from_slow, N);
			d = 0;
		}
		if (d >= 0 && dmr_lc_is_voice(lc)) {
			memcpy(c.hdr, lc, N);
			c.hdr_ok = true;
		}
	}
	hex(h, r->drv, 12);
	dlog("q%c @%u %02X%02X d%u t%d e%u-%u k%u %s", r->kind, (unsigned)r->tick, r->r51, r->r52, r->dms, r->ts, r->evm_lo,
	     r->evm_hi, k, h);
	const uint8_t *v[4] = { r->n1, r->slow, r->byt, r->n2 };
	for (uint8_t i = 0; i < 4u; i++) {
		if (memcmp(v[i], r->drv, 12) != 0) {
			hex(h, v[i], 12);
			dlog("q%c %s", vname[V_N1 + i], h);
		}
	}
	for (uint8_t a = 0; r->raw_ok && a < 2u; a++) {
		hex(h, r->raw[a], 36);
		dlog("qW%c%u %s", r->kind, a, h);
	}
}

static void put_bits(const char *what, const uint8_t n[72])
{
	for (uint8_t i = 0; i < 72u; i++) {
		if (n[i] != 0u) {
			dlog("qX %s octet %u bit %u: %u", what, i / 8u, 7u - (i & 7u), n[i]);
		}
	}
}

static void call_end(hrc6000_dmr_t *e)
{
	uint8_t first[12], again[12];
	uint8_t bad_n = 0, bad_s = 0;
	char h[25];

	if (c.open) {
		f_close();
	}
	same_flush();
	const uint16_t *b = c.bad;
	dlog("qZ sf %u ref %u bad D%u N%u S%u B%u M%u 1:%u 2:%u 3:%u 4:%u", c.sf, c.cmp, b[0], b[1], b[2], b[3], b[4], b[5],
	     b[6], b[7], b[8]);
	b = c.dif;
	dlog("qZ not as D: N%u S%u B%u M%u 1:%u 2:%u 3:%u 4:%u", b[1], b[2], b[3], b[4], b[5], b[6], b[7], b[8]);
	dlog("qZ tap good %u cs %u no %u part %u d%u-%u lost %u", c.tap[0], c.tap[1], c.tap[2], c.tap[3], c.dms_lo, c.dms_hi,
	     (unsigned)q_lost);
	put_bits("lost", c.lost);
	put_bits("gained", c.gained);
	// Page 2 at rest: nothing rewrites it now
	slow(e, HRC_PAGE_DATA, 0, first, 12);
	for (uint8_t i = 0; i < 16u; i++) {
		(void)p2(e, 0, again, 12);
		bad_n += memcmp(first, again, 12) != 0;
		slow(e, HRC_PAGE_DATA, 0, again, 12);
		bad_s += memcmp(first, again, 12) != 0;
	}
	hex(h, first, 12);
	dlog("qY rest %s differ n%u s%u of 16", h, bad_n, bad_s);
	const hrc6000_dmr_stats_t *m = &e->st;
	dlog("qY crc %u oos %u stale %u jump %u fix %u low %u", (unsigned)m->rx_crc_voice, (unsigned)m->rx_out_of_step,
	     (unsigned)m->rx_stale, (unsigned)m->rx_seq_jump, (unsigned)m->rx_seq_fix, (unsigned)m->sys_at_tick);
	dlog("qY rs %u %u %u %u %u %u %u %u %u", (unsigned)m->rs_why[0], (unsigned)m->rs_why[1], (unsigned)m->rs_why[2],
	     (unsigned)m->rs_why[3], (unsigned)m->rs_why[4], (unsigned)m->rs_why[5], (unsigned)m->rs_why[6],
	     (unsigned)m->rs_why[7], (unsigned)m->rs_why[8]);
	dmr_call_stats_t s;
	dmr_call_get_stats(&s);
	dlog("qY calls %u late %u pi %u rssi %d", (unsigned)s.rx_calls, (unsigned)s.rx_late_entries, (unsigned)s.rx_pi_headers,
	     dmr_call_view()->rssi_dbm);
	c.on = false;
}

// Once, with the channel quiet. One short step a pass
static const uint8_t pattern[6][N] = {
	{ 0x00, 0x00, 0x00, 0x00, 0x00, 0x64, 0x00, 0x03, 0xE9 }, { 0x00, 0x00, 0x00, 0x07, 0x07, 0x07, 0x00, 0x03, 0xE9 },
	{ 0x00, 0x00, 0x00, 0x00, 0x00, 0xFF, 0x00, 0x03, 0xE9 }, { 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF },
	{ 0xAA, 0x55, 0xAA, 0x55, 0xAA, 0x55, 0xAA, 0x55, 0xAA }, { 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x01 },
};

static void self_test(hrc6000_dmr_t *e)
{
	uint8_t v[16];
	char h[2 * 16 + 1];

	if (test_step == 0u) {
		uint32_t k[3];
		i2441_clock(k);
		dlog("q0 " I2441_LABEL " clk %u cr %08X cfgr %08X", (unsigned)k[0], (unsigned)k[1], (unsigned)k[2]);
	}
	if (test_step < 16u) {
		uint8_t at = (uint8_t)(test_step * 16u);
		(void)hrc_read_burst(e->dev, HRC_PAGE_SYS, at, &regs[at], 16);
		hex(h, &regs[at], 16);
		dlog("qR %02X %s", at, h);
	} else if (test_step < 32u) {
		static uint16_t dn, ds;
		uint8_t at = (uint8_t)((test_step - 16u) * 16u);
		for (uint8_t pass = 0; pass < 2u; pass++) {
			if (pass == 0u) {
				(void)hrc_read_burst(e->dev, HRC_PAGE_SYS, at, v, 16);
			} else {
				slow(e, hrc_chip(e->dev)->cfg_page, at, v, 16);
			}
			for (uint8_t i = 0; i < 16u; i++) {
				if (v[i] != regs[at + i]) {
					uint16_t *d = pass == 0u ? &dn : &ds;
					if (++*d <= 8u) {
						dlog("qD %c %02X %02X>%02X", pass == 0u ? 'n' : 's', at + i, regs[at + i], v[i]);
					}
				}
			}
		}
		if (test_step == 31u) {
			dlog("qD n%u s%u of 256", dn, ds);
		}
	} else {
		static uint8_t n_bad, s_bad, got[N];
		uint8_t p = (uint8_t)(test_step - 32u);
		for (uint8_t i = 0; i < 4u; i++) {
			(void)hrc_write_burst(e->dev, HRC_PAGE_DATA, 0, pattern[p], N);
			(void)hrc_read_burst(e->dev, 6, 0, v, N);
			if (memcmp(v, pattern[p], N) != 0 && n_bad++ == 0u) {
				memcpy(got, v, N);
			}
			slow(e, 6, 0, v, N);
			s_bad += memcmp(v, pattern[p], N) != 0;
		}
		if (++test_i < 8u) {
			return;	// 32 rounds, 4 a pass
		}
		hex(h, got, N);
		dlog("qQ %u n%u s%u of 32 %s", p, n_bad, s_bad, n_bad != 0u ? h : "");
		n_bad = s_bad = 0;
		test_i = 0;
	}
	test_step++;
}

void i2441_poll(hrc6000_dmr_t *e)
{
	if (!e->running) {
		return;
	}
	if (e->tx_state != 0u) {
		t_start = now(e);
		return;
	}
	while (q_out != q_in) {
		const rec_t *r = &q[q_out % QN];
		if (!c.on) {
			call_begin();
		}
		if (r->kind == 'F') {
			if (c.open) {
				f_close();	// the task was late: what later reads there are
			}
			c.r = *r;
			c.open = true;
			c.later_n = 0;
			c.sf++;
			memcpy(c.seen, r->n2, N);
		} else {
			header(r);
		}
		q_out = (uint8_t)(q_out + 1u);
	}
	if (c.on) {
		later_reads(e);
		if (quiet_us(e) > END_US) {
			call_end(e);
			t_start = now(e);
		}
	} else if (test_step < 32u + 6u) {
		if (t_start == 0u || (heard && quiet_us(e) < TEST_AT_US)) {
			t_start = now(e) | 1u;
		} else if ((uint32_t)(now(e) - t_start) > TEST_AT_US) {
			self_test(e);
		}
	}
}

#endif
