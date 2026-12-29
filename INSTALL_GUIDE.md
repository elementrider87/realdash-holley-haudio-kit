# Haudio + Waveshare USB-CAN-A + Holley CAN + RealDash: install guide

## What this does and what you need

An Android screen running RealDash shows live data from a Holley Terminator X, Terminator X Max or Dominator ECU. A $19 USB-CAN adapter plugs into the Holley CAN bus (the same 4-pin bus a Holley dash or handheld uses) and into a USB port on the screen. The screen only reads data. It never changes the tune; Holley V3 on a laptop is still the only thing that writes to the ECU. Budget about 1 to 2 hours.

| Part | What to get | Approx. cost |
| --- | --- | --- |
| Screen | Any Android head unit or tablet with a USB host port (USB OTG). Tested on a Haudio 9" head unit (Android 9, 1280x720). A Haudio 7" should work the same way but has not been tested. | $90 to $150 |
| USB-CAN adapter | Waveshare USB-CAN-A (has H, L, G screw terminals and a 120 ohm switch) | $19 |
| CAN tap | One of: a Holley 4-pin CAN pigtail (SMI-CANPT Mizu pigtail), a Holley 558-465 CAN splitter, or a cut Holley CAN Y-cable lead | $20 to $45 |
| App | RealDash from the Play Store (full version is a one-time purchase) | $6 |
| Setup file | [Holley_RealDash_EDIT_ME.xml](Holley_RealDash_EDIT_ME.xml) in this repository (you edit 3 characters in it, Step 6) | free |
| Tools | Multimeter, solder + heat-shrink (or good butt connectors), zip ties | |

You do not need a laptop for any of this, and you do not change anything in the Holley tune.

## Wiring

Only three wires matter: CAN HIGH, CAN LOW and ground. The Holley CAN bus is 1 Mbit/s and must have exactly two 120 ohm terminators on it (60 ohm total), so a meter test decides one switch on the adapter.

**Safety first**

- Never connect 12V (or any power wire) to the H or L terminals. That is the one mistake that can damage the ECU or adapter.
- Swapping H and L, or getting the 120 ohm switch wrong, cannot hurt anything. It just shows no data until fixed.
- Do the wiring with the key off.

### Step 1: Find CAN HIGH and CAN LOW and measure the bus

1. Key OFF. Unplug whatever is on the 4-pin Holley CAN plug you will tap (old Holley dash, handheld, or a spare splitter leg).
2. Set the meter to ohms and measure between the two CAN wires at the open plug.
    - About 60 ohm: the bus already has both ends terminated. Set the adapter's 120 ohm switch to OFF.
    - About 120 ohm: the device you unplugged was one end. Set the 120 ohm switch to ON.
    - Open or very high: wrong pins or a broken wire. Stop and recheck.
3. Key ON, engine off. Measure volts from each CAN wire to ground:
    - CAN HIGH reads about 2.5 to 3.5V.
    - CAN LOW reads about 1.5 to 2.5V.
    - The higher one is HIGH. Go by this test, not by wire color. Colors differ between pigtails and cables (one install had brown = HIGH 3.3V and orange = LOW 2.3V; the SMI pigtail lists orange/black or tan = HIGH and orange = LOW).
    - A wire reading about 12V is power. Do not use it for CAN.

Note on the Holley laptop cable: it has its own terminator. If you leave it plugged into the bus permanently, include it when you meter (it changes 120 to 60). If you only plug it in while tuning, meter with it unplugged.

### Step 2: Wire the adapter

| From the Holley plug | To the Waveshare USB-CAN-A terminal |
| --- | --- |
| CAN HIGH | H |
| CAN LOW | L |
| Ground | G |
| +12V (if the plug has one) | Not used. Cut short, cap and tape it. |

- Twist the HIGH and LOW wires together and keep the stub from the Holley plug to the adapter short (about 12 inches).
- Solder and heat-shrink, or use the pigtail so you never cut the Holley harness.
- Plug the adapter's USB into a USB port on the screen. On head units with two rear USB leads, use one for the adapter and keep the other spare.

### Step 3: Power the screen

This is separate from the CAN wiring. Head units use their own power harness:

On the Haudio, and most other head units:

