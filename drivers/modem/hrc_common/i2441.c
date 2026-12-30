// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Test build 2 for issue 2441 (i2441.h)
//
// Lines (octets in hex, counts decimal). "Page 2" is what the release would have used, "taken" what this build used:
//   q0 <label> mv <battery>                          the first call after power-up
//   qH / qP / qT @<tick> <51><52> d<ms> t<slot> s<source> b<bits> m<bits> <taken>    header, PI header, terminator.
//                source: 0 page 2, 1 / 2 raw area 0x30 / 0x60, 9 page 2 is bad and no raw burst fits.
//                b: errors the BPTC corrected. m: wrong bits of page 2 that are not the pair octet's
//   q2 <page 2>                                      ... when it differs from what was taken
//   qW<area> <36 octets>                             ... the raw areas, for the first bad ones of a call
//   qF @<tick> <51><52> d<ms> t<slot> v<valid> g<given> k<tap> <LC taken>     k: 0 good, 1 bad checksum, 2 none
//   q2 / qS <page 2, 12 octets>                      ... read normally and slowly, when they differ from the tap's LC
//   qZ, qX, qY                                       the call's totals
//   qM <condition><method> w<reads> p<bits> x<bits> <ever> <always>    64 reads of page 2 0x00-0x0B at rest: reads with
//                a wrong bit, wrong bits that are the pair octet's and that aren't, masks of bits ever / always wrong.
//                condition: 0 receiving, 1 receiver stopped, 2 Sys_clk halved, 3 on the crystal, 4 receiving again,
//                5 every 5 minutes at rest. method: b burst, o from an odd address, s octet by octet, d the same
//                downwards, x 11-bit address, w slow
//   qN <page> <25 counts>, then e / o <8 counts>     the whole RAM read 9 times: octets that changed by 48, then changed
//                bits 7-0 in even and odd octets (page 2 RX RAM, 6 TX RAM)
//   qP rx / tx <16 octets>                           a pattern written to page 6 at 0x440, read on page 2 and page 6
//   qK <0A> <0B> <0C> <B9>                           the clock registers after the clock was restored
//   q. done mv <battery>                             the experiments are over
#include "i2441.h"
#if ISSUE_2441
#include <string.h>
#include "debuglink/dlog.h"
#include "dmr/call/dmr_call.h"
#include "dmr/call/dmr_lc.h"
#include "dmr/fec/dmrFec.h"

#define N		9u	// an LC
#define FULL		12u	// ... with its check octets
#define RAW		36u	// a raw area: CACH 24 bits, slot type 20, sync 48, info 196
#define QN		4u
#define DETAIL_MAX	8u	// superframes logged in full in a call; the totals count all
#define RAW_MAX		2u	// bad headers a call with their raw areas
#define END_US		1200000u
#define AGAIN_US	300000000u
#define READS		64u
#define MISFIT_MAX	2u	// wrong bits the pair rule doesn't explain, in a raw burst taken for page 2's
#define SRC_BAD		9u

typedef struct {
	char kind;	// F, H, P (PI header), T
	uint8_t r51, r52, dms, given, valid, src, fec, mis, tapk;
	int8_t ts;
	bool raw_ok;
	uint32_t tick;
	uint8_t out[FULL], p2[FULL], slow[FULL], tap[N];
	uint8_t raw[2][RAW];
} rec_t;

static rec_t q[QN];
static volatile uint8_t q_in, q_out;
static volatile uint32_t burst_us;	// the last burst taken

// Counted in the interrupts, cleared at a call's start in the log
static struct {
	uint16_t lost, hdr_ok, hdr_raw, hdr_bad, us_max;
	uint16_t settled, unsettled, agree, fixed, held, unchecked;
} n;
static uint8_t raw_n;

static struct {		// the last payload looked at
	uint8_t p2[FULL], src, fec, mis;
	bool raw_ok;
	uint8_t raw[2][RAW];
} pl;

static struct {		// the tap's last superframe
	uint8_t lc[N], k;
	uint32_t tick;
} tp = { .k = 2 };

