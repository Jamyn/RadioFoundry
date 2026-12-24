// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// DM-32UV diagnostics page lines: raw readings for bench checks (cached values only, no bus traffic)
#include "debuglink/dl_fmt.h"
#include <stddef.h>
#include "dm32.h"
#include "config.h"
#include "platform.h"
#include "dmr_rfburst.h"

#if CONFIG_DIAG

bool dm32_diag_line(uint8_t i, char *buf, uint8_t len)
{
	if (len == 0) {
		return false;
	}
#if CONFIG_DMR
	// The DMR modem counters first (bring-up), then the board readings
	if (i < HRC_DMR_DIAG_LINES) {
		return hrc_dmr_stats_line(i, buf, len);
	}
	i -= HRC_DMR_DIAG_LINES;
#endif
	dl_out_t o = { buf, buf + len - 1 };
	dm32_radio_diag_t d;
	switch (i) {
	case 0:
		dl_out(&o, "bat %u %umV", (unsigned)hrc_adc_last(2), (unsigned)board.power->battery_mv());
		break;
	case 1:
		dm32_radio_diag(&d);
		dl_out(&o, "rssi %u nz %u fm %u", (unsigned)d.rssi_raw, (unsigned)d.noise_raw, (unsigned)d.fm_noise);
		break;
	case 2:
		dm32_radio_diag(&d);
		dl_out(&o, "fd wr %u uo %u ue %u", (unsigned)d.fd_writes, (unsigned)hrc_host_uart_overruns(),
			(unsigned)hrc_host_uart_line_errors());
		break;
	case 3: {	// host port traffic: which side stopped when the link goes quiet
		hrc_uart_traffic_t t;
		hrc_host_uart_traffic(&t);
		dl_out(&o, "ur %u ut %u ts %u", (unsigned)t.rx_bytes, (unsigned)t.tx_bytes, (unsigned)t.tx_stalls);
		break;
	}
	case 4: {
		hrc_uart_traffic_t t;
		uint32_t ms;
		hrc_host_uart_traffic(&t);
		const char *holder = hrc_flash_spi0_holder(&ms);	// sets ms
		dl_out(&o, "hb %u ie %02X fl %s %u", (unsigned)t.waits, (unsigned)t.ier & 0xFFu, holder, (unsigned)ms);
		break;
	}
	case 5:
		dl_out(&o, "flash %06X cal %s", (unsigned)hrc_flash_spi0_jedec() & 0xFFFFFFu, bf_cal_source());
		dm32_radio_diag(&d);
		dl_out(&o, " rf %s", (char[]){ d.rf_setup, '\0' });
		break;
	case 6:
		dl_out(&o, "txc %u mod %04X %04X", (unsigned)bf_cal_tx_center(),
			(unsigned)bf_cal_modcal(145000000u) & 0xFFFFu, (unsigned)bf_cal_modcal(435000000u) & 0xFFFFu);
		break;
	case 7:	// PA drive, power level 1 (low) and 8 (high) at 145 / 435 MHz
		dl_out(&o, "pa %u/%u %u/%u", (unsigned)bf_cal_power_level(145000000u, 1),
			(unsigned)bf_cal_power_level(145000000u, 8), (unsigned)bf_cal_power_level(435000000u, 1),
			(unsigned)bf_cal_power_level(435000000u, 8));
		break;
	case 8: {	// GPS (platform/hrc7000/gps_hrc.c): module heard, valid / bad sentences, bytes received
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
	case 9: {	// key scans with the PTT pin low taken for host serial data, the gate's state (0 up, 1 low, 2 pressed,
			// 3 released by noise) and the held presses a flagged character ended (hardware-dm32.md 6.2)
		uint8_t st, nr;
		dm32_input_ptt_gate(&st, &nr);
		dl_out(&o, "ptt ign %u st %u nr %u", (unsigned)dm32_input_ptt_ignored(), (unsigned)st, (unsigned)nr);
		break;
	}
#if CONFIG_DMR
	case 10: {
		uint32_t b, ov, un;
		hrc_audio_pcm_stats(&b, &ov, &un);
		dl_out(&o, "aud %u ov %u un %u", (unsigned)b, (unsigned)ov, (unsigned)un);
		break;
	}
	case 11:
		dl_out(&o, "codec ");
		if (hrc_vocoder_tag() != 0) {
			dl_out(&o, "%s%u", hrc_vocoder_tag() < 100 ? "0" : "", (unsigned)hrc_vocoder_tag());
		} else {
			dl_out(&o, "none");
		}
		break;
	case 12: {	// DMR TX bursts (dmr_rfburst.h): TX-on / TX-off sequences run, RF RX interrupts, what woke the
			// last TX-off (R RF RX interrupt, T slot tick, A abort, B end of a continuous outbound), ramp downs
			// started late and the last by how much
		hrc_rfburst_stats_t t;
		hrc_rfburst_stats(&t);
		dl_out(&o, "b%u/%u rx%u %c L%u/%u", (unsigned)t.bursts, (unsigned)t.ends, (unsigned)t.rfrx_ints,
			t.last_by != 0 ? t.last_by : '-', (unsigned)t.late, (unsigned)t.last_late_us);
		break;
	}
	case 13: {	// The TX-on timing since the key-up, in us: the RF task's wake (largest), the PA up after the RF TX
			// interrupt (smallest..largest), an interrupt off its 60 ms grid (largest / count retimed), how much
			// earlier the first burst was timed than its interrupt
		hrc_rfburst_stats_t t;
		hrc_rfburst_stats(&t);
		dl_out(&o, "up w%u u%u..%u g%u/%u f%u", (unsigned)t.wake_max_us, (unsigned)t.up_min_us,
			(unsigned)t.up_max_us, (unsigned)t.grid_max_us, (unsigned)t.regridded,
			(unsigned)t.first_retimed_us);
		break;
	}
#endif
	default:
		return false;
	}
	*o.p = '\0';
	return true;
}

void dm32_diag_reset(void)
{
#if CONFIG_DMR
	hrc_dmr_stats_reset();
	hrc_audio_pcm_reset_stats();
#endif
}

#endif