| Head unit wire | Goes to |
| --- | --- |
| Yellow | Constant 12V, fused (keeps the unit in sleep mode for fast starts) |
| Red | Switched 12V (key-on / ACC) |
| Black | Chassis ground |

Do not use any "CANBUS" or decoder plug that comes with a head unit's harness. That plug is for a steering-wheel box, not the Holley bus.

## Screen and RealDash setup

### Step 4: Prepare the Android screen

1. Install RealDash from the Play Store and buy the full version.
2. Copy the Holley XML file onto the screen: USB stick, email, Google Drive or a download, saved somewhere you can browse to (Downloads works).
3. Head units only: make sure the USB port is in HOST mode. If a factory or engineer menu ever switched it to device mode, the adapter and flash drives will not be seen. See "Haudio notes" below.
4. Make sure Android battery optimization is off for RealDash, and (optional) set RealDash as the app that opens on boot in the head unit's car settings.

### Step 5: Add the CAN connection in RealDash

In current RealDash versions, Settings > Connections does nothing. Use the Garage path:

1. Tap the top of the screen once to open the menu.
2. Tap Garage, then tap your car, then tap the dashboard shown inside the car.
3. Tap Connections, then Add.
4. Choose Adapters (CAN/LIN), then Waveshare USB-CAN-A (near the bottom of the list).
5. Connection type: SERIAL/USB.
6. Enter these settings:

| Setting | Value |
| --- | --- |
| Serial baud rate | 2000000 (try 1228800 if the gauges stutter) |
| CAN speed | 1000 kbps |
| Frame type | EXTENDED (29-bit) |
| Mode | NORMAL |
| Channel description file | The Holley XML file (you edit it in Step 6) |

7. When Android asks whether RealDash may use the USB device, tick "always allow" and tap OK.

Why NORMAL mode: on a CAN bus someone has to acknowledge each message. If the Holley dash or handheld is gone, the screen's adapter is the only listener, so it must ACK. NORMAL mode only sends those ACK bits; the XML file has no transmit frames, so RealDash never sends data to the ECU. Listen-only mode works only if another device on the bus (a Holley dash or handheld) is plugged in and powered.

## The XML file and how to match it to your ECU

The file is Holley_RealDash_EDIT_ME.xml. Every Holley ECU stamps its own ID into the end of each CAN message, so the file only works after you put your ECU's ID into it. That is a find-and-replace of three characters.

### Step 6: Find your ECU's ID and edit the file