static uint32_t now(hrc6000_dmr_t *e)
{
	return e->ops->now_us(e->ops->ctx);
}

static uint32_t quiet_us(hrc6000_dmr_t *e)
{
	uint32_t from = burst_us;	// its interrupt may come between the two reads
	return now(e) - from;
}

static void slow(hrc6000_dmr_t *e, uint8_t at, uint8_t *buf, uint8_t len)
{
	uint8_t hdr[2] = { 0x80u | HRC_PAGE_DATA, at };
	(void)i2441_slow_read(e->dev->bus->ctx, hdr, 2, buf, len);
}

// Wrong bits of got: those with the pair octet's value are added to *pair, the others returned. len is even
static uint8_t misfit(const uint8_t *want, const uint8_t *got, uint8_t len, uint16_t *pair)
{
	uint8_t other = 0;
	for (uint8_t i = 0; i < len; i++) {
		uint8_t bad = want[i] ^ got[i], as_pair = bad & (uint8_t)~(got[i] ^ want[i ^ 1u]);
		*pair = (uint16_t)(*pair + __builtin_popcount(as_pair));
		other = (uint8_t)(other + __builtin_popcount(bad ^ as_pair));
	}
	return other;
}

// An embedded LC as the RX RAM holds it: its 5-bit checksum (ETSI TS 102 361-1 B.3.11) on top of octet 9
static void with_cs(const uint8_t lc[N], uint8_t out[N + 1u])
{
	unsigned sum = 0;
	for (uint8_t i = 0; i < N; i++) {
		out[i] = lc[i];
		sum += lc[i];
	}
	out[N] = (uint8_t)((sum % 31u) << 3);
}

static bool header_ok(const uint8_t p[FULL], uint8_t mask)
{
	uint8_t lc[N];
	return dmr_lc_decode_full(p, mask, lc) == 0 && dmr_lc_is_voice(lc);
}

// The check for an ETSI data type: 0 PI header, 1 voice LC header, 2 terminator
static bool good(uint8_t type, const uint8_t p[FULL])
{
	return type == 0u ? dmr_crc16_ok(p, DMR_CRC_MASK_PI) :
	       header_ok(p, type == 1u ? DMR_RS_MASK_VOICE_HEADER : DMR_RS_MASK_TERMINATOR);
}

// A raw area's payload by the firmware's own BPTC decoder; its data type, or -1
static int raw_decode(const uint8_t raw[RAW], uint8_t p[FULL], uint8_t *fec)
{
	uint8_t burst[DMR_FEC_BURST_BYTES] = { 0 }, st;
	uint32_t word = (uint32_t)raw[3] << 12 | (uint32_t)raw[4] << 4 | raw[5] >> 4;
	if (dmrFecGolay2087Decode(word, &st) < 0) {
		return -1;
	}
	for (uint16_t i = 0; i < 196u; i++) {
		uint16_t from = (uint16_t)(92u + i), to = i < 98u ? i : (uint16_t)(i + 68u);
		if ((raw[from / 8u] >> (7u - from % 8u) & 1u) != 0u) {
			burst[to / 8u] |= (uint8_t)(0x80u >> (to % 8u));
		}
	}
	int r = dmrFecBptcDecode(burst, p);
	*fec = r < 0 ? 99u : (uint8_t)r;
	return st & 15u;
}

// The check of a raw area's payload. The RS code may put one more octet right (1002's TG 460551 needed it); -1: bad,
// else the wrong bits page 2 may show that aren't the pair octet's
static int raw_good(uint8_t type, uint8_t p[FULL])
{
	uint8_t mask = type == 1u ? DMR_RS_MASK_VOICE_HEADER : DMR_RS_MASK_TERMINATOR, lc[N];
	if (good(type, p)) {
		return (int)MISFIT_MAX;
	}
	if (type == 0u || dmr_lc_decode_full(p, mask, lc) < 0 || !dmr_lc_is_voice(lc)) {
		return -1;
	}
	dmr_lc_encode_full(lc, mask, p);
	return 0;
}

