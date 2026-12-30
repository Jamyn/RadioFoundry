// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Test build 2 for issue 2441 in dmrRxChainTest's chip model, with the fault as the reporter's logs show it: a wrong bit
// of the RX RAM (page 2) has the value of the same bit of the octet at address ^ 1.
//   i2441Test       the checks
//   i2441Test log   the radio's log of each call too
#define main chain_main
#define fake_transfer chain_transfer
#include "dmrRxChainTest.c"
#undef main
#undef fake_transfer

static bool fault, clock_cures;
static uint8_t txram[2048];
static uint32_t rnd = 1;
static unsigned irq_off, bad_clock_rx;

// Percent of the reads that take bit b of the octet at at from its pair, when the bit is v: 1002's log for the LC and the
// raw area. A bit fails in one direction only
static unsigned odds(uint16_t at, unsigned b, unsigned v)
{
	static const struct { uint8_t at, bit, v, pct; } t[] = {
		{ 0x00, 2, 1, 100 }, { 0x01, 0, 0, 100 }, { 0x04, 0, 1, 50 }, { 0x05, 2, 1, 100 }, { 0x07, 0, 1, 42 },
		{ 0x08, 7, 1, 98 }, { 0x09, 0, 0, 100 }, { 0x0A, 7, 1, 100 }, { 0x0B, 4, 0, 100 }, { 0x65, 2, 1, 100 },
		{ 0x65, 4, 0, 33 }, { 0x66, 1, 0, 100 }, { 0x6C, 0, 1, 100 }, { 0x6D, 4, 0, 100 }, { 0x70, 2, 1, 100 },
		{ 0x71, 0, 0, 100 }, { 0x71, 1, 0, 100 }, { 0x73, 4, 0, 100 }, { 0x73, 7, 1, 100 }, { 0x77, 3, 1, 25 },
		{ 0x78, 2, 1, 100 }, { 0x7A, 7, 1, 100 }, { 0x7B, 4, 0, 100 }, { 0x7D, 2, 1, 100 }, { 0x7F, 3, 1, 100 },
		{ 0x80, 0, 0, 100 }, { 0x80, 2, 1, 100 }, { 0x81, 0, 0, 100 }, { 0x82, 3, 0, 25 }, { 0x83, 0, 1, 50 },
	}, emb[] = {	// the EMB field of a voice burst
		{ 0x65, 2, 1, 100 }, { 0x65, 4, 0, 15 }, { 0x66, 1, 0, 22 }, { 0x67, 0, 1, 19 }, { 0x67, 3, 1, 65 },
	};
	bool voice = at >= 0x63 && at <= 0x68 && (rd[4][0x51] & 3u) == 0u;
	for (unsigned i = 0; i < (voice ? sizeof(emb) : sizeof(t)) / sizeof(t[0]); i++) {
		const uint8_t *r = voice ? &emb[i].at : &t[i].at;
		if (r[0] == at && r[1] == b && r[2] == v) {
			return r[3];
		}
	}
	return 0;
}

static bool transfer(const uint8_t *hdr, uint8_t hdr_len, const uint8_t *tx, uint8_t *rx, uint16_t len)
{
	uint8_t page = hdr[0] & 7u;
	bool read = (hdr[0] & 0x80u) != 0;
	uint16_t at = (uint16_t)(hdr[1] | (hdr_len > 2 ? hdr[2] << 8 : 0));

	if (!read && (page == 2 || page == 6) && tx != NULL) {
		memcpy(&txram[at], tx, len);
		return true;
	}
	if (!read && page == 4 && tx != NULL && (at == 0x0A || at == 0xB9)) {
		rd[4][at] = tx[0];
	}
	if (read && page == 6) {
		memcpy(rx, &txram[at], len);
		return true;
	}
	if (!read || page != 2) {
		return chain_transfer(NULL, hdr, hdr_len, tx, rx, len);
	}
	bool slow_clock = rd[4][0x0A] != 0x00 || rd[4][0xB9] != 0x05;
	bad_clock_rx += slow_clock && eng.running;
	for (uint16_t i = 0; i < len; i++) {
		uint16_t a = (uint16_t)(at + i);
		uint8_t v = a < 256 ? rd[2][a] : 0, pair = a < 256 ? rd[2][a ^ 1u] : 0;
		for (unsigned b = 0; b < 8 && fault && !(clock_cures && slow_clock); b++) {
			rnd = rnd * 1103515245u + 12345u;
			if ((rnd >> 16) % 100u < odds(a, b, v >> b & 1u)) {
				v = (uint8_t)((v & ~(1u << b)) | (pair & (1u << b)));
			}
		}
		rx[i] = v;
	}
	return true;
}

