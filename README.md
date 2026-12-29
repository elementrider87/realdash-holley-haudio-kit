# realdash-holley-haudio-kit

Live Holley Terminator X / X Max data on a Haudio Android head unit, using a Waveshare USB-CAN-A
adapter and the [RealDash](https://realdash.net/) app.

Holley CAN bus > Waveshare USB-CAN-A > USB port on the Haudio > RealDash

![Page 1 of the dash](previews/page1_cyan_street.jpg)

*Shown in the RealDash simulator with no ECU connected, so some values read zero.*

## Start here

- **Using Claude or another AI?** Give it this link and say: "Read START_HERE_FOR_CLAUDE.md and
  INSTALL_GUIDE.md in this repo and walk me through building this for my car."
- **Doing it yourself?** Follow [INSTALL_GUIDE.md](INSTALL_GUIDE.md): parts, wiring, meter checks,
  RealDash settings and troubleshooting.

**Never connect 12V to CAN HIGH or CAN LOW.** Find the wires with a meter, not by color.

## What's here

- [`INSTALL_GUIDE.md`](INSTALL_GUIDE.md): the full wiring and setup guide, with Haudio notes.
- [`START_HERE_FOR_CLAUDE.md`](START_HERE_FOR_CLAUDE.md): instructions for an AI helping you.
- `Holley_RealDash_EDIT_ME.xml`: the RealDash CAN file. Replace `7FF` with your ECU's ID.
- `Holley_3Page_Dash.rd`: a finished three-page dash (pictures in `previews/`).
- `customize_kit.py`: sets the ECU ID, shift RPM and warning limits in copies of those two files.
- `make_realdash_xml.py`: writes the same XML from your ECU's serial number.
- `slcan_sim.py`: a fake CAN adapter that feeds RealDash test values, so you can build and test
  the screen at your desk.
- `images/`: cyan image parts for the dashboard (backgrounds, RPM bar sprite, warning tiles,
  lamps) to use in RealDash's dashboard editor.

## Why the XML has to be made for your ECU

Holley puts part of the ECU's serial number in every CAN ID:

```
frame id = 0x1E000000 | (channel index << 14) | 0x1000 | (serial & 0x7FF)
```

So an XML made for one ECU shows nothing on another. Make yours with:

```
python make_realdash_xml.py 123456        (your ECU's serial, from its label)
```

That writes `Holley_123456_dash.xml` with 21 channels: RPM, injector pulse width, AFR, target AFR,
timing, MAP, TPS, MAT, coolant, battery, oil and fuel pressure, boost, MPH, flex and wheel speed
inputs, fan 1 / fan 2 / fuel pump 2 status, gear and knock retard. To add a channel, add a line to
`CHANNELS` in the script (Holley channel index, name, RealDash target ID or `None`, units).

## Set up RealDash

1. Tap the top of the screen > **Garage** > your car > the dash inside the car > **Connections >
   Add > Adapters (CAN/LIN) > Waveshare USB-CAN-A > SERIAL/USB**.
2. Set baud 2000000, CAN speed 1000 kbps, EXTENDED frames, NORMAL mode, and pick your XML.
3. Load `Holley_3Page_Dash.rd` with **EDIT > FILE > LOAD**, or build your own screen with the
   parts in `images/`.

Menu names can differ a little between RealDash versions. An SLCAN adapter (CANable type) should also
work with this XML if you pick **SLCAN** instead of Waveshare.

## Test without the car

```
python slcan_sim.py --serial 123456 --state sweep
```

In RealDash use **SLCAN > WIFI/LAN**, IP `127.0.0.1`, port `35000`, with the same XML.
Scenarios: `idle`, `shift`, `warn`, `sweep`. With `--state-file state.txt` you can change the
scenario while it runs by writing one of those words into the file.

## Notes

- The fan status channels show Holley's built-in fan control. If your fans run from custom
  outputs, the fan lamps stay dark. Fix it with `customize_kit.py --fan1-output N` (also
  `--fan2-output` and `--fp2-output`).
- Tested in a real car: the wiring, adapter settings and XML with a Terminator X Max and a Haudio
  9" (Android 9). Tested in the RealDash simulator: the three-page dash file. Not tested:
  Terminator X (non-Max), Dominator, other screens, and dash files made by `customize_kit.py`.
- The dash file includes the [Inter](https://rsms.me/inter/) font (SIL Open Font License).

## Credits

- The channel layout and RealDash target IDs are based on RealDash's Holley Dominator /
  Terminator X example,
  [`dominator_and_terminator_x_can.xml`](https://github.com/janimm/RealDash-extras/blob/master/RealDash-CAN/XML-files/Holley/dominator_and_terminator_x_can.xml)
  in [janimm/RealDash-extras](https://github.com/janimm/RealDash-extras), which is released under
  the Unlicense. Like that file, this kit reads each Holley channel as one big-endian 32-bit float,
  and the 14 channels here that feed a RealDash gauge use the same channel numbers and target IDs.
- What this kit adds: the script that builds the frame IDs from your own ECU serial (the example's
  IDs are written for serial 0), the choice of 21 channels and their `HX` names, a few extra units,
  the dash file, the cyan images, and the test simulator.
- The XML follows RealDash's published CAN XML format.

## Disclaimer

Not made by or connected with Holley, RealDash or Haudio. Use at your own risk.

## License

MIT, for what this kit adds. See LICENSE. The channel layout it builds on comes from
RealDash-extras under the Unlicense.
