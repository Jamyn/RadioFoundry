<!-- SPDX-License-Identifier: MIT -->

# Emergency

Don't rely on the alarm and emergency calls for safety. The [Radio reference](23-radios.md) says what has been checked on each radio.

## When someone else declares an emergency

When the radio hears an emergency alarm, or plays a call marked as an emergency, to you or to a talkgroup you listen
to (including one you chose for now), it opens the emergency screen and plays an alert tone (a warble of about 1 s). A
radio with a vibration motor also vibrates four times, unless **Settings > Sound > Vibrate** is off. The screen shows EMERGENCY and the station's name or
ID.

<img src="../ux/screens/160x120i5/emergency.png" width="200" alt="An emergency received">

| Key | Does |
|---|---|
| **OK** | Acknowledge: closes the screen ("Emergency acknowledged") |
| **#** | Closes the screen and opens the actions for that station: talk to them, call them privately, radio check |
| **Back** | Hides the screen |

The same radio's emergency again within 30 s of its last activity (repeated alarms, the call that follows) doesn't
raise a second alert, even if another station raised an alert in between. The radio remembers the eight most
recently active emergency sources.

## Declaring an emergency

The radio core can send an emergency alarm and start an emergency call with a hot microphone. By default it sends the
alarm 3 times. Then it keys the transmitter for 10 s, so the people listening hear you without you pressing **PTT**. Every
call you make until you cancel carries the emergency flag and goes to the channel's talk target. Pressing **PTT**
during the hot mic takes over the transmission.

Hold the emergency key for 1.5 s. Only some radios have one from the start: look it up in your radio's key table in the
[Radio reference](23-radios.md) before you need it. A key marked SOS, or a **Power level** key, isn't an emergency key
on every radio. On a radio without one, set a side key's hold to **Emergency** in **Settings > Keys** or in the codeplug
([Settings](17-settings.md#keys-key-8)).

The screen says "EMERGENCY sent: hold again to cancel". Hold it again for 1.5 s to cancel ("Emergency canceled"). A
short press of a **Power level** key still changes the power level. Letting go before 1.5 s never starts an emergency.

The "EMERGENCY sent" message only confirms that you started the emergency. The radio shows it even where an emergency
can't start (see below), and then it sends nothing. The message doesn't confirm that all the alarm repeats went out or
that another radio received them.

Developers can also start and cancel it over the debug link:

```
tools/rfoundry_debug.py data emergency start
tools/rfoundry_debug.py data emergency cancel
```

The mode (alarm only, alarm then call, call only), the target, the number of alarms and the hot mic time are set the
same way (`tools/rfoundry_debug.py data em-settings`). See [docs/spec/dmr-emergency.md](../spec/dmr-emergency.md).

An emergency can start only on a DMR channel or the DMR VFO, and only when the radio can transmit there. It can't start
on an FM, P25, NXDN or YSF channel, a receive-only channel, a channel outside the radio's bands, in hotspot mode, or
without a DMR ID. Anything else that keeps the radio from transmitting, such as a critical battery, stops it too.