static bool t_fast(void *ctx, const uint8_t *hdr, uint8_t hdr_len, const uint8_t *tx, uint8_t *rx, uint16_t len)
{
	return transfer(hdr, hdr_len, tx, rx, len);
}

bool i2441_slow_read(void *ctx, const uint8_t *hdr, uint8_t hdr_len, uint8_t *rx, uint16_t len)
{
	return transfer(hdr, hdr_len, NULL, rx, len);
}

bool i2441_irq(bool on) { irq_off += !on; return true; }
uint16_t i2441_mv(void) { return 7900; }

// What the chip leaves in the second raw area for a burst of this data type: CACH, slot type, sync, info
static bool raw_old;	// the area still holds another call's header
static void raw_put(uint8_t type, const uint8_t payload[12])
{
	static const uint8_t sync[6] = { 0xD5, 0xD7, 0xF7, 0x7F, 0xD7, 0x57 };
	uint8_t burst[33] = { 0 }, *a = &rd[2][0x60], p[12];
	memcpy(p, payload, 12);
	if (raw_old && type == 1) {
		const uint8_t lc[9] = { 0, 0, 0, 0, 0x12, 0x34, 0, 0x04, 0x56 };
		dmr_lc_encode_full(lc, DMR_RS_MASK_VOICE_HEADER, p);
	}
	uint32_t st = dmrFecGolay2087Encode((uint8_t)(0x20u | type));
	dmrFecBptcEncode(p, burst);
	memset(a, 0, 36);
	for (int i = 0; i < 264; i++) {
		int from = i - 68 < 98 ? i - 68 : i;
		unsigned bit = i < 20 ? st >> (19 - i) & 1u : i < 68 ? sync[(i - 20) / 8] >> (7 - (i - 20) % 8) & 1u :
			       burst[from / 8] >> (7 - from % 8) & 1u;
		a[3 + i / 8] |= (uint8_t)(bit << (7 - i % 8));
	}
}

static bool show;
static unsigned log_bytes;

static void call(const char *name, const uint8_t lc[9], const uint8_t *pi, const chip_t *how, result_t *r)
{
	chip_t k = how != NULL ? *how : base;
	memcpy(call_lc, lc, 9);
	pi_payload = pi;
	sink_verbose = false;
	k.empty = 1;
	run_call(&k, r);
	for (int i = 0; i < 400; i++) {	// the totals and the experiments
		t_us += 10000;
		i2441_poll(&eng);
	}
	log_bytes = (unsigned)trace_len;
	unsigned longest = 0;
	for (const char *l = trace; *l != '\0'; l = strchr(l, '\n') + 1) {
		unsigned n = (unsigned)(strchr(l, '\n') - l);
		longest = n > longest ? n : longest;
	}
	printf("%s: %u frames, late %u, calls %u, PI %u, %u bytes of log, longest line %u\n", name, sk.frames,
	       r->cs.rx_late_entries, r->cs.rx_calls, r->cs.rx_pi_headers, log_bytes, longest);
	if (show) {
		printf("%s", trace);
	}
	CHECK(longest <= 80);
	CHECK(eng.running && slot_ctl != 0x00 && rd[4][0x0A] == 0x00 && rd[4][0xB9] == 0x05);
}

static bool logged(const char *text) { return strstr(trace, text) != NULL; }

// 1002's own bursts from the first log: page 2 as the driver read it and the raw area at 0x60
static void replay(void)
{
	static const struct { uint8_t type; const char *p2, *raw, *want; } t[] = {
		{ 1, "000000000060000369731C3B", "00615A11B8D95F7F77FD757852B028005B8354163E033600780248081000E031C17900BF",
		  "0000000000640003E9721C3B" },
		{ 1, "000000000060000369731C3B", "15874811B8C95F7E77ED757052B028005B8354163E033600780248081000E031C17900BA",
		  "0000000000640003E9721C3B" },
		{ 1, "0000000707070002E9C17112", "66860A11B8D95F7F77FD75705A10318053836600DA1B36281061309910002120434B06C4",
		  "0000000707070003E9C07102" },
		{ 1, "0000000707070002E9C17112", "D222581138C95F7B77BD75705A10318053836600DA1336281061309910002120434B0685",
		  "0000000707070003E9C07102" },
		{ 1, "0010400000E80003691772FF", "675B5811B8C95F7F77FD75701AD4A540580234166A0B6218F902581F10812030C14F10F8",
		  "0010400000E80003E91672FF" },
		{ 1, "0010400000E80002691772FF", "28204811B8C95F7B77FD75701AD4A540580234166A0B6210F902581F10812030C14F18F8",
		  "0010400000E80003E91672FF" },
		{ 0, "21110189DBC0500000E82440", "60B94810367D5F7F67FD75748401133003CB655E8014E610535020C0E0CA07071B391874",
		  "25100189DBC0500000E8A440" },
	};
	fault = false;
	for (unsigned i = 0; i < sizeof(t) / sizeof(t[0]); i++) {
		hrc6000_rx_status_t s = { .kind = t[i].type == 0 ? DMR_BURST_PI_HEADER : DMR_BURST_VOICE_LC_HEADER };
		dmr_burst_t b = { .len = 12 };
		uint8_t want[12];
		memset(&rd[2][0x30], 0, 36);
		for (int k = 0; k < 36; k++) {
			unsigned v;
			CHECK(sscanf(&t[i].raw[2 * k], "%2x", &v) == 1);
			rd[2][0x60 + k] = (uint8_t)v;
			if (k < 12) {
				CHECK(sscanf(&t[i].p2[2 * k], "%2x", &v) == 1);
				b.payload[k] = (uint8_t)v;
				CHECK(sscanf(&t[i].want[2 * k], "%2x", &v) == 1);
				want[k] = (uint8_t)v;
			}
		}
		i2441_payload(&eng, &s, &b);
		CHECK(memcmp(b.payload, want, 12) == 0);
	}
}

