// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// GD-88 SoC A diagnostics page lines: what the bring-up needs to see: the RF chips' IDs, the raw key scan (to name
// the keys), the ADC channels, the serial chain's outputs, the host UART's overruns, the calibration page and the PA
// values it gives, the NAND, the link to SoC B, the storage and the settings, the GPS and the DMR modem
#include "debuglink/dl_fmt.h"
#include <stddef.h>
#include "gd88.h"
#include "config.h"
#include "platform.h"
#include "settings/settings.h"

#if CONFIG_DIAG

// Lines 0-14 are always there; the storage lines (15-19) follow when it is built in, then the GPS line, then the DMR
// lines. The page lists lines until the first missing one, so each group starts right after the one before
#define DIAG_FIXED_LINES	15
#define DIAG_STORAGE_LINES	(CONFIG_NAND_STORAGE ? 5 : 0)
#define DIAG_GPS_LINE		(DIAG_FIXED_LINES + DIAG_STORAGE_LINES)
#define DIAG_DMR_FIRST		(DIAG_GPS_LINE + 1)

bool gd88_diag_line(uint8_t i, char *buf, uint8_t len)
{
	if (len == 0) {
		return false;
	}
	dl_out_t o = { buf, buf + len - 1 };
	gd88_radio_diag_t d;
	gd88_radio_diag(&d);
	switch (i) {
	case 0:
		dl_out(&o, "rf %04X lo %04X", (unsigned)d.main_id & 0xFFFFu, (unsigned)d.lo_id & 0xFFFFu);
		break;
	case 1:
		dl_out(&o, "rssi %04X n %04X", (unsigned)d.rssi_raw & 0xFFFFu, (unsigned)d.noise_raw & 0xFFFFu);
		break;
	case 2:			// the key lines, then the knob's power switch (1 = off)
		dl_out(&o, "keys %05X off %u", (unsigned)gd88_input_raw() & 0xFFFFFu,
			(unsigned)gd88_power.switch_off());
		break;
	case 3:
		dl_out(&o, "adc0 %u 1 %u 2 %u", (unsigned)hrc_adc_read(GD88_ADC_MIC),
			(unsigned)hrc_adc_read(GD88_ADC_VOLUME), (unsigned)hrc_adc_read(GD88_ADC_BATTERY));
		break;
	case 4:		// raw then mV, as the other radios (the HIL voltage test reads both)
		dl_out(&o, "bat %u %umV vol %u", (unsigned)hrc_adc_read(GD88_ADC_BATTERY),
			(unsigned)gd88_power.battery_mv(), (unsigned)gd88_power.volume());
		break;
	case 5:		// ue: the UART flagged a character, its FIFO overran (interrupts held off)
		dl_out(&o, "rf wr %u ovr %u ue %u", (unsigned)d.rf_writes, (unsigned)hrc_host_uart_overruns(),
			(unsigned)hrc_host_uart_line_errors());
		break;
	case 6:
		dl_out(&o, "cal %s",
			gd88_cal_source() == GD88_CAL_FLASH ? "flash #" :
			gd88_cal_source() == GD88_CAL_NAND ? "nand #" : "none");
		if (gd88_cal_valid()) {
			dl_out(&o, "%u c %u", (unsigned)gd88_cal_counter(), (unsigned)gd88_cal_tx_center());
		}
		break;
	case 7:
		// The PA values the page gives at 446 and 146 MHz, high / low
		dl_out(&o, "pa %u/%u %u/%u", (unsigned)gd88_cal_pa(446000000, true),
			(unsigned)gd88_cal_pa(446000000, false), (unsigned)gd88_cal_pa(146000000, true),
			(unsigned)gd88_cal_pa(146000000, false));
		break;
	case 8:
		// The NAND's ID (98 then the device) and how many page reads needed ECC corrections
		dl_out(&o, "nand ");
		if (nand_store_ready()) {
			dl_out(&o, "%04X ecc %u", (unsigned)nand_store_id() & 0xFFFFu, (unsigned)gd88_nand_corrected());
		} else {
			dl_out(&o, "none");
		}
		break;
	case 9: {
		// The serial chain's 64 outputs (chain_gd88.c), high word then low
		uint64_t c = gd88_chain_shadow();
		dl_out(&o, "chain %08X %08X", (unsigned)(c >> 32), (unsigned)c);
		break;
	}
	case 10:
		// Key scans with PTA9 low that the shared-line gate took for serial data
		dl_out(&o, "ptt ign %u", (unsigned)gd88_input_ptt_ignored());
		break;
	case 11:
		// The page's PA rows at the tuned frequency, low / high (0: TX refused here), and the TX state; the levels' drives
		// are in the core view (tx_drive)
		dl_out(&o, "tx %uk pa %u/%u%s", (unsigned)(d.hz / 1000u), (unsigned)d.pa_low, (unsigned)d.pa_high,
			d.transmitting ? " ON" : "");
		break;
	case 12: {
		// SoC B over UART3: up, its protocol version and flags, its firmware; then frames, bad frames, tunes sent and
		// resent, and the UART's overruns and line errors
		gd88_rx2_diag_t r;
		gd88_rx2_diag(&r);
		dl_out(&o, "b %s%u f%02X %s", r.up ? "up v" : "down v", (unsigned)r.version, (unsigned)r.flags & 0xFFu,
			r.fw);
		break;
	}
	case 13: {
		gd88_rx2_diag_t r;
		gd88_rx2_diag(&r);
		dl_out(&o, "bl %u x%u t%u/%u o%u e%u", (unsigned)r.frames, (unsigned)r.bad, (unsigned)r.tunes,
			(unsigned)r.resent, (unsigned)r.uart.overruns, (unsigned)r.uart.line_errors);
		break;
	}
	case 14:
		// The display: the panel variant in use (ili9341.h), what chose it and the panel's ID
		dl_out(&o, "lcd v%u %s id %04X", (unsigned)gd88_panel_variant(), gd88_panel_source(),
			(unsigned)gd88_panel_id() & 0xFFFFu);
		break;
#if CONFIG_NAND_STORAGE
	case 15:
	case 16:
	case 17: {
		// The storage layer over RadioFoundry's NAND range : blocks in use, free and bad; then records
		// written, block erases, blocks emptied by garbage collection and pages that read back wrong since boot;
		// then torn pages the mount set aside, blocks retired since boot and the next sequence number
		nand_sectors_stats_t st;
		nand_store_stats(&st);
		dl_out(&o, "nst ");
		if (nand_store_flash.size == 0) {
			if (st.status == NAND_SECTORS_FOREIGN && i == 15) {
				// Data RadioFoundry didn't write in its range: nothing touched, no storage. The physical block and how many
				dl_out(&o, "foreign %u n%u", (unsigned)(GD88_NAND_RFOUNDRY_FIRST + st.foreign_block),
					(unsigned)st.foreign);
			} else if (i == 15) {
				dl_out(&o, "none");
			} else if (i == 16) {
				// The mount status (nand_sectors_status_t): 0 never mounted (no NAND), 2 bad set-up, 3 foreign
				dl_out(&o, "st%u", (unsigned)st.status);
			} else {
				dl_out(&o, "-");
			}
		} else if (i == 15) {
			dl_out(&o, "u%u f%u bad%u", (unsigned)st.blocks_used, (unsigned)st.blocks_free,
				(unsigned)st.blocks_bad);
		} else if (i == 16) {
			dl_out(&o, "w%u e%u gc%u x%u", (unsigned)st.writes, (unsigned)st.erases, (unsigned)st.gc_blocks,
				(unsigned)st.verify_fails);
		} else {
			dl_out(&o, "t%u r%u #%u", (unsigned)st.torn, (unsigned)st.retired, (unsigned)st.seq);
		}
		break;
	}
	case 18: {
		// The settings: how they were loaded at boot, the newest record's number, saves and failed saves since boot
		static const char *const load[] = { "ram", "dflt", "load", "upgr", "frgn" };
		settings_stats_t st;
		settings_get_stats(&st);
		dl_out(&o, "set %s #%u s%u f%u", st.load < sizeof(load) / sizeof(load[0]) ? load[st.load] : "?",
			(unsigned)st.seq, (unsigned)st.saves, (unsigned)st.failures);
		break;
	}
	case 19: {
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
				dl_out(&o, " %u", (unsigned)(GD88_NAND_IDDB_FIRST + st.foreign_block));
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
			uint32_t ph = gd88_dmr_phase();
			dl_out(&o, "codec ");	// three digits, as the other radios print it (the HIL codec check)
			if (hrc_vocoder_tag() != 0) {
				dl_out(&o, "%s%u", hrc_vocoder_tag() < 100 ? "0" : "", (unsigned)hrc_vocoder_tag());
			} else {
				dl_out(&o, "none");
			}
			dl_out(&o, " ph %d/%d", (int)((int32_t)(ph << 2) >> 18),	// b29:16, a 14-bit signed value
				(int)((int32_t)(ph << 18) >> 18));			// b13:0
			break;
		}
		if (i == DIAG_DMR_FIRST + HRC_DMR_DIAG_LINES + 3) {
			// The speaker path: the amplifier, its requests (FM receive audio open, the modem's PCM) and the modem's
			// ring play. The amplifier on with neither request, or for the PCM with ring play off, sounds as a hum
			dl_out(&o, "spk a%u o%u p%u r%u", (unsigned)gd88_path_speaker_wanted(), (unsigned)d.audio_open,
				(unsigned)d.pcm_on, (unsigned)gd88_dmr_ring_play());
			break;
		}
#if GD88_TX
		if (i == DIAG_DMR_FIRST + HRC_DMR_DIAG_LINES + 1) {
			// DMR TX bursts: TX-on and TX-off sequences run, RF RX interrupts seen, what woke the last TX-off
			// (R: RF RX interrupt, T: slot tick, A: abort), and how many ramp downs started late, the last by how much
			hrc_rfburst_stats_t t;
			hrc_rfburst_stats(&t);
			dl_out(&o, "b%u/%u rx%u%s L%u/%u", (unsigned)t.bursts, (unsigned)t.ends, (unsigned)t.rfrx_ints,
				t.last_by == 'R' ? " R" : t.last_by == 'T' ? " T" : t.last_by == 'A' ? " A" : " -",
				(unsigned)t.late, (unsigned)t.last_late_us);
			break;
		}
		if (i == DIAG_DMR_FIRST + HRC_DMR_DIAG_LINES + 2) {
			// The TX-on timing since the key-up, in us: the RF task's wake (largest), the PA up after the RF TX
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
#endif
		return false;
	}
	*o.p = '\0';
	return true;
}

void gd88_diag_reset(void)
{
#if CONFIG_DMR
	hrc_dmr_stats_reset();
#endif
}

#endif
