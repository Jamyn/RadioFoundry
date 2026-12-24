// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// MD-9600 diagnostics page lines: the board revision in use and where it came from, then raw readings for the first
// power-up (docs/spec/hardware-md9600.md 19): calibration and option blocks, band edges, the synthesizer's last LO,
// ADC channels, keys, flash. The debug link's board view (view_md9600.c) carries the same and more
#include "debuglink/dl_fmt.h"
#include <stddef.h>
#include "md9600.h"
#include "spi_flash/spi_flash.h"
#include "config.h"
#include "rfseq_md9600.h"
#if CONFIG_DMR
#include "hrc/dmr_glue.h"
#endif

#if CONFIG_DIAG

// MHz with one decimal: 136.0
static void put_mhz(dl_out_t *o, uint32_t hz)
{
	dl_out(o, "%u.%u", (unsigned)(hz / 1000000u), (unsigned)(hz / 100000u % 10u));
}

// Lines up to the last case below; the DMR modem's follow
#define MD9600_DIAG_BOARD_LINES	18u

bool md9600_diag_line(uint8_t i, char *buf, uint8_t len)
{
	if (len == 0) {
		return false;
	}
	dl_out_t o = { buf, buf + len - 1 };
	md9600_rev_state_t r = md9600_rev_state();
	md9600_radio_diag_t rd;
	md9600_radio_diag(&rd);
	if (i < MD9600_REV_TEXT_LINES) {
		return md9600_rev_text(i, r, rd.probe, buf, len);
	}
	switch (i) {
	// The revision lines come from md9600_rev_text (host-tested for length). The lines below fit the 128x64 panel's small font (25 characters): one reading per line where two don't fit
	case 3:
		dl_out(&o, "cal %s", md9600_cal_source());
		break;
	case 4:		// the option block, and "bl on/off" when it says the backlight can't be dimmed
		dl_out(&o, "opt %s%s", md9600_opt_source(), md9600_opt_backlight_switched() ? " bl on/off" : "");
		break;
	case 5:
	case 6: {	// the band edges from the option block (hardware-md9600.md 11.1)
		md9600_band_edges_t e;
		dl_out(&o, "%s", i == 5 ? "VHF " : "UHF ");
		if (!md9600_opt_band_edges(&e)) {
			dl_out(&o, "-");
			break;
		}
		put_mhz(&o, i == 5 ? e.vhf_lo_hz : e.uhf_lo_hz);
		dl_out(&o, "-");
		put_mhz(&o, i == 5 ? e.vhf_hi_hz : e.uhf_hi_hz);
		break;
	}
	case 7:
		dl_out(&o, "LO %uk n%u x%u", (unsigned)(rd.lo_hz / 1000u), (unsigned)rd.retunes, (unsigned)rd.refused);
		break;
	case 8:		// receiver readings for the RSSI / squelch curves (hardware-md9600.md 5.7)
	case 9:
		dl_out(&o, "%s%u nz %u", i == 8 ? "U rssi " : "V rssi ",
			(unsigned)md9600_adc_raw(i == 8 ? MD9600_ADC_RSSI_U : MD9600_ADC_RSSI_V),
			(unsigned)md9600_adc_raw(i == 8 ? MD9600_ADC_NOISE_U : MD9600_ADC_NOISE_V));
		break;
	case 10:
		dl_out(&o, "supply %umV r%u", (unsigned)md9600_supply_mv(),
			(unsigned)md9600_adc_raw(MD9600_ADC_SUPPLY));
		break;
	case 11:	// the hand-mic keypad ladder and the mic level (hardware-md9600.md 9.3)
		dl_out(&o, "mic r%u c%u l%u", (unsigned)md9600_adc_raw(MD9600_ADC_MICKEY_ROW),
			(unsigned)md9600_adc_raw(MD9600_ADC_MICKEY_COL), (unsigned)md9600_adc_raw(MD9600_ADC_MIC));
		break;
	case 12: {	// the raw matrix: columns low per row K0-K3 (bring-up: which bit is which key)
		uint8_t rows[4];
		md9600_input_raw(rows);
		dl_out(&o, "keys ");
		for (uint8_t k = 0; k < 4; k++) {
			dl_out(&o, "%01X", (unsigned)rows[k] & 0xFu);
		}
		break;
	}
	case 13:
		dl_out(&o, "flash %04X%s", (unsigned)stm32_spi_flash_device() & 0xFFFFu,
			stm32_spi_flash.map != NULL ? " mapped" : " no map");
		break;
	case 14:	// the RF sequencer: state, the last refusal or failure
		dl_out(&o, "%s%s",
			rd.state == MD9600_RF_TX ? "rf tx " : rd.state == MD9600_RF_RX ? "rf rx " : "rf off ",
			md9600_rf_err_name(rd.last_err));
		break;
	case 15:	// retunes, refusals, bus or lock errors
		dl_out(&o, "rf n%u x%u e%u", (unsigned)rd.retunes, (unsigned)rd.refused, (unsigned)rd.errors);
		break;
	case 16: {	// the calibration rows the RF code accepts per band: R front end, P PA, S squelch
		for (uint8_t b = 0; b < 2; b++) {
			uint8_t rows = md9600_cal_rf_rows(b);
			dl_out(&o, "%s%s%s%s", b == MD9600_VHF ? "calrf V " : " U ",
				(rows & MD9600_CALOK_RX) ? "R" : "-", (rows & MD9600_CALOK_PA) ? "P" : "-",
				(rows & MD9600_CALOK_SQL) ? "S" : "-");
		}
		break;
	}
	case 17:	// the sub-audio input (PA2, ADC3), for its level on a first power-up
		dl_out(&o, "qt %u", (unsigned)md9600_adc3_qt());
		break;
	default:
#if CONFIG_DMR
		// Then the DMR modem counters (bring-up: slot ticks, interrupts, bursts by type, the last CC and sync)
		if (i >= MD9600_DIAG_BOARD_LINES && i - MD9600_DIAG_BOARD_LINES < HRC_GLUE_DMR_DIAG_LINES) {
			return hrc_glue_dmr_stats_line((uint8_t)(i - MD9600_DIAG_BOARD_LINES), buf, len);
		}
#endif
		return false;
	}
	*o.p = '\0';
	return true;
}

void md9600_diag_reset(void)
{
#if CONFIG_DMR
	hrc_glue_dmr_stats_reset();
#endif
}

#endif