void i2441_payload(hrc6000_dmr_t *e, const hrc6000_rx_status_t *s, dmr_burst_t *nb)
{
	uint8_t type = s->kind == DMR_BURST_PI_HEADER ? 0u : s->kind == DMR_BURST_VOICE_LC_HEADER ? 1u : 2u;
	if (e->tx_state != 0u || (type == 2u && s->kind != DMR_BURST_TERMINATOR_LC)) {
		return;
	}
	memcpy(pl.p2, nb->payload, FULL);
	pl.src = pl.fec = pl.mis = 0;
	pl.raw_ok = false;
	// A voice LC header can be reported as type 0 (gotchas 1.18)
	if (good(type, nb->payload) || (type == 0u && good(1, nb->payload))) {
		n.hdr_ok++;
		return;
	}
	uint32_t from = now(e);
	pl.src = SRC_BAD;
	pl.raw_ok = true;
	for (uint8_t a = 0; a < 2u; a++) {
		uint8_t p[FULL], fec;
		uint16_t pair = 0;
		pl.raw_ok &= hrc_read_burst(e->dev, HRC_PAGE_DATA, hrc_chip(e->dev)->tap_addr[a], pl.raw[a], RAW);
		int t = raw_decode(pl.raw[a], p, &fec);
		int most = pl.src != SRC_BAD || (t != type && !(type == 0u && t == 1)) ? -1 : raw_good((uint8_t)t, p);
		if (most < 0) {
			continue;
		}
		// The area can hold an older burst, good by its own check: it has to be the one page 2 shows damaged
		uint8_t mis = misfit(p, nb->payload, FULL, &pair);
		if ((int)mis <= most) {
			memcpy(nb->payload, p, FULL);
			pl.src = (uint8_t)(a + 1u);
			pl.fec = fec;
			pl.mis = mis;
		}
	}
	n.hdr_raw += pl.src != SRC_BAD;
	n.hdr_bad += pl.src == SRC_BAD;
	uint32_t us = now(e) - from;
	n.us_max = us > n.us_max ? (uint16_t)us : n.us_max;
}

void i2441_tap(hrc6000_dmr_t *e, int result, const uint8_t lc[9])
{
	tp.k = result == DMR_EMB_LC ? 0u : result == DMR_EMB_LC_BAD_CS ? 1u : 2u;
	tp.tick = e->tick;
	if (tp.k == 0u) {
		memcpy(tp.lc, lc, N);
	}
}

void i2441_tap_read(bool settled)
{
	n.settled += settled;
	n.unsettled += !settled;
}

static bool tap_good(const hrc6000_dmr_t *e)
{
	return tp.k == 0u && (uint32_t)(e->tick - tp.tick) <= 4u;
}

void i2441_check(hrc6000_dmr_t *e, dmr_burst_t *b, bool given)
{
	if (tap_good(e)) {
		uint8_t want[N + 1u], got[N + 1u];
		uint16_t pair = 0;
		if (memcmp(b->lc, tp.lc, N) == 0) {
			n.agree++;
			return;
		}
		with_cs(tp.lc, want);
		memcpy(got, b->lc, N);
		got[N] = want[N];
		if (misfit(want, got, N + 1u, &pair) <= MISFIT_MAX) {
			memcpy(b->lc, tp.lc, N);
			n.fixed++;
			return;
		}
	} else if (!given) {
		n.unchecked++;	// a late entry with no tap: as the release does
		return;
	} else if (memcmp(b->lc, e->stale_lc, N) == 0) {
		return;		// the call's own
	}
	b->lc_valid = false;
	n.held++;
}

