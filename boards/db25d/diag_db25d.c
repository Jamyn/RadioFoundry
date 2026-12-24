// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// DB25-D diagnostics page lines: what the bring-up needs to see (docs/spec/hardware-db25d.md 10): the RF chips' IDs,
// the raw key scan (to place the keys), the ADC channels (the supply voltage), the host UART's overruns, the
// calibration page found and the PA values it gives, the NAND's ID, the storage on it and the settings it holds
#include "debuglink/dl_fmt.h"
#include <stddef.h>
#include "db25d.h"
#include "dmr_db25d.h"
#include "config.h"
#include "platform.h"
#include "settings/settings.h"

#if CONFIG_DIAG

// Lines 0-11 are always there; the storage lines (12-16) follow when it is built in, then the GPS line, then the DMR
// lines. The page lists lines until the first missing one, so each group starts right after the one before
#define DIAG_STORAGE_LINES	(CONFIG_NAND_STORAGE ? 5 : 0)
#define DIAG_GPS_LINE		(12 + DIAG_STORAGE_LINES)
#define DIAG_DMR_FIRST		(DIAG_GPS_LINE + 1)

bool db25d_diag_line(uint8_t i, char *buf, uint8_t len)
{
	if (len == 0) {
		return false;
	}
	dl_out_t o = { buf, buf + len - 1 };
	db25d_radio_diag_t d;
	db25d_radio_diag(&d);
	switch (i) {
	case 0:
		dl_out(&o, "rf %04X lo %04X %s", (unsigned)d.main_id & 0xFFFFu, (unsigned)d.lo_id & 0xFFFFu,
			d.variant);	// the batch code the pair gives (hardware-db25d.md 4.8)
		break;
	case 1:
		// 0x67's 9 bits, 0x65's 7 and the sub-audio status 0x0C (b10 CTCSS, b14 DCS, b15 inverted DCS)
		dl_out(&o, "rssi %03X n %02X c %04X", (unsigned)(d.rssi_raw & 0x1FFu) & 0xFFFu,
			(unsigned)(d.noise_raw & 0x7Fu) & 0xFFu, (unsigned)d.css_raw & 0xFFFFu);
		break;
	case 2:
		dl_out(&o, "keys %05X", (unsigned)db25d_input_raw() & 0xFFFFFu);
		break;
	case 3:
		dl_out(&o, "adc0 %u 2 %u", (unsigned)hrc_adc_read(0), (unsigned)hrc_adc_read(2));
		break;
	case 4:
		dl_out(&o, "adc6 %u 7 %u", (unsigned)hrc_adc_read(6), (unsigned)hrc_adc_read(7));
		break;
	case 5:
		dl_out(&o, "rf wr %u ovr %u", (unsigned)d.rf_writes, (unsigned)hrc_host_uart_overruns());
		break;
	case 6:
		dl_out(&o, "cal %s",
			db25d_cal_source() == DB25D_CAL_FLASH ? "flash #" :
			db25d_cal_source() == DB25D_CAL_NAND ? "nand #" : "none");
		if (db25d_cal_valid()) {
			dl_out(&o, "%u c %u", (unsigned)db25d_cal_counter(), (unsigned)db25d_cal_tx_center());
		}
		break;
	case 7:
		// The PA values the radio would use at 446 and 146 MHz, high / low: what to check against the stock radio
		dl_out(&o, "pa %u/%u %u/%u", (unsigned)db25d_cal_pa(446000000, true),
			(unsigned)db25d_cal_pa(446000000, false), (unsigned)db25d_cal_pa(146000000, true),
			(unsigned)db25d_cal_pa(146000000, false));
		break;
	case 8:
		// The NAND's ID (98 then the device) and how many page reads needed ECC corrections
		dl_out(&o, "nand ");
		if (nand_store_ready()) {
			dl_out(&o, "%04X ecc %u", (unsigned)nand_store_id() & 0xFFFFu,
				(unsigned)db25d_nand_corrected());
		} else {
			dl_out(&o, "none");
		}
		break;
	case 9: {
		// The mic connector's lines: level and changes seen by the key scan (PTA9 is also the PC link's RXD)
		uint16_t a9, c11;
		uint8_t lv = db25d_mic_lines(&a9, &c11);
		// The arm bits first: the counters grow, and a line past 32 characters is cut off on the screen
		uint8_t armed = db25d_input_ptt_armed();	// a low counts as PTT: a9/c11 (hardware-db25d.md 3.3)
		dl_out(&o, "mic %u%u a %u/%u c %u/%u ign %u", (unsigned)(armed & 1u), (unsigned)((armed >> 1) & 1u),
			(unsigned)(lv & 1u), (unsigned)a9, (unsigned)((lv >> 1) & 1u), (unsigned)c11,
			(unsigned)db25d_input_ptt_ignored());
		break;
	}
	case 10: {
		// The hand mic's last frame on the host UART and how many distinct frames were logged
		uint8_t b[6];
		uint8_t n = db25d_miccap_last(b, sizeof(b));
		dl_out(&o, "mrx %u:", (unsigned)db25d_miccap_count());
		for (uint8_t k = 0; k < n; k++) {
			dl_out(&o, " %02X", (unsigned)b[k] & 0xFFu);
		}
		break;
	}
	case 11:
		// The TX drive a keyup at the tuned frequency would use, low / high (0: TX refused here), and the TX state
		dl_out(&o, "tx %uk pa %u/%u%s", (unsigned)(d.hz / 1000u), (unsigned)d.pa_low, (unsigned)d.pa_high,
			d.transmitting ? " ON" : "");
		break;
#if CONFIG_NAND_STORAGE
	case 12:
	case 13:
	case 14: {
		// The storage layer over RadioFoundry's NAND range (hardware-db25d.md 6.6): blocks in use, free and bad; then records
		// written, block erases, blocks emptied by garbage collection and pages that read back wrong since boot;
		// then torn pages the mount set aside, blocks retired since boot and the next sequence number
		nand_sectors_stats_t st;
		nand_store_stats(&st);
		dl_out(&o, "nst ");
		if (nand_store_flash.size == 0) {
			if (st.status == NAND_SECTORS_FOREIGN && i == 12) {
				// Data RadioFoundry didn't write in its range: nothing touched, no storage. The physical block and how many
				dl_out(&o, "foreign %u n%u",
					(unsigned)(db25d_nand_first_block() + DB25D_NAND_IDDB_BLOCKS +
						st.foreign_block),
					(unsigned)st.foreign);
			} else if (i == 12) {
				dl_out(&o, "none");
			} else if (i == 13) {
				// The mount status (nand_sectors_status_t): 0 never mounted (no NAND), 2 bad set-up, 3 foreign
				dl_out(&o, "st%u", (unsigned)st.status);
			} else {
				dl_out(&o, "-");
			}
		} else if (i == 12) {
			dl_out(&o, "u%u f%u bad%u", (unsigned)st.blocks_used, (unsigned)st.blocks_free,
				(unsigned)st.blocks_bad);
		} else if (i == 13) {
			dl_out(&o, "w%u e%u gc%u x%u", (unsigned)st.writes, (unsigned)st.erases, (unsigned)st.gc_blocks,
				(unsigned)st.verify_fails);
		} else {
			dl_out(&o, "t%u r%u #%u", (unsigned)st.torn, (unsigned)st.retired, (unsigned)st.seq);
		}
		break;
	}
	case 15: {
		// The settings: how they were loaded at boot, the newest record's number, saves and failed saves since boot
		static const char *const load[] = { "ram", "dflt", "load", "upgr", "frgn" };
		settings_stats_t st;
		settings_get_stats(&st);
		dl_out(&o, "set %s #%u s%u f%u", st.load < sizeof(load) / sizeof(load[0]) ? load[st.load] : "?",
			(unsigned)st.seq, (unsigned)st.saves, (unsigned)st.failures);
		break;
	}
	case 16: {
		// The ID database's NAND range (nand-blocks.md): logical blocks holding data, spare blocks, bad blocks, and
		// pages lost (unreadable when copied); "off" and the mount status when it didn't mount, and the first foreign
		// block when foreign data stopped it
		nand_blocks_stats_t st;
		nand_store_ext_stats(&st);
		dl_out(&o, "iddb ");
		if (st.status == NAND_BLOCKS_MOUNTED) {
			dl_out(&o, "%u free %u bad %u lost %u", (unsigned)st.blocks_used, (unsigned)st.blocks_free,
				(unsigned)st.blocks_bad, (unsigned)st.lost);
		} else {
			dl_out(&o, "off %u", (unsigned)st.status);
			if (st.status == NAND_BLOCKS_FOREIGN) {
				dl_out(&o, " %u", (unsigned)(db25d_nand_first_block() + st.foreign_block));
			}
		}
		break;
	}
#endif
	default:
		if (i == DIAG_GPS_LINE) {
			// The GPS module on UART2 (platform/hrc7000/gps_hrc.c): heard, valid / bad sentences, bytes received. "b0"
			// with the module powered: the RXD pad's mux or the power pin's level (GPS_POWER_ON_LEVEL)
#if CONFIG_GPS
			uint32_t good, bad, n, baud;
			board_gps_counts(&good, &bad, &n, &baud);
			dl_out(&o, "%s%u/%u b%u%s", board_has_gps() ? "gps yes " : "gps no ", (unsigned)good,
				(unsigned)bad, (unsigned)n, board_gps_running() ? " on" : " off");
#else
			dl_out(&o, "gps not built");
#endif
			break;
		}
#if CONFIG_DMR
		// The DMR modem counters, then the codec in the slot and the AF phase range the modem saw
		// (a value that stays within a few counts means no audio reaches the modem's ADC, modem-hrc7000.md 2.1)
		if (i >= DIAG_DMR_FIRST && i < DIAG_DMR_FIRST + HRC_DMR_DIAG_LINES) {
			return hrc_dmr_stats_line((uint8_t)(i - DIAG_DMR_FIRST), buf, len);
		}
		if (i == DIAG_DMR_FIRST + HRC_DMR_DIAG_LINES) {
			uint32_t ph = db25d_dmr_phase();
			dl_out(&o, "cdc ");
			if (hrc_vocoder_tag() != 0) {
				dl_out(&o, "%u", (unsigned)hrc_vocoder_tag());
			} else {
				dl_out(&o, "none");
			}
			dl_out(&o, " ph %d/%d", (int)((int32_t)(ph << 2) >> 18),	// b29:16, a 14-bit signed value
				(int)((int32_t)(ph << 18) >> 18));			// b13:0
			break;
		}
#if DB25D_DMR_TX
		if (i == DIAG_DMR_FIRST + HRC_DMR_DIAG_LINES + 1) {
			// DMR TX bursts (4.5): TX-on and TX-off sequences run, RF RX interrupts seen, what woke the last TX-off
			// (R: RF RX interrupt, T: slot tick, A: abort), and how many ramp downs started late, the last by how much
			hrc_rfburst_stats_t t;
			hrc_rfburst_stats(&t);
			dl_out(&o, "b%u/%u rx%u %c L%u/%u", (unsigned)t.bursts, (unsigned)t.ends, (unsigned)t.rfrx_ints,
				t.last_by != 0 ? t.last_by : '-',	// R, T, A or B (dmr_rfburst.h)
				(unsigned)t.late, (unsigned)t.last_late_us);
			break;
		}
		if (i == DIAG_DMR_FIRST + HRC_DMR_DIAG_LINES + 2) {
			// The TX-on timing since the key-up (hrc_rfburst_stats_t), in us: the RF task's wake (largest), the PA up
			// after the RF TX interrupt (smallest..largest; the first symbol is at lead x 100 + 850), an interrupt off
			// its grid
			hrc_rfburst_stats_t t;
			hrc_rfburst_stats(&t);
			dl_out(&o, "up w%u u%u..%u g%u/%u", (unsigned)t.wake_max_us, (unsigned)t.up_min_us,
				(unsigned)t.up_max_us, (unsigned)t.grid_max_us, (unsigned)t.regridded);
			break;
		}
#endif
#endif
		return false;
	}
	*o.p = '\0';
	return true;
}

void db25d_diag_reset(void)
{
	db25d_mic_lines_reset();
	db25d_miccap_arm();
#if CONFIG_DMR
	hrc_dmr_stats_reset();
#endif
}

#endif