int main(int argc, char **argv)
{
	static const uint8_t tg100[9] = { 0, 0, 0, 0, 0, 0x64, 0, 0x03, 0xE9 }, tg460551[9] = { 0, 0, 0, 7, 7, 7, 0, 0x03, 0xE9 };
	static const uint8_t tg232[9] = { 0, 0, 0, 0, 0, 0xE8, 0, 0x03, 0xE9 };	// the service options need a key: left 0
	static const uint8_t pi[12] = { 0x25, 0x10, 0x01, 0x89, 0xDB, 0xC0, 0x50, 0, 0, 0xE8, 0xA4, 0x40 };	// 1002's log
	hrc_bus_t b = bus;
	result_t r;

	show = argc > 1;
	b.transfer = t_fast;
	hrc6000_attach(&dev, &b);
	rd[4][0xB9] = 0x05;

	// The first call has the clock experiments: a fault that a slower clock cures has to show
	fault = clock_cures = true;
	call("cured by a slower clock, TG 100", tg100, NULL, NULL, &r);
	CHECK(logged("qM 1b w64") && logged("qM 2b w0 p0 x0") && logged("qM 3s w0 p0 x0") && logged("qM 4b w64"));
	clock_cures = false;

	for (int f = 0; f < 2; f++) {
		fault = f != 0;
		printf("== %s\n", fault ? "the reporter's fault" : "no fault");
		const uint8_t *lcs[3] = { tg100, tg460551, tg232 };
		static const char *const names[3] = { "TG 100", "TG 460551", "TG 232 with a PI header" };
		for (int i = 0; i < 3; i++) {
			call(names[i], lcs[i], i == 2 ? pi : NULL, NULL, &r);
			CHECK(logged("taken 0 "));
			if (fault && i == 1) {
				// This header is at the limit of its code with this damage (1002's own two hold, replay):
				// joined a superframe late at worst, under the right talkgroup
				CHECK(r.cs.rx_calls == 1 && sk.frames >= 270);
				continue;
			}
			CHECK(r.cs.rx_voice_bursts + r.cs.rx_enc_dropped == 96);
			CHECK(i == 2 || (sk.frames == 288 && sk.in_order && sk.begins == 1));	// no key for the third
			CHECK(r.cs.rx_calls == 1 && r.cs.rx_late_entries == 0);
			CHECK(i != 2 || r.cs.rx_pi_headers > 0);
			CHECK(logged("q. done"));
			CHECK(fault ? !logged("hdr ok 11 raw 0") : logged("raw 0 bad 0") && !logged("qM 0b w64"));
			CHECK(logged(" x0 ") && !logged("other 1\n") && logged("other 0"));
		}
	}

	// A late entry: no header to check against, the tap has to name the call
	chip_t late = base;
	late.late = 8;
	call("late entry, TG 100", tg100, NULL, &late, &r);
	CHECK(r.cs.rx_calls == 1 && sk.frames > 200 && logged("taken 0 "));

	// The raw area still holds another call's header, good by its own check: never taken for this one's
	raw_old = true;
	call("old raw header", tg100, NULL, NULL, &r);
	CHECK(!logged("001234000456") && r.cs.rx_calls == 1 && sk.frames > 200);
	raw_old = false;
	replay();
	CHECK(irq_off > 0 && bad_clock_rx == 0);
	printf(failures == 0 ? "i2441Test: all passed\n" : "i2441Test: %d FAILED\n", failures);
	return failures != 0;
}
