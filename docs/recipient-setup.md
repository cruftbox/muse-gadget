# Setting up your Muse gadget

This guide is for the person who received a gadget that has already been
flashed with the Muse firmware. It covers everything from unboxing to the
first spoken reply. If you are using an AI assistant to help, give it this
whole page; the last section, [Notes for an AI assistant](#notes-for-an-ai-assistant),
has the technical details it will need.

The gadget is a Waveshare ESP32-S3-Touch-LCD-1.54: a small board with a
240 x 240 touch screen, two microphones, a speaker, a USB-C port and three
buttons. It talks to your Muse account over Wi-Fi. Spoken replies use your own
Wit.ai account.

Setup has four stages, in this order:

1. Get your Muse SDK token.
2. Load the SDK token into the gadget over USB (the only step that needs a
   computer).
3. Pair the gadget with the Muse app and give it Wi-Fi.
4. Give the gadget your Wit.ai token so it can speak.

Stages 1 and 2 must come before stage 3. Pairing fails without the SDK token.

## What you need

- The gadget and a **USB-C data cable**. Some USB-C cables carry power only and
  will not work for stage 2. If the computer never sees the gadget, try another
  cable first.
- A Windows or macOS computer for stage 2. You will install Python and one
  small Python package on it.
- A phone with the Muse app, signed in to your Muse account.
- A **2.4 GHz** Wi-Fi network and its password. The ESP32-S3 chip has no 5 GHz
  radio. Most home routers broadcast both bands under one name, which is fine.
- A Wit.ai account (free, signs in with a Meta account) for stage 4.

## The buttons

- **+/KEY**: hold to record a voice request, release to send it.
- **BOOT/-**: auxiliary control.
- **PWR**: sleep and shutdown.

The screen is a touchscreen; settings are reached from the on-screen menu.

## Stage 1: Get your Muse SDK token

1. Sign in at <https://gadgets.muse.ai/settings/sdk-tokens> with the same Muse
   account you will use in the Muse app.
2. Create a token and copy it. It starts with `mgst_` and is 48 characters
   long in total.
3. Keep it somewhere private until stage 2. Treat it like a password: do not
   paste it into a chat (including an AI chat), an email, a screenshot or a
   file you share. The terms are at <https://gadgets.muse.ai/sdk-terms>.

## Stage 2: Load the SDK token over USB

The gadget accepts the token as a line of text over its USB serial port. The
script below does that for you, checks the reply, and never shows the token on
screen.

### 2a. Install Python and pyserial

**Windows:** install Python 3 from <https://www.python.org/downloads/>. On the
first installer screen, tick **Add python.exe to PATH**. Then open
**PowerShell** and run:

```
py -m pip install pyserial
```

**macOS:** open **Terminal**. If `python3 --version` prints a version, Python
is already present; otherwise install it from <https://www.python.org/downloads/>.
Then run:

```
python3 -m pip install pyserial
```

### 2b. Save the script

Save the following as a file named `load_sdk_token.py`, for example in your
Downloads folder. Save it as plain text (Notepad on Windows, TextEdit in
**Format > Make Plain Text** mode on macOS).

```python
"""Load a Muse SDK token into a Muse gadget over USB serial.

Usage: python load_sdk_token.py [PORT]
Without PORT it finds the gadget by its USB ID (303A:1001).
The token is typed at a hidden prompt; it is never printed.
"""
import getpass
import sys
import time

import serial
from serial.tools import list_ports

USB_ID = (0x303A, 0x1001)  # ESP32-S3 built-in USB Serial/JTAG
TOKEN_LEN = 48
TOKEN_CHARS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-")


def find_port():
    found = [p.device for p in list_ports.comports() if (p.vid, p.pid) == USB_ID]
    if not found:
        sys.exit("No gadget found on USB. Check the cable (it must carry data) and try again.")
    if len(found) > 1:
        sys.exit(f"Several gadgets found: {', '.join(found)}. Run again with the port name.")
    return found[0]


def token_ok(t):
    return (len(t) == TOKEN_LEN and t.startswith("mgst_")
            and set(t[5:]) <= TOKEN_CHARS and t[-1] in "AEIMQUYcgkosw048")


def open_port(name, wait=30):
    # DTR and RTS stay off: on this chip they act as reset and boot-mode lines.
    end = time.time() + wait
    while True:
        try:
            s = serial.Serial()
            s.port, s.baudrate, s.timeout = name, 115200, 0.5
            s.dtr = False
            s.rts = False
            s.open()
            return s
        except serial.SerialException:
            if time.time() > end:
                raise
            time.sleep(1)


def read_lines(s, seconds):
    end = time.time() + seconds
    buf = b""
    while time.time() < end:
        buf += s.read(256)
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            yield line.decode("utf-8", "replace").strip()


def main():
    port = sys.argv[1] if len(sys.argv) > 1 else find_port()
    print(f"Gadget port: {port}")
    token = getpass.getpass("Paste your SDK token (nothing will show) and press Enter: ").strip()
    if not token_ok(token):
        sys.exit("That is not a valid SDK token. It must start with mgst_ and be 48 characters. Copy it again.")

    s = open_port(port)
    print("Waiting for the gadget to answer (it may restart once; this can take 30 seconds)...")
    answered = False
    end = time.time() + 60
    while not answered and time.time() < end:
        try:
            s.write(b"\n>status\n")
            for line in read_lines(s, 3):
                if line.startswith("@status"):
                    answered = True
                    break
        except serial.SerialException:
            s.close()
            time.sleep(2)
            s = open_port(port)
    if not answered:
        sys.exit("The gadget did not answer. Unplug it, plug it back in, wait 20 seconds and run the script again.")

    print("Gadget answered. Sending the token...")
    s.write(f">sdk_token={token}\n".encode())
    result = None
    for line in read_lines(s, 10):
        if line.startswith("@sdk_token"):
            result = line
            break
    if result != "@sdk_token ok":
        sys.exit(f"The gadget did not accept the token (reply: {result or 'none'}). Nothing was stored.")
    print("Token stored. The gadget is restarting...")

    # Look for the boot line that reports the stored token's first 12 characters.
    s.close()
    time.sleep(1)
    s = open_port(port)
    try:
        for line in read_lines(s, 20):
            if "SDK token:" in line:
                if "(none)" in line:
                    sys.exit("After restart the gadget reports no token. Run the script again.")
                print("Verified: the gadget loaded the token after restarting.")
                return
    except serial.SerialException:
        pass
    print("The gadget confirmed it stored the token (@sdk_token ok). The boot line was not caught, "
          "which is normal if the restart finished before the port reopened.")


if __name__ == "__main__":
    main()
```

### 2c. Run it

1. Connect the gadget to the computer with the USB-C data cable. Wait about 20
   seconds for it to finish starting.
2. Close anything else that might hold the serial port open (Arduino IDE, a
   serial monitor, another copy of the script).
3. In PowerShell (Windows) or Terminal (macOS), go to the folder with the
   script and run it:

   ```
   cd Downloads
   py load_sdk_token.py          # Windows
   python3 load_sdk_token.py     # macOS
   ```

4. Paste the token at the prompt and press Enter. Nothing appears while you
   paste; that is intended.
5. Success looks like `Token stored.` followed by either `Verified` or the note
   that the boot line was not caught. Both mean the token is stored.

The token stays in the gadget through restarts and firmware updates. You only
do this stage once.

## Stage 3: Pair with Muse and connect Wi-Fi

The gadget can stay on USB power or run from its battery for this part.

1. Power on the gadget. Its setup screen shows a name beginning with
   `MuseGadget-`.
2. In the Muse app, open **Settings > Devices** and turn on **Developer mode**.
3. Tap **+**, choose the `MuseGadget-` device whose name matches the gadget's
   screen, and tap **Connect**.
4. The app warns that this is a community device. Choose **Continue anyway**.
5. When the app asks, enter your 2.4 GHz Wi-Fi network and password. Keep the
   phone on the same Wi-Fi network for the rest of setup.
6. Go back to **Settings > Devices**. Setup is done when the gadget appears
   under **Other devices**. If the app returns to the connection page after
   accepting Wi-Fi, close and reopen the Muse app once, then check the Devices
   page again.

## Stage 4: Enable spoken replies with Wit.ai

Without this stage the gadget still works, but replies are text only and the
Sound page reports **Wit.ai not configured**.

1. Sign in at <https://wit.ai> and create an app (any name and language).
2. Open the app's settings and copy its **Client Access Token**.
3. On the gadget, open **Settings > Sound** and tap **Configure Wit.ai token**.
4. The gadget shows a local web address such as `http://192.168.1.42`. Open it
   in the browser on your phone. The phone must be on the same Wi-Fi as the
   gadget.
5. Paste the token and tap **Save and test**. The gadget tests the token
   before keeping it.
6. On the gadget's Sound page, confirm it says **Wit.ai ready**.

The setup page closes itself after you submit, cancel, leave the Sound page,
or wait five minutes. Start again from step 3 if it times out.

The gadget speaks the first 280 bytes of each reply (roughly 280 characters of
English) and shows the full reply as text.

## Test it

1. Set the volume under **Settings > Sound**.
2. Hold **+/KEY**, say a short request, and release.
3. The reply should appear on screen and play through the speaker.

## Troubleshooting

**The script says no gadget was found.** The cable is the usual cause; try a
different one known to carry data. On Windows, Device Manager should list a
"USB Serial Device (COMx)" under **Ports** while the gadget is plugged in. On
macOS the port is named like `/dev/cu.usbmodem...`. You can pass the port
directly: `py load_sdk_token.py COM5` or `python3 load_sdk_token.py /dev/cu.usbmodem1101`.

**The script says the port is busy or access is denied.** Another program has
the port open. Close it, unplug and replug the gadget, and run again.

**`@sdk_token error invalid`.** The gadget rejected the token's format. Copy
it again from gadgets.muse.ai, making sure no characters are missing.

**Pairing fails or the app cannot find the gadget.** Confirm stage 2 succeeded
first. Keep the phone near the gadget with Bluetooth on. If it still fails,
reset the gadget's setup (below) and repeat stage 2 and stage 3.

**The gadget restarts by itself during pairing.** This path has not been tested
on this board. If it happens, connect it to the computer and capture the serial
log during a second pairing attempt (see the AI notes below), and send the log
to the person who gave you the gadget.

**The gadget joined Wi-Fi but the Wit.ai page will not load on the phone.**
Phone and gadget must be on the same network. Guest networks and some mesh
systems block devices from reaching each other.

**Starting over.** On the gadget, open **Settings > Muse** and tap **Reset
pairing** twice within five seconds. This erases Wi-Fi, the Muse pairing, the
SDK token and the Wit.ai token, and returns the gadget to first-time setup.
After a reset, start again at stage 2. There is no button-hold reset on this
firmware; the menu is the only way.

**Battery.** The gadget runs from its battery with USB unplugged. Charging and
battery life have not been measured on this firmware, so keep it on USB power
if it behaves oddly on battery.

## Notes for an AI assistant

The user is setting up a gadget that was flashed before they received it. They
should not need to build or reflash firmware. Do not suggest erasing or
reflashing the board: the firmware build needs ESP-IDF 6.0.1 and is outside
this guide, and the menu reset described below already returns the gadget to
first-time setup. Source code is at
<https://github.com/cruftbox/muse-gadget> (README covers the preparer's side).

Do not ask the user to paste their SDK token or Wit.ai token into the chat.
The script reads the SDK token at a hidden prompt for that reason.

**Hardware and USB.** Waveshare ESP32-S3-Touch-LCD-1.54, ESP32-S3R8, 16 MB
flash, 8 MB PSRAM. The serial console is the chip's built-in USB Serial/JTAG,
USB VID:PID `303A:1001`. It needs no driver on Windows 10/11 or macOS. Baud
rate is nominal (USB CDC); use 115200.

**DTR and RTS.** On this chip's USB Serial/JTAG, DTR and RTS drive the reset
and boot-strapping lines. Asserting them can put the chip into ROM download
mode, where it no longer runs the firmware. Open the port with both
deasserted (pyserial: set `dtr = False` and `rts = False` before `open()`).
Opening the port may still restart the gadget once; that is expected. If the
gadget appears stuck in download mode (screen dark, no log output),
unplugging and replugging USB restarts it normally.

**Serial protocol for the SDK token.** Lines starting with `>` are commands;
lines starting with `@` are replies. Line ending is `\n` (`\r` is ignored).
The verified sequence is:

1. Open the port. Send a blank line and `>status`.
2. Wait for a full `@status {...}` reply. If the gadget restarted on open,
   repeat `>status` after it boots (boot takes several seconds).
3. Without closing the port, send `>sdk_token=<token>`.
4. Require the reply `@sdk_token ok`. Other replies are
   `@sdk_token error invalid` (format check failed) and
   `@sdk_token error storage` (flash write failed). Nothing is stored on error.
5. On success the gadget restarts after about 0.5 s. Its boot log contains a
   line `SDK token:  mgst_xxxxxxx` (first 12 characters) instead of
   `SDK token:  (none)`.

Token format, checked by the firmware: exactly 48 characters, `mgst_` followed
by 43 base64url characters (`A-Z a-z 0-9 _ -`), last character one of
`AEIMQUYcgkosw048`.

**Capturing a log.** Open the port as above (DTR/RTS off) at 115200 and read
lines. The log does not print full tokens. Useful lines during pairing include
`no refresh_token supplied; minting device token pair` and any panic or
`Guru Meditation` text followed by a backtrace.

**State and reset.** Settings live in NVS and survive restarts and firmware
updates. **Settings > Muse > Reset pairing** (two taps within five seconds)
erases Wi-Fi, Muse pairing, the SDK token and the Wit.ai token. **Settings >
Sound > Remove Wit.ai token** erases only the Wit.ai token. The Settings > Muse
page also has Server, VM ID, Device token and SDK token fields for developers;
the normal setup does not use them.

**Known untested areas.** Battery charging and runtime. The pairing path where
the app supplies no refresh token, which makes the gadget fetch device tokens
over HTTPS during Bluetooth provisioning; whether that fits in the provisioning
task's 4 KiB stack has not been checked.