void i2441_burst(hrc6000_dmr_t *e, const hrc6000_rx_status_t *s, const dmr_burst_t *b, uint32_t tick, uint8_t dms)
{
	char kind;

	if (e->tx_state != 0u) {
		return;
	}
	switch (s->kind) {
	case DMR_BURST_VOICE: kind = 'F'; break;
	case DMR_BURST_VOICE_LC_HEADER: kind = 'H'; break;
	case DMR_BURST_PI_HEADER: kind = 'P'; break;
	case DMR_BURST_TERMINATOR_LC: kind = 'T'; break;
	default: return;
	}
	if (quiet_us(e) > END_US) {
		raw_n = 0;	// a new call
	}
	burst_us = now(e);
	if (kind == 'F' && s->voice_index != 5u) {
		return;
	}
	uint8_t in = q_in;
	if ((uint8_t)(in - q_out) >= QN) {
		n.lost++;
		return;
	}
	rec_t *r = &q[in % QN];
	memset(r, 0, sizeof(*r));
	r->kind = kind;
	r->r51 = e->st.last_r51;
	r->r52 = e->raw_r52;
	r->dms = dms;
	r->ts = b->ts;
	r->tick = tick;
	r->valid = b->lc_valid;
	r->given = e->lc_given;
	if (kind == 'F') {
		memcpy(r->out, b->lc, N);
		(void)hrc_read_burst(e->dev, HRC_PAGE_DATA, 0, r->p2, FULL);
		slow(e, 0, r->slow, FULL);
		r->tapk = tap_good(e) ? 0u : tp.k == 1u ? 1u : 2u;
		memcpy(r->tap, tp.lc, N);
		raw_n = 0;
	} else {
		memcpy(r->out, b->payload, FULL);
		memcpy(r->p2, pl.p2, FULL);
		r->src = pl.src;
		r->fec = pl.fec;
		r->mis = pl.mis;
		if (pl.raw_ok && raw_n < RAW_MAX + (kind == 'P' ? 1u : 0u)) {
			raw_n++;
			r->raw_ok = true;
			memcpy(r->raw, pl.raw, sizeof(r->raw));
		}
	}
	q_in = (uint8_t)(in + 1u);
}

// --- Task side ---

static struct {
	bool on;
	uint8_t lc[N];		// the call's, from a good tap or header
	bool lc_ok;
	uint16_t sf, detail, same, ref;
	uint16_t bad_p2, bad_slow, bad_out, pair, other;
	uint16_t tap[3];
	uint16_t bits[2][8];	// page 2's wrong bits by even / odd octet
	uint8_t last[N];
} c;

static uint8_t want[FULL];	// what page 2 holds at rest
static uint8_t lab;		// the next experiment, 0 none
static bool lab_once, lab_rest;
static uint32_t t_rest;

static void hex(char *out, const uint8_t *in, uint8_t len)
{
	static const char d[] = "0123456789ABCDEF";
	for (uint8_t i = 0; i < len; i++) {
		*out++ = d[in[i] >> 4];
		*out++ = d[in[i] & 15u];
	}
	*out = '\0';
}

static void put(const char *name, const uint8_t *v, uint8_t len)
{
	char h[2 * RAW + 1u];
	hex(h, v, len);
	dlog("q%s %s", name, h);
}

static void put8(const char *name, const uint16_t v[8])
{
	dlog("q%s %u %u %u %u %u %u %u %u", name, v[7], v[6], v[5], v[4], v[3], v[2], v[1], v[0]);
}

static void bits_add(uint16_t to[2][8], const uint8_t *bad, uint8_t len)
{
	for (uint8_t i = 0; i < len; i++) {
		for (uint8_t b = 0; b < 8u; b++) {
			to[i & 1u][b] = (uint16_t)(to[i & 1u][b] + (bad[i] >> b & 1u));
		}
	}
}

static void call_begin(void)
{
	static bool said;
	if (!said) {
		said = true;
		dlog("q0 " I2441_LABEL " mv %u", i2441_mv());
	}
	memset(&c, 0, sizeof(c));
	lab = 0;
	lab_rest = false;
	dlog("q> call");
	c.on = true;
}

