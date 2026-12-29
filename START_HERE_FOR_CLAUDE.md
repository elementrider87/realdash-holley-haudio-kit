# Start here: recreate this Holley digital dash

**To the person:** give your Claude the link to this repository and say: "Read START_HERE_FOR_CLAUDE.md and INSTALL_GUIDE.md in this repo and walk me through building this for my car." If your Claude cannot open links, use Code > Download ZIP on GitHub and attach those two files.

**To Claude:** the rest of this file is for you. Your user wants to build the dash described here in their own car. Read it all, then read `INSTALL_GUIDE.md`, then ask the questions in section 3 before you give them any steps.

If you can only read web pages, these are the direct text links:

- https://raw.githubusercontent.com/elementrider87/realdash-holley-haudio-kit/main/INSTALL_GUIDE.md
- https://raw.githubusercontent.com/elementrider87/realdash-holley-haudio-kit/main/Holley_RealDash_EDIT_ME.xml
- https://raw.githubusercontent.com/elementrider87/realdash-holley-haudio-kit/main/customize_kit.py

If they only want the Waveshare adapter working on a Haudio, you need just the guide and the XML. The dash file is optional.

## 1. What they will end up with

A Haudio head unit (or another Android screen) in the car running the RealDash app, showing live data from a Holley Terminator X, Terminator X Max or Dominator ECU. Data path:

Holley CAN bus > Waveshare USB-CAN-A adapter > USB port on the Android screen > RealDash > dash file

The dash has three pages; swipe to change:

1. **Cyan Street**: shift bar across the top, tiles for boost, AFR, fuel pressure, coolant, oil and E85, big MPH, RPM and gear, odometer, tank miles and MPG.
2. **Original Black**: round tach and speedometer with digital readouts and bars.
3. **Horizon**: two tach halves that meet in the middle, with gear in the center.

All three pages have a red shift flash, red warnings and a recording light. The dash starts a RealDash log above 300 RPM and stops it below 50 RPM.

The dash only reads from the ECU. The tune is not changed.

## 2. Files in this repository

| File | Use |
| --- | --- |
| `INSTALL_GUIDE.md` | Parts, wiring, meter tests, RealDash connection, Haudio notes, troubleshooting. This is the source for all wiring steps. |
| `Holley_3Page_Dash.rd` | The finished RealDash dash. Loads as it is. |
| `Holley_RealDash_EDIT_ME.xml` | Tells RealDash how to read the Holley CAN data. Must be set to this car's ECU ID. |
| `customize_kit.py` | Makes a copy of the XML and the dash fitted to this car. Python 3, no packages. |
| `previews/` | A picture of each page, taken in the RealDash simulator. Zeros and red tiles there are only because no ECU was connected. |
| `make_realdash_xml.py` | Another way to make the XML, from the ECU serial number. Use it to add channels. |
| `slcan_sim.py` | Feeds RealDash test values at a desk, over Wi-Fi/LAN. In the car the adapter type is Waveshare, not SLCAN. |
| `images/` | Image parts for building your own page. |

## 3. Ask these first

1. Which ECU: Terminator X, Terminator X Max or Dominator? If it is not a Holley, stop: this XML will not work. The dash design could be reused, but it needs a different XML.
2. Which screen, and does it have a USB port that accepts devices (USB host)?
3. Is a Holley dash or handheld on the CAN bus now, and will it stay?
4. Shift RPM, boost warning, hot coolant temperature and low oil pressure for this engine. Do not guess these.
5. Is there a flex fuel sensor, and which ECU input number is it on?
6. Are oil pressure, fuel pressure and vehicle speed sensors set up in the Holley tune?
7. Do the fans and second fuel pump run from Holley's built-in fan and pump settings, or from custom outputs? If custom, which output numbers?
8. For MPG: engine size, cylinder count and injector size.

## 4. Values to change for each car

| Item | Value in this kit | How to change it |
| --- | --- | --- |
| ECU ID in the XML | 7FF (placeholder) | `--ecu-id`. **Required.** |
| Shift flash | 6,700 RPM | `--shift` |
| Boost warning | 12.9 psi | `--boost-high` |
| Coolant warning | 225 F | `--coolant-hot` |
| Low oil pressure warning | 10 psi | `--oil-low` |
| Flex fuel % | ECU input 1 | `--flex-input` |
| Fan 1, fan 2 and FP2 lamps | built-in fan and pump status | `--fan1-output`, `--fan2-output`, `--fp2-output` with the custom output number |
| Battery warning | below 11.5 V or above 15.5 V | RealDash editor |
| Knock retard warning | 2 degrees | RealDash editor |
| Odometer, engine and injector size | not in the files | RealDash Garage (step 5 below) |

Example:

```
python customize_kit.py --ecu-id 6A0 --shift 6500 --boost-high 15 --coolant-hot 220 --oil-low 15
```

