// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The second receiver's call stack settings (rx2_call.h)
#include "config.h"
#if CONFIG_DMR	// the whole file
#include <string.h>
#include "rx2_call.h"

#if CONFIG_SFR
// The other direct mode slot's sync; MS where the framing names no slot
static uint8_t inbound_sync(uint8_t rx_sync)
{
	switch (rx_sync) {
	case DMR_SYNC_TS1: return DMR_SYNC_TS2;
	case DMR_SYNC_TS2: return DMR_SYNC_TS1;
	default: return DMR_SYNC_MS;
	}
}
#endif

void rx2_call_config(const rx2_tune_t *t, uint32_t groups[RX2_GROUPS], dmr_call_config_t *cfg)
{
	dmr_call_config_default(cfg);
	cfg->own_id = t->own_id;
	cfg->cc = (uint8_t)(t->color_code & 0x0Fu);
	cfg->ts = t->timeslot == 2u ? 2u : 1u;
#if CONFIG_SFR
	// The tune names the repeat's slot and color code, which is all a receiver without this mode needs. The call stack
	// counts from the inbound ones
	if (t->sfr_rx != 0) {
		uint8_t in_cc = (uint8_t)(t->sfr_cc & 0x0Fu);
		cfg->sfr_user = true;
		cfg->sfr_rx = (uint8_t)(t->sfr_rx - 1u);
		cfg->rx_sync = t->sfr_rx_sync;
		cfg->tx_sync = inbound_sync(t->sfr_rx_sync);
		cfg->ts = (uint8_t)(3u - cfg->ts);
		cfg->cc2 = cfg->cc != in_cc ? (int8_t)cfg->cc : -1;
		cfg->cc = in_cc;
	}
#endif
	cfg->talk_target.id = t->talk_group;
	cfg->talk_target.private_call = false;
	memcpy(groups, t->groups, sizeof(t->groups));
	cfg->listen.groups = groups;
	cfg->listen.group_count = t->group_count <= RX2_GROUPS ? t->group_count : RX2_GROUPS;
}
#endif