1. Key ON. In RealDash, open the connection you made and open CAN Monitor (in the connection's settings).
2. You should see roughly 6,000 frames per second, with IDs like 1E0057FF, 1E0097FF, 1E0197FF.
3. The last three characters are your ECU's ID. In the file as sent they are 7FF, a placeholder. Yours will be different, for example 6A0.
4. Open the XML in any text editor (Notepad on a PC, or a text editor app on the screen).
5. Find-and-replace 7FF with your three characters. It appears exactly 21 times, only in the frame IDs. Use capital letters (6A0, not 6a0).
6. Save, copy it back to the screen, and pick it again in the connection's channel description file.

Other way to get the ID, without the screen: take the ECU serial number from Holley V3, divide by 2048, and convert the remainder to hex. Example: serial 100000, remainder 1696, hex 6A0.

### What the file gives you

Each value shows up twice: under RealDash's standard inputs (so stock gauges work right away) and under ECU Specific with an "HX" name (for custom gauges).

| HX name | Holley channel | Units |
| --- | --- | --- |
| HX 001 RPM | Engine RPM | rpm |
| HX 002 Inj PW | Injector pulse width | ms |
| HX 005 Target AFR | Target air/fuel ratio | AFR |
| HX 006 AFR | Measured AFR (wideband average) | AFR |
| HX 022 Timing | Ignition timing | deg |
| HX 023 Knock retard | Knock retard | deg |
| HX 028 MAP kPa | Manifold pressure | kPa |
| HX 126 Boost psi | Boost | psi |
| HX 029 TPS | Throttle position | % |
| HX 030 MAT | Manifold air temp | F |
| HX 031 Coolant | Coolant temp | F |
| HX 033 Battery | Battery voltage | V |
| HX 034 Oil psi | Oil pressure | psi |
| HX 035 Fuel psi | Fuel pressure | psi |
| HX 220 MPH | Vehicle speed | mph |
| HX 219 Gear | Current gear | |
| HX 044 / 045 Fan1, Fan2 status | Fan outputs on/off | |
| HX 046 FP2 status | Second fuel pump on/off | |
| HX 298 Flex Input1 | ECU input 1 (flex fuel % on the original car; yours may differ) | |
| HX 299 Wheel spd Input2 | ECU input 2 (wheel speed on the original car; yours may differ) | |

Do not rename the HX entries: a shared dash file finds its values by these exact names.

Oil pressure, fuel pressure, speed and gear only read correctly if those sensors are set up in your Holley tune. Units follow the ECU's settings; if temperatures read in C, your ECU is set to metric.

## Test, troubleshoot, extras

### Step 7: Check it works

Key ON, engine off: battery voltage, coolant, air temp and MAP (about 100 kPa) should look right. Start the engine: RPM, AFR and timing should move. If those match Holley V3 or your handheld, you are done.

| Symptom | Fix |
| --- | --- |
| CAN Monitor shows 0 frames | Swap H and L at the adapter (harmless). Recheck the ground. Check the 120 ohm switch against your Step 1 reading. Confirm CAN speed 1000 kbps and EXTENDED. |
| Frames show, gauges sit at zero | The three-character ECU ID in the XML does not match. Redo Step 6. |
| RealDash does not see the adapter | Unplug and replug the USB, accept the permission prompt, tick "always allow". On head units, check the USB port is in host mode. |
| Gauges stutter or freeze | Change serial baud to 1228800. Close other apps running in the background. |
| Data stops every time the Holley dash or handheld is unplugged | The adapter is in listen-only mode. Set it to NORMAL. |
| Everything reads zero (temperatures 32 F) right after you changed the XML | The wrong XML is selected on the Waveshare connection. Pick your edited copy of the Holley file again. |
| Fan or fuel pump lamps never light, but the fan or pump runs | The lamps read Holley's built-in fan and pump status. If your tune runs them from custom outputs, make the XML with `customize_kit.py --fan1-output 1` (and `--fan2-output`, `--fp2-output`), using your output numbers. |
| Speed, gear or oil pressure reads 0 | That sensor is not set up in the Holley tune, or not wired to the ECU. |

### Optional extras

- Custom dash: RealDash > tap the top of the screen > EDIT > FILE > LOAD to load [Holley_3Page_Dash.rd](Holley_3Page_Dash.rd) from this repository, or any other .rd dash file. Dash files do not hold the CAN connection, so Steps 5 and 6 still apply.
- Shift light: in the RealDash editor, add a trigger on RPM (for example above 6,500) that shows a red panel, and a second trigger below that RPM that hides it.
- Data logging: RealDash Settings > Application > Data Logging. Logs save as CSV under Internal storage > RealDash > Logs. Triggers can start logging above 300 RPM and stop it when RPM drops below 50. A sync app such as FolderSync can copy the logs to Google Drive over home Wi-Fi.
- Fast start on a head unit: keep the yellow wire on constant 12V so the unit sleeps instead of fully shutting off. Cold boots take 15 to 30 seconds; waking from sleep takes a few seconds.

## Haudio notes

These come from one Haudio 9" unit (model CVD9661-AJ, Android 9, 2 GB RAM). Other models may differ.

- **USB ports:** both rear USB leads work as host ports, so either one can take the Waveshare adapter. A quick test: if a flash drive shows up on that lead, the port is in host mode.
- **If a flash drive does not show up:** the USB mode setting is in Car Settings > Factory, behind a code that changes daily. The code is (year - 1000) followed by (day of the month + 10), using the date on the unit. Example: December 20, 2026 is 1026 then 30, so 102630. Set USB mode to **host**. Change nothing else in there.
- **Do not guess at other factory codes.** Some of them can reset the unit.
- **Open RealDash by itself:** Car Settings > General has a boot app setting.
- **Speed (optional):** turning off animations in Android's developer options and disabling apps you do not use (Chrome, Maps, YouTube) frees memory. Leave Google Play services, Car Settings, Bluetooth and anything named MCU or CAN alone.
- **RealDash updates:** if you turn off Play Store auto-updates, update RealDash by hand.
