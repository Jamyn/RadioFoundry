// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// AT-D578UV diagnostics page lines: the raw readings the bring-up needs: the
// baseband's boot result, the key ladders and microphone lines (to place the keys), the supply and volume pots, the
// NAND's ID, the baseband's CARRIER_READY and received frames, the DMR PA gate's bursts, the GPS receiver's sentences,
// whether the KTMicro receiver answered, side A's raw RSSI, the ID database's NAND range, the serial hand
// microphone's frames, the baseband's own product, versions, customer ID and serial, the Bluetooth module's state
// and versions, and the model with its IFs. Each line keeps its number whatever is built. The gps and rssi lines are in the shape the HIL health
// tests read on every radio (tests/hil/test_health.py)
#include "debuglink/dl_fmt.h"
#include <stddef.h>
#include "d578uv.h"
#include "model_line.h"
#include "pins.h"
#include "mcu_io.h"
#include "config.h"
#if CONFIG_GPS
#include "gps_uart/gps_uart.h"
#endif
#if CONFIG_DMR
#include "modem/sct/sct_dmr.h"
#include "modem/sct/sct_ident.h"
#endif

#if CONFIG_DIAG

#define DIAG_LINES	(16u + D578UV_RF_WX)
#define DIAG_BT		(13u + D578UV_RF_WX)
#define DIAG_PCM	(14u + D578UV_RF_WX)
#define DIAG_MODEL	(15u + D578UV_RF_WX)	// last, so the lines before keep their numbers

#if CONFIG_DMR
// sct_boot_result_t in order (drivers/modem/sct/sct_host.h)
static const char *boot_name(uint8_t r)
{
	static const char *const names[] = { "ok", "bus", "no app", "silent", "no voice" };
	return r < sizeof(names) / sizeof(names[0]) ? names[r] : "?";
}
// The baseband's identity answers (d578uv_modem_identity): product, hardware and software versions as text, then a
// 3-byte BCD customer ID and a 5-byte BCD serial

// A text answer: printable characters up to a NUL, trailing spaces dropped; "?" for none
static void put_text(dl_out_t *o, int q)
{
	const uint8_t *d = NULL;
	int n = d578uv_modem_identity((uint8_t)q, &d);
	while (n > 0 && (d[n - 1] == ' ' || d[n - 1] == 0))
		n--;
	if (n <= 0) {
		dl_out(o, "?");
		return;
	}
	for (int k = 0; k < n && d[k] != 0 && o->p < o->end; k++) {
		uint8_t c = d[k];
		dl_out(o, "%c", c >= 0x20 && c < 0x7F ? c : '.');
	}
}

// BCD bytes from..to of the Q_CID_SN answer, two digits each
static void put_bcd(dl_out_t *o, int from, int to)
{
	const uint8_t *d = NULL;
	if (d578uv_modem_identity(SCT_IDENT_CID, &d) < to) {
		dl_out(o, "?");
		return;
	}
	for (int k = from; k < to; k++)
		dl_out(o, "%02X", d[k]);
}
#endif