It writes `My_Holley_RealDash.xml` and `My_Holley_Dash.rd` and leaves the originals alone. If you can run code, run it for them and hand back the two files.

Without Python:

- **XML:** replace all 21 copies of `7FF` with their ID in a text editor.
- **Dash:** in RealDash open EDIT, right-click a gauge (on a computer) and choose TRIGGERS. Change both the on and the off trigger. Triggers store metric values: coolant in C, boost and oil in bar.
- **Shift flash:** also change the range of the gauges `Shift flash 2` and `Shift flash 3`, to (shift - 1) and shift. Those are pages 2 and 3.

The painted yellow and red zones on the tachs are pictures. They stay where they are when the shift RPM changes. Page 1's tach ends at 7,000 RPM, and page 3's halves meet at 6,700.

**Do not rename any `HX ...` entry in the XML.** The dash finds its values by those exact names, and a renamed one stops reading.

## 5. Order of work

Give one step at a time and wait for the result.

1. **Wiring.** Follow guide Steps 1 to 3. Key off for wiring. Find CAN HIGH and CAN LOW with a meter, never by wire color. Never let 12V touch H or L.
2. **RealDash.** Follow guide Steps 4 and 5. Settings: Waveshare USB-CAN-A, SERIAL/USB, baud 2000000, 1000 kbps, EXTENDED, NORMAL.
3. **ECU ID.** Follow guide Step 6. Ask for a photo of CAN Monitor and read the last 3 characters of the IDs yourself. They should be the same on every line.
4. **Fit the files.** Run `customize_kit.py`, copy both new files to the screen, and select the new XML in the connection. Load the dash: tap the top of the screen > EDIT > FILE > LOAD, pick the .rd, then DONE.
5. **Car settings.**
    - GARAGE > tap the car > tap the name bar: enter the odometer. Set the fuel consumption correction factor to 1.0.
    - Engine panel: engine type, size and injector size. Injections per cycle is 1 for sequential injection.
    - SETTINGS > Units & Values: vehicle speed source ECU SPEED SENSOR, distance in miles, fuel consumption MPG US.
6. **Check it, key on, engine off.** Battery, coolant and air temperature should be believable, and MAP should be near 100 kPa at sea level (lower at altitude). Then start the engine and compare with the Holley software or handheld.
7. **Check the warnings on all three pages.** Swipe through each page with the engine off. OIL should be red on each, since oil pressure is zero.
8. **Logging (optional).** SETTINGS > Application > Data Logging: turn it on and choose a save folder.

At each fill-up, tap the gear (Quick settings) > "Trip B - Reset". That restarts tank miles and MPG. After the first full tank, compare RealDash's fuel used with the pump and adjust the correction factor. It will probably read high at first, because injector pulse width includes dead time.

## 6. If something is wrong

Use the table in the guide first. For this dash also check:

| Symptom | Likely cause |
| --- | --- |
| RPM and MPH work, but boost, AFR, oil or coolant do not | An `HX` name in the XML was changed, or a different XML is loaded |
| Everything is zero but CAN Monitor shows frames | Wrong ECU ID in the XML |
| E85 is wrong or zero | Flex fuel is on another input, or there is no sensor. Use `--flex-input`. |
| Fuel bar does not show the real level | Expected. The Holley data has no fuel level, so ignore that bar or delete it in the RealDash editor. |
| Fan or FP2 lamps stay dark while the fan or pump runs | The tune uses custom outputs. Use `--fan1-output`, `--fan2-output`, `--fp2-output`. |
| Odometer jumps back after a restart | Known RealDash bug. Re-enter it in the Garage. |
| Adding another channel | Frame ID = 0x1E001000 + (Holley channel number x 0x4000) + ECU ID. Value is a big-endian 32-bit float in bytes 0 to 3. Copy an existing frame. |

Do not edit the .rd file as text. It is a binary file. Use `customize_kit.py` or RealDash's own editor.

## 7. What has and has not been tested

Tell your user this plainly where it matters.

- **Worked in a real car:** the wiring, adapter settings and XML, with a Terminator X Max and a Haudio 9" Android 9 head unit. An earlier version of page 1 also ran live in the car. The custom output fix was confirmed there for the fan 1 lamp; fan 2 and FP2 use the same method but were not confirmed.
- **Worked in the RealDash simulator on Windows:** the three-page dash file and its shift flash at 6,700.
- **Not load-tested in RealDash:** files made by `customize_kit.py`. The script was checked to change only the intended numbers. Keep the original .rd as the fallback, and try the new one before relying on its warnings.
- **Not tested:** Terminator X (non-Max), Dominator, a Haudio 7", and other screens.

Do not rely on the screen as the only warning for oil pressure or coolant temperature until each one has been checked against a known good reading.
