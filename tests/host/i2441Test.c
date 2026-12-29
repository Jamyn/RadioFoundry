// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Test build for issue 2441: its log with each suspected fault put into dmrRxChainTest's chip model. The totals have to
// tell the faults apart.
#define main chain_main
#define fake_transfer chain_transfer
#include "dmrRxChainTest.c"
#undef main
#undef fake_transfer

enum { NONE, EARLY, FAST, STORED, AIR, FAULTS };
static const char *const names[FAULTS] = { "no fault", "read too early", "read too fast", "stored wrong", "bad on air" };
static int fault;
static uint32_t rep_us;		// the last report
static uint8_t txram[256];

// The reporter's losses: TG 100 from 1001 read as TG 96 from 745, in three octets
static void damage_lc(uint8_t *v, uint8_t reg, uint16_t len)
{
	for (uint16_t i = 0; i < len; i++) {
		v[i] &= reg + i == 5 ? (uint8_t)~0x05u : reg + i == 7 ? (uint8_t)~0x01u : 0xFFu;
	}
}

// A port too fast loses bits wherever it reads: here each octet's lowest
static void damage_all(uint8_t *v, uint16_t len)
{
	for (uint16_t i = 0; i < len; i++) {
		v[i] &= 0xFAu;
	}
}

static bool transfer(const uint8_t *hdr, uint8_t hdr_len, const uint8_t *tx, uint8_t *rx, uint16_t len, bool slow)
{
	uint8_t page = hdr[0] & 7u, reg = hdr[1];
	if (page == 4 && reg == 0x51) {
		rep_us = t_us;
	}
	if ((hdr[0] & 0x80u) == 0 && page == 2 && tx != NULL) {
		memcpy(&txram[reg], tx, len);
	}
	if ((hdr[0] & 0x80u) != 0 && page == 6) {
		memcpy(rx, &txram[reg], len);
	} else {
		chain_transfer(NULL, hdr, hdr_len, tx, rx, len);
	}
	if ((hdr[0] & 0x80u) != 0 && (page == 2 || page == 6) && reg < 12) {
		bool voice = rd[4][0x51] != 0x12 && rd[4][0x51] != 0x22;
		if ((fault == EARLY && page == 2 && voice && t_us - rep_us < 5000u) || (fault == STORED && page == 2)) {
			damage_lc(rx, reg, len);
		}
	}
	if (fault == FAST && !slow && (hdr[0] & 0x80u) != 0 && (page == 2 || page == 6)) {
		damage_all(rx, len);
	}
	if (fault == AIR && page == 2 && reg == 0x63 && (hdr[0] & 0x80u) != 0) {
		rx[2] ^= 0x5Au;	// the raw fragments: more errors than a row corrects
		rx[3] ^= 0x33u;
	}
	return true;
}

static bool t_fast(void *ctx, const uint8_t *hdr, uint8_t hdr_len, const uint8_t *tx, uint8_t *rx, uint16_t len)
{
	return transfer(hdr, hdr_len, tx, rx, len, false);
}

bool i2441_slow_read(void *ctx, const uint8_t *hdr, uint8_t hdr_len, uint8_t *rx, uint16_t len)
{
	return transfer(hdr, hdr_len, NULL, rx, len, true);
}

void i2441_clock(uint32_t k[3]) { k[0] = 72000000; k[1] = k[2] = 0; }

int main(int argc, char **argv)
{
	hrc_bus_t b = bus;
	b.transfer = t_fast;
	hrc6000_attach(&dev, &b);
	for (fault = 0; fault < FAULTS; fault++) {
		chip_t c = base;
		result_t r;
		sink_verbose = false;
		run_call(&c, &r);
		for (int i = 0; i < 1200; i++) {	// the call's totals, then the self test
			t_us += 10000;
			i2441_poll(&eng);
		}
		printf("== %s: %u frames, %u bytes of log\n", names[fault], sk.frames, (unsigned)trace_len);
		unsigned longest = 0;
		for (const char *l = trace; *l != '\0'; l = strchr(l, '\n') + 1) {
			unsigned n = (unsigned)(strchr(l, '\n') - l);
			longest = n > longest ? n : longest;
		}
		printf("longest line %u\n", longest);
		if (argc > 1) {
			printf("%s", trace);
		} else {
			for (char *l = strtok(trace, "\n"); l != NULL; l = strtok(NULL, "\n")) {
				if (l[1] == 'Z' || l[1] == 'X' || l[1] == 'Q' || (l[1] == 'Y' && l[3] == 'r' && l[4] == 'e')) {
					printf("  %s\n", l);
				}
			}
		}
	}
	return failures != 0;
}
