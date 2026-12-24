// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// MD-380 diagnostics page lines: raw readings for bench checks (no bus traffic; everything is cached elsewhere)
#include "debuglink/dl_fmt.h"
#include <stddef.h>
#include "md380.h"
#include "config.h"
#if CONFIG_DMR
#include "dmr_md380.h"
#include "hrc/hrc_pcm.h"
#endif
#include "board.h"

#if CONFIG_DIAG

bool md380_diag_line(uint8_t i, char *buf, uint8_t len)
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
	md380_radio_diag_t d;
	switch (i) {
	case 0:
		dl_out(&o, "bat raw %u %umV", (unsigned)md380_adc_raw(MD380_ADC_BATTERY),
			(unsigned)board.power->battery_mv());
		break;
	case 1:
		dl_out(&o, "vol %u mic %u %dC", (unsigned)md380_adc_raw(MD380_ADC_VOLUME),
			(unsigned)md380_adc_raw(MD380_ADC_MIC), (int)(md380_temperature_c10() / 10));
		break;
	case 2:		// receiver readings for the RSSI / squelch curves (hardware-md380.md 5.5)
		dl_out(&o, "rssi %u busy %u", (unsigned)md380_adc_raw(MD380_ADC_RSSI),
			(unsigned)md380_adc_raw(MD380_ADC_BUSY));
		break;
	case 3:
		md380_radio_diag(&d);
		dl_out(&o, "C5000 10=");
		if (d.c5000_ok) {
			dl_out(&o, "%02X", (unsigned)d.c5000_r10 & 0xFFu);
		} else {
			dl_out(&o, "--");
		}
		dl_out(&o, " errs %u", (unsigned)d.bus_errors);
		break;
	case 4:
		md380_radio_diag(&d);
		dl_out(&o, "%s%uk f%u", d.pll_locked ? "pll lock " : "pll UNLK ", (unsigned)(d.pll_vco_hz / 1000u),
			(unsigned)d.pll_fails);
		break;
	case 5:
		dl_out(&o, "cal %s %s", md380_cal_source(), md380_cal_why());
		break;
	case 6:		// calibration bytes: reference tune, first low and high power points
		dl_out(&o, "ref %02X lo %02X hi %02X rx %02X", (unsigned)md380_cal_byte(0x009) & 0xFFu,
			(unsigned)md380_cal_byte(0x020) & 0xFFu, (unsigned)md380_cal_byte(0x010) & 0xFFu,
			(unsigned)md380_cal_byte(0x030) & 0xFFu);
		break;
	case 7: {	// raw keypad rows and the channel switch code (key positions, hardware-md380.md 9.1)
		uint8_t rows[3], code;
		md380_input_raw(rows, &code);
		dl_out(&o, "keys %02X %02X %02X ch %01X", (unsigned)rows[0] & 0xFFu, (unsigned)rows[1] & 0xFFu,
			(unsigned)rows[2] & 0xFFu, (unsigned)code & 0xFu);
		break;
	}
	case 8: {
#if CONFIG_GPS
		uint32_t good, bad, n, baud;
		board_gps_counts(&good, &bad, &n, &baud);
		dl_out(&o, "%s%u/%u b%u%s", board_has_gps() ? "gps yes " : "gps no ", (unsigned)good, (unsigned)bad,
			(unsigned)n, board_gps_running() ? " on" : " off");
#else
		dl_out(&o, "gps not built");
#endif
		break;
	}
	case 9:
		dl_out(&o, "flash %04X %uK", (unsigned)stm32_spi_flash_device() & 0xFFFFu,
			(unsigned)(board.flash->size >> 10));
		break;
#if CONFIG_DMR
	case 10: {	// DMR PCM audio: blocks, overruns, blocks dropped
		hrc_pcm_stats_t a;
		hrc_pcm_stats(&a);
		dl_out(&o, "aud blk %u ov %u dr %u", (unsigned)a.blocks, (unsigned)a.overruns, (unsigned)a.dropped);
		break;
	}
#endif
	default:
		return false;
	}
	*o.p = '\0';
	return true;
}

void md380_diag_reset(void)
{
#if CONFIG_DMR
	hrc_glue_dmr_stats_reset();
	hrc_pcm_reset_stats();
#endif
}

#endif