static void superframe(const rec_t *r)
{
	const uint8_t *ref = r->tapk == 0u ? r->tap : c.lc_ok ? c.lc : NULL;
	uint8_t full[N + 1u];
	bool p2_bad = false, slow_bad = false;

	c.sf++;
	c.tap[r->tapk]++;
	if (ref != NULL) {
		uint8_t bad[N + 1u];
		c.ref++;
		with_cs(ref, full);
		for (uint8_t i = 0; i < N; i++) {
			bad[i] = full[i] ^ r->p2[i];
		}
		bits_add(c.bits, bad, N);
		memcpy(bad, r->p2, N);
		bad[N] = full[N];
		c.other = (uint16_t)(c.other + misfit(full, bad, N + 1u, &c.pair));
		p2_bad = memcmp(r->p2, ref, N) != 0;
		slow_bad = memcmp(r->slow, ref, N) != 0;
		c.bad_p2 += p2_bad;
		c.bad_slow += slow_bad;
		c.bad_out += r->valid != 0u && memcmp(r->out, ref, N) != 0;
	}
	if (r->tapk == 0u && dmr_lc_is_voice(r->tap)) {
		memcpy(c.lc, r->tap, N);
		c.lc_ok = true;
	}
	if ((!p2_bad && r->tapk == 0u && memcmp(c.last, r->out, N) == 0) || c.detail >= DETAIL_MAX) {
		c.same++;
		return;
	}
	c.detail++;
	memcpy(c.last, r->out, N);
	char h[2 * N + 1u];
	hex(h, r->out, N);
	dlog("qF @%u %02X%02X d%u t%d v%u g%u k%u %s", (unsigned)r->tick, r->r51, r->r52, r->dms, r->ts, r->valid, r->given,
	     r->tapk, h);
	if (p2_bad) {
		put("2", r->p2, FULL);
	}
	if (slow_bad) {
		put("S", r->slow, FULL);
	}
}

static void header(const rec_t *r)
{
	char h[2 * FULL + 1u];
	if (r->kind != 'P' && r->src != SRC_BAD) {
		memcpy(c.lc, r->out, N);
		c.lc_ok = true;
	}
	hex(h, r->out, FULL);
	dlog("q%c @%u %02X%02X d%u t%d s%u b%u m%u %s", r->kind, (unsigned)r->tick, r->r51, r->r52, r->dms, r->ts, r->src,
	     r->fec, r->mis, h);
	if (memcmp(r->p2, r->out, FULL) != 0) {
		put("2", r->p2, FULL);
	}
	if (r->raw_ok) {
		put("W0", r->raw[0], RAW);
		put("W1", r->raw[1], RAW);
	}
}

static void call_end(hrc6000_dmr_t *e)
{
	uint8_t rest[FULL], term[FULL];
	uint16_t pair = 0;

	dlog("qZ sf %u ref %u bad p2 %u slow %u taken %u bits pair %u other %u", c.sf, c.ref, c.bad_p2, c.bad_slow, c.bad_out,
	     c.pair, c.other);
	dlog("qZ hdr ok %u raw %u bad %u us %u lost %u same %u", n.hdr_ok, n.hdr_raw, n.hdr_bad, n.us_max, n.lost, c.same);
	dlog("qZ tap good %u cs %u no %u read ok %u not %u", c.tap[0], c.tap[1], c.tap[2], n.settled, n.unsettled);
	dlog("qZ emb agree %u fixed %u held %u unchecked %u", n.agree, n.fixed, n.held, n.unchecked);
	put8("X e", c.bits[0]);
	put8("X o", c.bits[1]);
	dmr_call_stats_t s;
	dmr_call_get_stats(&s);
	dlog("qY calls %u played %u late %u pi %u voice %u lost %u enc %u", (unsigned)s.rx_calls, (unsigned)s.rx_calls_played,
	     (unsigned)s.rx_late_entries, (unsigned)s.rx_pi_headers, (unsigned)s.rx_voice_bursts, (unsigned)s.rx_lost_frames,
	     (unsigned)s.rx_enc_dropped);
	dlog("qY rssi %d crc %u oos %u restarts %u mv %u", dmr_call_view()->rssi_dbm, (unsigned)e->st.rx_crc_voice,
	     (unsigned)e->st.rx_out_of_step, (unsigned)e->st.rx_restarts, i2441_mv());
	memset(&n, 0, sizeof(n));
	c.on = false;
	// Page 2 keeps the call's last LC: the terminator's, or a header's when that was missed
	slow(e, 0, rest, FULL);
	put("R", rest, FULL);
	if (!c.lc_ok) {
		return;
	}
	dmr_lc_encode_full(c.lc, DMR_RS_MASK_TERMINATOR, term);
	dmr_lc_encode_full(c.lc, DMR_RS_MASK_VOICE_HEADER, want);
	if (misfit(term, rest, FULL, &pair) <= misfit(want, rest, FULL, &pair)) {
		memcpy(want, term, FULL);
	}
	lab = 1;
}

