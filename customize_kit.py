#!/usr/bin/env python3
"""Fit the setup file and the dash file to one car. Python 3, no packages needed.

Example:
  python customize_kit.py --ecu-id 6A0 --shift 6500 --boost-high 15 --coolant-hot 220 --oil-low 15

Writes My_Holley_RealDash.xml and My_Holley_Dash.rd next to this script.
The original files are never changed. Anything you leave out keeps its original value.
"""
import argparse, pathlib, re, struct

HERE = pathlib.Path(__file__).resolve().parent
PSI_TO_BAR = 0.0689476


def ecu_id(text):
    if not re.fullmatch(r"[0-9A-Fa-f]{3}", text) or int(text, 16) > 0x7FF:
        raise argparse.ArgumentTypeError("use the last 3 characters of the CAN IDs, 000 to 7FF")
    return text.upper()


def move_frame(xml, old_channel, new_channel):
    """Feed a dash value from another Holley channel. The value keeps its HX name."""
    old, new = ("0x%08X" % (0x1E001000 | (c << 14) | 0x7FF) for c in (old_channel, new_channel))
    if old == new:
        return xml
    xml = re.sub(r'    <frame id="%s".*?</frame>\r?\n' % new, "", xml, flags=re.S)
    return xml.replace(old, new)


def build_xml(ident, flex_input=None, fan1_output=None, fan2_output=None, fp2_output=None):
    xml = (HERE / "Holley_RealDash_EDIT_ME.xml").read_text(encoding="utf-8")
    if flex_input is not None:
        xml = move_frame(xml, 298, 297 + flex_input)
    # Lamps read Holley's built-in fan/pump status unless a custom output number is given.
    for channel, output in ((44, fan1_output), (45, fan2_output), (46, fp2_output)):
        if output is not None:
            xml = move_frame(xml, channel, 377 + output)
    return re.sub(r'(id="0x[0-9A-F]{5})7FF"', lambda m: m.group(1) + ident + '"', xml)


def text(s):
    return struct.pack("<i", len(s)) + s.encode("utf-16-le")


def set_trigger(data, name, value):
    """The threshold is a float 28 bytes after the trigger's name."""
    key = text(name)
    spots = [m.end() for m in re.finditer(re.escape(key), data)]
    spots = [p for p in spots if data[p + 20:p + 24] == b"\x00\x00\x80\x3f"]
    if len(spots) != 1:
        raise SystemExit("trigger %r not found once; use the RealDash editor instead" % name)
    struct.pack_into("<f", data, spots[0] + 28, value)


def set_shift_panel(data, name, rpm):
    """Pages 2 and 3 flash through a bar gauge whose range is (shift - 1) to shift."""
    start = data.index(text(name))
    end = start + 1400
    for old, new in ((6699.0, rpm - 1), (6700.0, rpm)):
        old_b = struct.pack("<f", old)
        pos = data.find(old_b, start, end)
        if pos < 0:
            raise SystemExit("range not found in %r; use the RealDash editor instead" % name)
        while pos >= 0:
            struct.pack_into("<f", data, pos, new)
            pos = data.find(old_b, pos + 4, end)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--ecu-id", type=ecu_id, required=True, help="last 3 characters of the IDs in RealDash's CAN Monitor")
    a.add_argument("--flex-input", type=int, help="ECU input number carrying flex fuel %% (original: 1)")
    a.add_argument("--fan1-output", type=int, help="custom output number that runs fan 1, if it is not the built-in fan control")
    a.add_argument("--fan2-output", type=int, help="custom output number that runs fan 2")
    a.add_argument("--fp2-output", type=int, help="custom output number that runs fuel pump 2")
    a.add_argument("--shift", type=float, help="shift flash RPM (original: 6700)")
    a.add_argument("--boost-high", type=float, help="boost warning, psi (original: 12.9)")
    a.add_argument("--coolant-hot", type=float, help="coolant warning, F (original: 225)")
    a.add_argument("--oil-low", type=float, help="low oil pressure warning, psi (original: 10)")
    o = a.parse_args()
    if o.flex_input is not None and not 1 <= o.flex_input <= 80:
        a.error("--flex-input must be 1 to 80")
    outputs = [n for n in (o.fan1_output, o.fan2_output, o.fp2_output) if n is not None]
    if any(not 1 <= n <= 20 for n in outputs):
        a.error("custom output numbers must be 1 to 20")
    if len(set(outputs)) != len(outputs):
        a.error("each lamp needs its own custom output number")
    if o.shift is not None and not 1000 <= o.shift <= 7000:
        a.error("--shift must be 1000 to 7000; page 1's tach ends at 7000")

    (HERE / "My_Holley_RealDash.xml").write_text(
        build_xml(o.ecu_id, o.flex_input, o.fan1_output, o.fan2_output, o.fp2_output), encoding="utf-8")

    source = (HERE / "Holley_3Page_Dash.rd").read_bytes()
    data = bytearray(source)
    if o.shift is not None:
        set_trigger(data, "Shift flash on", o.shift - 1)
        set_trigger(data, "Shift flash off", o.shift)
        set_shift_panel(data, "Shift flash 2", o.shift)
        set_shift_panel(data, "Shift flash 3", o.shift)
    if o.boost_high is not None:
        set_trigger(data, "Boost high", o.boost_high * PSI_TO_BAR)
        set_trigger(data, "Boost ok", (o.boost_high - 0.4) * PSI_TO_BAR)
    if o.coolant_hot is not None:
        set_trigger(data, "Coolant hot", (o.coolant_hot - 32) / 1.8)
        set_trigger(data, "Coolant ok", (o.coolant_hot - 5 - 32) / 1.8)
    if o.oil_low is not None:
        set_trigger(data, "Oil low", o.oil_low * PSI_TO_BAR)
        set_trigger(data, "Oil ok", (o.oil_low + 2) * PSI_TO_BAR)
    (HERE / "My_Holley_Dash.rd").write_bytes(data)
    print("Wrote My_Holley_RealDash.xml and My_Holley_Dash.rd")


if __name__ == "__main__":
    main()
