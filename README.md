# realdash-holley-haudio-kit

A kit for running a [RealDash](https://realdash.net/) gauge screen on an Android head unit (built
around a Haudio unit) from a Holley Terminator X / X Max over CAN.

## What's here

- `make_realdash_xml.py`: writes the RealDash CAN XML for **your** ECU.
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

1. Add a connection: **Adapters (CAN/LIN) > SLCAN**, pick your USB CAN adapter at 1 Mbit/s, and
   load the XML you made. Menu names can differ a little between RealDash versions.
2. Build the screen in RealDash's editor with the images in `images/`.

## Test without the car

```
python slcan_sim.py --serial 123456 --state sweep
```

In RealDash use **SLCAN > WIFI/LAN**, IP `127.0.0.1`, port `35000`, with the same XML.
Scenarios: `idle`, `shift`, `warn`, `sweep`. With `--state-file state.txt` you can change the
scenario while it runs by writing one of those words into the file.

## Notes

- The fan status channels show Holley's built-in fan control. If your fans run from custom
  outputs, the fan lamps may stay dark.
- Fonts are not included. [Inter](https://rsms.me/inter/) (SIL Open Font License) matches the
  look.

## Credits

- The channel layout and RealDash target IDs are based on RealDash's Holley Dominator /
  Terminator X example,
  [`dominator_and_terminator_x_can.xml`](https://github.com/janimm/RealDash-extras/blob/master/RealDash-CAN/XML-files/Holley/dominator_and_terminator_x_can.xml)
  in [janimm/RealDash-extras](https://github.com/janimm/RealDash-extras), which is released under
  the Unlicense. Like that file, this kit reads each Holley channel as one big-endian 32-bit float,
  and the 14 channels here that feed a RealDash gauge use the same channel numbers and target IDs.
- What this kit adds: the script that builds the frame IDs from your own ECU serial (the example's
  IDs are written for serial 0), the choice of 21 channels and their `HX` names, a few extra units,
  the cyan images, and the test simulator.
- The XML follows RealDash's published CAN XML format.

## Disclaimer

Not made by or connected with Holley, RealDash or Haudio. Use at your own risk.

## License

MIT, for what this kit adds. See LICENSE. The channel layout it builds on comes from
RealDash-extras under the Unlicense.
