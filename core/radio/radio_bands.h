// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Which mode a frequency takes: the one rule the radio core and the channel editor share
// (docs/spec/airband-and-broadcast.md 2, docs/spec/ui.md 2.1). Pure, the board descriptor aside.
#ifndef RADIO_BANDS_H
#define RADIO_BANDS_H

#include <stdbool.h>
#include <stdint.h>
#include "config.h"
#include "board.h"
#include "codeplug/codeplug_modes.h"
#include "radio/radio_am.h"
#include "radio/radio_bcast.h"

// Listen-only bands (channels must be RX-only): air band (on a radio with AM RX) and the broadcast receiver's range
static inline bool radio_listen_band(uint32_t hz)
{
#if CONFIG_AM_RX
	if (radio_am_tx_refused(hz))
		return true;
#endif
#if CONFIG_BCAST_FM
	if (radio_bcast_band(hz))
		return true;
#endif
	(void)hz;
	return false;
}

// A channel whose receive frequency is outside the radio's bands (docs/spec/radio-features.md 6.2): the board refuses to
// tune it, and its receiver stays where it was. A trunked channel's frequencies are its system's
static inline bool radio_off_band(const channel_t *ch)
{
	return board_band_count() != 0 && !codeplug_kind_trunked(ch->kind) && !board_in_band(ch->rx_hz, false);
}

#endif