bool d578uv_diag_line(uint8_t i, char *buf, uint8_t len)
{
	if (len == 0 || i >= DIAG_LINES) {
		return false;
	}
	dl_out_t o = { buf, buf + len - 1 };
	switch (i) {
	case 0:
		dl_out(&o, "bb ");
#if CONFIG_DMR
		dl_out(&o, "%s", boot_name(d578uv_modem_boot_result()));
		{
			// The last CARRIER_READY, how many went and the re-arms, the frames reported and those after an FEC error
			sct_dmr_stats_t st;
			sct_dmr_get_stats(&st);
			dl_out(&o, " cr %u/%u/%u rx %u fec %u nak %u/%u rst %u wm %u rej %u uns %u ply %u",
				(unsigned)st.carrier, (unsigned)st.carrier_sent, (unsigned)st.carrier_rearms,
				(unsigned)st.rx_frames, (unsigned)st.rx_fec, (unsigned)st.naks, (unsigned)st.last_nak,
				(unsigned)st.chip_restarts, (unsigned)st.mode_timeouts, (unsigned)st.tx_rejected,
				(unsigned)st.rx_unsupported, (unsigned)st.play_blocks);
		}
#else
		dl_out(&o, "-");
#endif
		break;
	case 1:
		// The ladders' 12-bit samples (4095: no key), PA1 and the microphone lines PA9, PA10: 1 = pulled low
		dl_out(&o, "keys %u %u a1 %u mic %u%u", (unsigned)mcu_adc_read(ADC_KEY_LADDER0),
			(unsigned)mcu_adc_read(ADC_KEY_LADDER1), (unsigned)(!mcu_pin_read(PIN_KEY_SINGLE)),
			(unsigned)(!mcu_pin_read(PIN_MIC_LINE9)), (unsigned)(!mcu_pin_read(PIN_MIC_LINE10)));
		break;
	case 2:
		dl_out(&o, "sup %u temp %u", (unsigned)d578uv_power.supply_mv(), (unsigned)mcu_adc_read(ADC_PA_TEMP));
		break;
	case 3:
		dl_out(&o, "vol %u %u", (unsigned)mcu_adc_read(ADC_VOL_A), (unsigned)mcu_adc_read(ADC_VOL_B));
		break;
	case 4: {
		uint8_t fqca = 0;
		char copy = d578uv_cal_copy(&fqca);
		dl_out(&o, "nand %04X%s", (unsigned)nand_store_id() & 0xFFFFu,
			copy == 'A' ? " cal A fqca " : copy == 'B' ? " cal B fqca " : " cal none");
		if (copy != 0) {
			dl_out(&o, "%02X", (unsigned)fqca & 0xFFu);
		}
		{	// the WX4818N's transmit words: three drives, the CTCSS level, the DCS level; "-" when none were read
			uint16_t w[5];
			bool ok = d578uv_wx_cal(w);
			dl_out(&o, "%s", ok ? " wx " : " wx -");
			for (uint8_t k = 0; ok && k < 5u; k++) {
				dl_out(&o, "%04X%s", (unsigned)w[k] & 0xFFFFu, k < 4u ? "." : "");
			}
		}
		break;
	}
	case 5: {
		// Bursts the gate switched the PA on for, key-ups refused with the burst line already high, and from the last
		// burst's line fall to tx_off() and to the receiver back, in 0.1 ms
		dl_out(&o, "burst ");
#if CONFIG_DMR
		uint32_t bursts, refused, off_us, rx_us;
		d578uv_pa_counts(&bursts, &refused);
		d578uv_rx_back(&off_us, &rx_us);
		dl_out(&o, "%u ref %u rx %u/%u", (unsigned)bursts, (unsigned)refused, (unsigned)(off_us / 100u),
			(unsigned)(rx_us / 100u));
#else
		dl_out(&o, "-");
#endif
		break;
	}
	case 6: {
#if CONFIG_GPS
		uint32_t good, bad, bytes;
		mcu_gps_counts(&good, &bad, &bytes);
		dl_out(&o, "%s%u/%u b%u", mcu_gps_present() ? "gps yes " : "gps no ", (unsigned)good, (unsigned)bad,
			(unsigned)bytes);
#else
		dl_out(&o, "gps not built");
#endif
		break;
	}
	case 7:
		dl_out(&o, "bc ");
#if CONFIG_AM_RX || CONFIG_BCAST_FM
		dl_out(&o, "%s", d578uv_bc_chip());
#if CONFIG_BCAST_FM
		{
			uint16_t r[3];
			d578uv_bc_raw(r);
			for (unsigned k = 0; k < 3u; k++) {
				dl_out(&o, " %04X", (unsigned)r[k] & 0xFFFFu);
			}
		}
#endif
#else
		dl_out(&o, "-");
#endif
		break;
	case 8: {
		// Chip 0's raw RSSI and noise as the radio task last read them, and its signal flag; a dead bus reads a constant.
		// Then the baseband's DMR sync (no beep while it holds, radio_d578uv.c beep_tone())
		uint16_t rssi, noise;
		bool signal;
		d578uv_rx_raw(&rssi, &noise, &signal);
		dl_out(&o, "rssi %u nz %u%s", (unsigned)rssi, (unsigned)noise, signal ? " sig" : " -");
#if CONFIG_DMR
		dl_out(&o, "%s", d578uv_modem_synced() ? " sync" : " -");
#endif
		break;
	}
	case 9: {
		// The ID database's NAND range (nand-blocks.md): logical blocks holding data, spare blocks, bad blocks, and
		// pages lost (unreadable when copied); "off" when it didn't mount (foreign data in it, the stats' first block)
		dl_out(&o, "iddb ");
#if CONFIG_NAND_STORAGE
		nand_blocks_stats_t st;
		nand_store_ext_stats(&st);
		if (st.status == NAND_BLOCKS_MOUNTED) {
			dl_out(&o, "%u free %u bad %u lost %u", (unsigned)st.blocks_used, (unsigned)st.blocks_free,
				(unsigned)st.blocks_bad, (unsigned)st.lost);
		} else {
			dl_out(&o, "off %u %u", (unsigned)st.status, (unsigned)st.foreign_block);
		}
#else
		dl_out(&o, "-");
#endif
		break;
	}
	case 10: {
		// The serial hand microphone: present, its frames accepted, bytes dropped and the key code held (hex)
		hal_hand_mic_stats_t hm;
		d578uv_hand_mic(&hm);
		dl_out(&o, "%s%u/%u k%02X", hm.present ? "hmic yes " : "hmic no ", (unsigned)hm.frames,
			(unsigned)hm.errors, (unsigned)hm.key & 0xFFu);
		break;
	}
	case 11:
		// The baseband's software and hardware versions and product as it reports them, the software version first so
		// a long answer cuts the product off rather than it
		dl_out(&o, "sct sw ");
#if CONFIG_DMR
		put_text(&o, SCT_IDENT_SW);
		if (sct_ident_supported() >= 0)
			dl_out(&o, "%s", sct_ident_supported() > 0 ? " [P]" : " [X]");
		dl_out(&o, " hw ");
		put_text(&o, SCT_IDENT_HW);
		dl_out(&o, " ");
		put_text(&o, SCT_IDENT_PRO);
#else
		dl_out(&o, "-");
#endif
		break;
#if D578UV_RF_WX
	case 13:
		// The RF chip class each slot's probe found, chips 0 to 3: qa (QA4818N), wx (WX4818N) or no
		dl_out(&o, "rf");
		for (uint8_t k = 0; k < 4u; k++) {
			uint8_t kind = d578uv_chip_kind(k);
			dl_out(&o, "%s", kind == D578UV_CHIP_WX ? " wx" : kind == D578UV_CHIP_QA ? " qa" : " no");
		}
		break;
#endif
	case DIAG_BT: {
		// The Bluetooth module: its state (probe, cut, boot, none, setup, on, off), its version and the APRS board's,
		// the board's APRS frames (FCS good / bad) and the supply restarts the probe made
		dl_out(&o, "bt ");
#if CONFIG_BT
		bt_diag_t bt;
		bt_dev_diag(&bt);
		dl_out(&o, "%s %s", bt.state, bt.module[0] != '\0' ? bt.module : "-");
		if (bt.board[0] != '\0') {
			dl_out(&o, " %s a%u/%u", bt.board, (unsigned)bt.aprs, (unsigned)bt.aprs_bad);
		}
		dl_out(&o, " r%u", (unsigned)bt.restarts);
#else
		dl_out(&o, "-");
#endif
		break;
	}
	case DIAG_MODEL: {
		// The model by the update mode's name and each side's first IF in MHz
		char m[D578UV_MODEL_LINE_MAX];
		d578uv_model_line(m, sizeof(m));
		dl_out(&o, "model %s", m);
		break;
	}
	case DIAG_PCM: {
		// The baseband's PCM stream (pcm_start): microphone blocks in, speaker blocks out, speaker blocks made but
		// never asked for, requests that came before a block was made, microphone blocks dropped while the codec
		// still ran on the previous one, stalls that set the stream up again, a transmission's
		// speaker stalls and the requests in it that took no block
		dl_out(&o, "pcm ");
#if CONFIG_DMR
		sct_dmr_stats_t st;
		sct_dmr_get_stats(&st);
		dl_out(&o, "%u spk %u lost %u wait %u miclost %u stall %u/%u/%u", (unsigned)st.pcm_mic,
			(unsigned)st.pcm_spk, (unsigned)st.pcm_spk_lost, (unsigned)st.pcm_spk_wait,
			(unsigned)st.pcm_mic_lost, (unsigned)st.pcm_stalls, (unsigned)st.spk_stalls,
			(unsigned)st.spk_held);
#else
		dl_out(&o, "-");
#endif
		break;
	}
	default:
		// Its customer ID and serial number
		dl_out(&o, "sct id ");
#if CONFIG_DMR
		put_bcd(&o, 0, 3);
		dl_out(&o, " sn ");
		put_bcd(&o, 3, 8);
#else
		dl_out(&o, "-");
#endif
		break;
	}
	*o.p = '\0';
	return true;
}

void d578uv_diag_reset(void)
{
#if CONFIG_DMR
	d578uv_pa_counts_reset();
#endif
}

#endif
