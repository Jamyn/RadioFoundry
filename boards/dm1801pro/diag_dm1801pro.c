// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// DM-1801 Pro diagnostics page lines: raw readings for bench checks (cached values, except the accelerometer, which is
// read over its own bus when the line is drawn)
#include "debuglink/dl_fmt.h"
#include <stddef.h>
#include "dm1801pro.h"
#include "config.h"
#include "pins.h"
#include "platform.h"
#include "cal/baofeng/baofeng_cal.h"

#if CONFIG_DIAG

// "L/M/H 1616/2544/3408": the drive tx() would use at hz (hardware-dm1801pro.md 6.4), or "L/M/H none"
static void put_drive(dl_out_t *o, uint32_t hz)
{
	dl_out(o, "L/M/H ");
	if (!bf_cal_valid()) {
		dl_out(o, "none");
		return;
	}
	for (uint8_t k = 2; k < 5; k++) {	// the rows: levels 2..4
		if (k > 2) {
			dl_out(o, "/");
		}
		dl_out(o, "%u", (unsigned)dm1801pro_pa_drive(hz, k));
	}
}

bool dm1801pro_diag_line(uint8_t i, char *buf, uint8_t len)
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
	dm1801pro_radio_diag_t d;
	switch (i) {
	case 0:
		// keys: matrix bit = strobe * 4 + input, direct pins in bits 20-23; ptt ign: PTT lows taken for host serial data
		// (hardware-dm1801pro.md 9.1); sw: the knob's switch, its level at on isn't recorded yet
		dl_out(&o, "keys %06X ptt ign %u sw %u", (unsigned)dm1801pro_key_raw() & 0xFFFFFFu,
			(unsigned)dm1801pro_input_ptt_ignored(), (unsigned)hrc_pin_read(PIN_POWER_KEY));
		break;
	case 1:
		dl_out(&o, "bat %u", (unsigned)dm1801pro_battery_raw());
		break;
	case 2:
		dm1801pro_radio_diag(&d);
		dl_out(&o, "rssi %u noise %u", (unsigned)d.rssi_raw, (unsigned)d.noise_raw);
		break;
	case 3:
		dm1801pro_radio_diag(&d);
		dl_out(&o, "fmn %u rf %u", (unsigned)d.fm_noise, (unsigned)d.rf_writes);
		break;
	case 4:
		dl_out(&o, "flash %06X", (unsigned)hrc_flash_spi0_jedec() & 0xFFFFFFu);
		break;
	case 5:
		dl_out(&o, "cal %s", bf_cal_source());
		break;
	case 6:
		dl_out(&o, "cal tx center %u", (unsigned)bf_cal_tx_center());
		break;
	case 7:
	case 8: {
		// The factory's L / M / H drive at a VHF and a UHF frequency (hardware-dm1801pro.md 6.4)
		uint32_t hz = i == 7 ? 145000000u : 435000000u;
		dl_out(&o, "%s", i == 7 ? "pa 145 " : "pa 435 ");
		put_drive(&o, hz);
		break;
	}
	case 9:
		// The frequency of the last transmission (the RX frequency before one) and the drive it used, then the
		// L / M / H drive there: the L and M spacing on air can be compared with these (hardware-dm1801pro.md 6.4)
		dm1801pro_radio_diag(&d);
		dl_out(&o, "pa %uk dac %u", (unsigned)(d.pa_hz / 1000u), (unsigned)d.pa_drive);
		break;
	case 10:
		dm1801pro_radio_diag(&d);
		dl_out(&o, "pa tx ");
		put_drive(&o, d.pa_hz);
		break;
	case 11: {
		int16_t mg[3];
		if (!dm1801pro_accel_read(mg)) {
			int16_t id = dm1801pro_accel_id();
			if (id < 0) {
				dl_out(&o, "accel no ack");
			} else {
				dl_out(&o, "accel id %02X", (unsigned)id & 0xFFu);
			}
			break;
		}
		dl_out(&o, "acc ");
		for (int k = 0; k < 3; k++) {
			if (mg[k] < 0) {
				dl_out(&o, "-");
			}
			dl_out(&o, "%u%s", (unsigned)(mg[k] < 0 ? -mg[k] : mg[k]), k < 2 ? " " : " mg");
		}
		break;
	}
	case 12:
		dl_out(&o, "uart ring %u err %u", (unsigned)hrc_host_uart_overruns(),
			(unsigned)hrc_host_uart_line_errors());
		break;
	case 13:
		// The modem's audio routing as it is now: compares what an FM transmission sets up (APRS AFSK)
		dm1801pro_radio_diag(&d);
		dl_out(&o, "c7 ac %08X wm %02X ptt %u rf %08X", (unsigned)d.c7_audio, (unsigned)d.c7_work_mode & 0xFFu,
			(unsigned)d.c7_fm_ptt, (unsigned)d.c7_rf_mode);
		break;
	case 14: case 15: case 16: case 17: {
		// The codec's 64 byte registers, 16 per line (read one byte at a time: a word read returns one lane)
		uint8_t base = (uint8_t)((i - 14u) * 16u);
		dl_out(&o, "cd %02X ", (unsigned)base & 0xFFu);
		for (uint8_t k = 0; k < 16; k++) {
			dl_out(&o, "%02X", (unsigned)dm1801pro_codec_byte((uint8_t)(base + k)) & 0xFFu);
		}
		break;
	}
#if CONFIG_DMR && CONFIG_VOX
	case 18: {
		// The VOX mic meter on the mic PCM (audio_pcm.c): level 0-100, the last 10 ms half's peak, halves measured,
		// running. Reading this line doesn't start the meter; mic_level() (VOX, the view's vox.level) does
		uint8_t lvl;
		uint16_t pk;
		uint32_t halves;
		bool on;
		hrc_audio_pcm_mic_stats(&lvl, &pk, &halves, &on);
		dl_out(&o, "mic lvl %u pk %u n %u%s", (unsigned)lvl, (unsigned)pk, (unsigned)halves,
			on ? " on" : " off");
		break;
	}
#endif
	default:
		return false;
	}
	*o.p = '\0';
	return true;
}

void dm1801pro_diag_reset(void)
{
#if CONFIG_DMR
	hrc_dmr_stats_reset();
	hrc_audio_pcm_reset_stats();
#endif
}

#endif
