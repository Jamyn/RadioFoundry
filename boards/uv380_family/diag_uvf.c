// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// UV380 family diagnostics page lines: raw readings for bench checks (no bus traffic; everything is cached elsewhere)
#include "debuglink/dl_fmt.h"
#include <stddef.h>
#include "uvf.h"
#include "config.h"
#if CONFIG_DMR
#include "dmr_uvf.h"
#include "hrc/hrc_pcm.h"
#endif

#if CONFIG_DIAG

bool uvf_diag_line(uint8_t i, char *buf, uint8_t len)
{
	if (len == 0) {
		return false;
	}
#if CONFIG_DMR
	// The DMR modem counters first (bring-up), then the board readings
	if (i < HRC_GLUE_DMR_DIAG_LINES) {
		return hrc_glue_dmr_stats_line(i, buf, len);
	}
	i -= HRC_GLUE_DMR_DIAG_LINES;
#endif
	dl_out_t o = { buf, buf + len - 1 };
	uvf_radio_diag_t d;
	switch (i) {
	case 0:
		dl_out(&o, "bat raw %u %umV", (unsigned)uvf_adc_raw(1), (unsigned)board.power->battery_mv());
		break;
	case 1:
		dl_out(&o, "vol raw %u = %d%%", (unsigned)uvf_adc_raw(0), (int)board.power->volume());
		break;
	case 2:
		dl_out(&o, "mic raw %u temp %dC", (unsigned)uvf_adc_raw(2), (int)(uvf_temperature_c10() / 10));
		break;
	case 3:
		uvf_radio_diag(&d);
		dl_out(&o, "1846 rssi %u nz %u 1C=%04X", (unsigned)d.rssi, (unsigned)d.noise,
			(unsigned)d.flags & 0xFFFFu);
		break;
	case 4:
		uvf_radio_diag(&d);
		dl_out(&o, "C6000 4:10=");
		if (d.c6000_ok) {
			dl_out(&o, "%02X", (unsigned)d.c6000_r10 & 0xFFu);
		} else {
			dl_out(&o, "--");
		}
		dl_out(&o, " errs %u clr %u", (unsigned)d.bus_errors, (unsigned)d.bus_clears);
		break;
	case 5:
		dl_out(&o, "panel type %u cal %s", (unsigned)uvf_display_panel_type(), uvf_cal_source());
		break;
	case 6: {
		char w[28];
		uint8_t m[8];
		uvf_cal_why(w, sizeof w, m);
		dl_out(&o, "%s", w);
		break;
	}
	case 7: {
		char w[28];
		uint8_t m[8];
		uvf_cal_why(w, sizeof w, m);
		dl_out(&o, "mk ");
		for (int k = 0; k < 8; k++)
			dl_out(&o, "%02X", (unsigned)m[k] & 0xFFu);
		break;
	}
#if CONFIG_DMR
	case 11: {	// DMR PCM audio: blocks, overruns, blocks dropped
		hrc_pcm_stats_t a;
		hrc_pcm_stats(&a);
		dl_out(&o, "aud blk %u ov %u dr %u", (unsigned)a.blocks, (unsigned)a.overruns, (unsigned)a.dropped);
		break;
	}
#endif
	case 8:	// VHF DMR I / Q gain rows (5 points)
	case 9:	// VHF FM I / Q
	case 10: {	// UHF FM I / Q (first 5 of 9 points)
		static const uint16_t rows[3][2] = { { 0x139, 0x149 }, { 0x179, 0x189 }, { 0x170, 0x180 } };
		static const char *const names[3] = { "VdIQ ", "VfIQ ", "UfIQ " };
		dl_out(&o, "%s", names[i - 8]);
		for (int k = 0; k < 2; k++) {
			for (int n = 0; n < 5; n++)
				dl_out(&o, "%02X", (unsigned)uvf_cal_byte((uint16_t)(rows[i - 8][k] + n)) & 0xFFu);
			dl_out(&o, " ");
		}
		break;
	}
#if !CONFIG_DMR
	case 11:
		dl_out(&o, "no DMR");
		break;
#endif
	case 12: {	// how the clock started
		static const char *const hse[] = { "HSI", "ext", "xtal" };
		dl_out(&o, "hse %s", hse[uvf_hse_mode() % 3u]);
		break;
	}
	default:
		return false;
	}
	*o.p = '\0';
	return true;
}

void uvf_diag_reset(void)
{
#if CONFIG_DMR
	hrc_glue_dmr_stats_reset();
	hrc_pcm_reset_stats();
#endif
}

#endif