// --- Experiments, with nothing on the air ---

static void read_by(hrc6000_dmr_t *e, char how, uint8_t v[FULL])
{
	switch (how) {
	case 'o':
		(void)hrc_read_burst(e->dev, HRC_PAGE_DATA, 1, &v[1], FULL - 1u);
		(void)hrc_read_burst(e->dev, HRC_PAGE_DATA, 0, v, 1);
		break;
	case 's': case 'd':
		for (uint8_t i = 0; i < FULL; i++) {
			uint8_t at = how == 's' ? i : (uint8_t)(FULL - 1u - i);
			(void)hrc_read(e->dev, HRC_PAGE_DATA, at, &v[at]);
		}
		break;
	case 'x': (void)hrc_ram(e->dev, HRC_PAGE_DATA, 0, v, FULL, false); break;
	case 'w': slow(e, 0, v, FULL); break;
	default: (void)hrc_read_burst(e->dev, HRC_PAGE_DATA, 0, v, FULL); break;
	}
}

static void measure(hrc6000_dmr_t *e, uint8_t cond, char how)
{
	uint8_t v[FULL], ever[FULL] = { 0 }, always[FULL];
	uint16_t wrong = 0, pair = 0, other = 0;
	char h1[2 * FULL + 1u], h2[2 * FULL + 1u];

	memset(always, 0xFF, sizeof(always));
	for (uint8_t i = 0; i < READS; i++) {
		read_by(e, how, v);
		wrong += memcmp(v, want, FULL) != 0;
		other = (uint16_t)(other + misfit(want, v, FULL, &pair));
		for (uint8_t k = 0; k < FULL; k++) {
			ever[k] |= v[k] ^ want[k];
			always[k] &= v[k] ^ want[k];
		}
	}
	hex(h1, ever, FULL);
	hex(h2, always, FULL);
	dlog("qM %u%c w%u p%u x%u %s %s", cond, how, wrong, pair, other, h1, h2);
}

// The receiver stopped and the engine out of the way: not running, it starts no transmission either
static bool stop(hrc6000_dmr_t *e)
{
	(void)i2441_irq(false);
	e->running = false;
	if (e->tx_state != 0u) {
		e->running = true;
		(void)i2441_irq(true);
		return false;
	}
	(void)hrc_write(e->dev, HRC_PAGE_SYS, 0x41, 0x00);
	e->dev->bus->delay_us(1000);
	return true;
}

static void go(hrc6000_dmr_t *e)
{
	if (!i2441_irq(true)) {
		return;		// FM now: the engine stays halted
	}
	e->running = true;
	hrc6000_dmr_rx_restart(e);
}

static void clock_step(hrc6000_dmr_t *e, uint8_t cond, uint8_t reg, uint8_t val, uint8_t back)
{
	static const uint8_t at[4] = { 0x0A, 0x0B, 0x0C, 0xB9 };
	uint8_t k[4] = { 0 };
	(void)hrc_write(e->dev, HRC_PAGE_SYS, reg, val);
	e->dev->bus->delay_us(1000);
	measure(e, cond, 'b');
	measure(e, cond, 's');
	(void)hrc_write(e->dev, HRC_PAGE_SYS, reg, back);
	e->dev->bus->delay_us(1000);	// more than the 500 us the PLL needs
	for (uint8_t i = 0; i < 4u; i++) {
		(void)hrc_read(e->dev, HRC_PAGE_SYS, at[i], &k[i]);
	}
	put("K", k, 4);
}

static void map(hrc6000_dmr_t *e, uint8_t page)
{
	uint8_t first[48], v[48], count[25];
	uint16_t bits[2][8] = { { 0 } };
	char h[51];
	for (uint8_t k = 0; k < 25u; k++) {
		uint16_t at = (uint16_t)(k * 48u);
		uint8_t moved[48] = { 0 };
		(void)hrc_ram(e->dev, page, at, first, 48, false);
		for (uint8_t i = 0; i < 8u; i++) {
			(void)hrc_ram(e->dev, page, at, v, 48, false);
			for (uint8_t j = 0; j < 48u; j++) {
				v[j] ^= first[j];
				moved[j] |= v[j];
			}
			bits_add(bits, v, 48);
		}
		count[k] = 0;
		for (uint8_t j = 0; j < 48u; j++) {
			count[k] = (uint8_t)(count[k] + (moved[j] != 0u));
		}
	}
	hex(h, count, 25);
	dlog("qN %u %s", page, h);
	put8("N e", bits[0]);
	put8("N o", bits[1]);
}

// Can the RX RAM be written? 0x440 is in neither RAM's map (hrc6000-registers.md 2). Each pair differs in every bit
static void pattern(hrc6000_dmr_t *e)
{
	uint8_t v[16];
	for (uint8_t i = 0; i < 16u; i++) {
		v[i] = (i & 1u) != 0u ? 0xFFu : 0x00u;
	}
	(void)hrc_ram(e->dev, 6, 0x440, v, 16, true);
	(void)hrc_ram(e->dev, HRC_PAGE_DATA, 0x440, v, 16, false);
	put("P rx", v, 16);
	(void)hrc_ram(e->dev, 6, 0x440, v, 16, false);
	put("P tx", v, 16);
}

// One short step a pass of the task
static void experiment(hrc6000_dmr_t *e)
{
	static const char how[] = "bosdxw";
	uint8_t step = lab++;
	if (step <= 6u) {
		measure(e, 0, how[step - 1u]);
		return;
	}
	if (step == 11u || (lab_once && step > 7u && step < 11u)) {
		measure(e, 4, 'b');
		lab_once = true;
		dlog("q. done mv %u", i2441_mv());
		lab = 0;
		lab_rest = true;
		t_rest = now(e);
		return;
	}
	if (!stop(e)) {
		lab = 0;
		return;
	}
	switch (step) {
	case 7:
		measure(e, 1, 'b');
		measure(e, 1, 's');
		break;
	case 8:
		map(e, HRC_PAGE_DATA);
		map(e, 6);
		pattern(e);
		break;
	case 9: clock_step(e, 2, 0xB9, 0x0A, 0x05); break;
	default: clock_step(e, 3, 0x0A, 0x80, 0x00); break;
	}
	go(e);
}

void i2441_poll(hrc6000_dmr_t *e)
{
	if (!e->running) {
		return;
	}
	if (e->tx_state != 0u) {
		lab = 0;
		lab_rest = false;
		return;
	}
	while (q_out != q_in) {
		const rec_t *r = &q[q_out % QN];
		if (!c.on) {
			call_begin();
		}
		if (r->kind == 'F') {
			superframe(r);
		} else {
			header(r);
		}
		q_out = (uint8_t)(q_out + 1u);
	}
	if (quiet_us(e) <= END_US) {
		return;
	}
	if (c.on) {
		call_end(e);
	} else if (lab != 0u) {
		experiment(e);
	} else if (lab_rest && (uint32_t)(now(e) - t_rest) > AGAIN_US) {
		t_rest = now(e);
		measure(e, 5, 'b');
		dlog("qV mv %u", i2441_mv());
	}
}

#endif
