# Muse Gadget Setup Guide

This guide is for the person who received a Muse gadget that has already been
flashed with its firmware. It takes you from unboxing to the first spoken
reply. Nothing here requires building or reflashing firmware.

If an AI assistant is helping you, give it this whole guide. The section
[Notes for an AI assistant](#notes-for-an-ai-assistant) at the end has the
technical details it will need. Do not give the assistant your tokens.

<img src="images/muse-gadget-waveshare.jpg" alt="The gadget in its case, showing the Muse character and a READY status" width="320">

## Contents

1. [About the gadget](#about-the-gadget)
2. [What you need](#what-you-need)
3. [Using the screen and buttons](#using-the-screen-and-buttons)
4. [Stage 1: Get your Muse SDK token](#stage-1-get-your-muse-sdk-token)
5. [Stage 2: Load the SDK token over USB](#stage-2-load-the-sdk-token-over-usb)
6. [Stage 3: Pair with the Muse app and connect Wi-Fi](#stage-3-pair-with-the-muse-app-and-connect-wi-fi)
7. [Stage 4: Turn on spoken replies](#stage-4-turn-on-spoken-replies)
8. [Stage 5: Test it](#stage-5-test-it)
9. [Everyday use](#everyday-use)
10. [Troubleshooting](#troubleshooting)
11. [Starting over](#starting-over)
12. [Notes for an AI assistant](#notes-for-an-ai-assistant)

## About the gadget

The gadget is a Waveshare ESP32-S3-Touch-LCD-1.54 board running a port of
Meta's Muse Gadget SDK. It has a 240 x 240 touch screen, two microphones, a
speaker, a battery, a USB-C port and three buttons. It connects to your Muse
account over Wi-Fi: you hold a button, speak, and Muse answers on the screen
and through the speaker.

It arrives with no account information on it. Setup has four stages, and
their order matters:

| Stage | What happens | Where you do it |
|---|---|---|
| 1 | Get your Muse SDK token | Web browser |
| 2 | Load the SDK token into the gadget | Computer with a USB cable |
| 3 | Pair the gadget with your Muse account and give it Wi-Fi | Muse app on your phone |
| 4 | Give the gadget your Wit.ai token so it can speak | Wit.ai website, then your phone's browser |

Stage 2 is the only one that needs a computer, and you only do it once.
Stages 1 and 2 must be finished before stage 3, because the gadget cannot pair
without the SDK token.

The firmware source and the preparer's notes are public at
<https://github.com/cruftbox/muse-gadget>.

## What you need

- **The gadget** and a **USB-C data cable**. Some USB-C cables carry power
  only. If the computer never detects the gadget in stage 2, try a different
  cable before anything else.
- **A Windows or macOS computer** for stage 2, where you can install Python.
  You need an internet connection on it.
- **A phone with the Muse app**, signed in to your Muse account, with
  Bluetooth turned on.
- **A 2.4 GHz Wi-Fi network** and its password. The gadget's chip has no
  5 GHz radio. Most home routers broadcast both bands under one name, which is
  fine. Guest networks often block devices from reaching each other, which
  breaks stage 4, so use your main network.
- **A Wit.ai account** for stage 4. Wit.ai is Meta's free speech service.

Allow about 30 to 45 minutes the first time.

## Using the screen and buttons

### The screen

- The main screen shows the Muse character, a status line, and a caption
  along the bottom.
- **Swipe left** on the main screen to open **Settings**.
- In Settings, **tap a row** to open its page. **Swipe right** on a page to go
  back. Pages scroll up and down.
- The Settings list has these rows: **Wi-Fi**, **Muse**, **Bluetooth**,
  **Sound**, **Sleep**, **Battery** and **Power off**. The value on the right
  of each row is a quick status (for example the Wi-Fi network name, or the
  volume).
- The bottom of the Settings list shows the firmware version and, once
  connected, the gadget's IP address.

### The buttons

The board has three buttons, labelled on the board itself.

| Button | Press | Hold |
|---|---|---|
| **+/KEY** | Hold to record a request; release to send it. Also confirms pairing (stage 3). | Records for as long as it is held |
| **BOOT/-** | Turns the screen off (sleep). Two quick presses turn Bluetooth phone setup on or off. | About 1.5 seconds: powers off (the caption first shows HOLD TO POWER OFF) |
| **PWR** | Turns the screen off (sleep). When the gadget is off, turns it on. | About 1.5 seconds: powers off |

Any button press or a tap on the screen wakes a sleeping screen. The gadget
also turns its screen off on its own after a period of idle time, which you
can change under **Settings > Sleep**.

### Power

- On USB power the gadget stays on.
- On battery, press **PWR** to turn it on. Hold **PWR** (or use
  **Settings > Power off**) to turn it off.
- Battery level is shown under **Settings > Battery**. Charging behaviour and
  battery life have not been measured on this firmware, so if it acts oddly on
  battery, plug it into USB.

## Stage 1: Get your Muse SDK token

1. In a web browser, sign in at
   <https://gadgets.muse.ai/settings/sdk-tokens> using the **same Muse
   account** you will use in the Muse app.
2. Create a token and copy it. It starts with `mgst_` and is exactly
   48 characters long.
3. Keep it somewhere private (for example a password manager) until stage 2.

Treat the token like a password. Do not paste it into a chat (including an AI
chat), an email, a screenshot, or a file you share. The token terms are at
<https://gadgets.muse.ai/sdk-terms>.

## Stage 2: Load the SDK token over USB

The gadget accepts the token as a line of text over its USB connection. A
small Python script does this for you: it finds the gadget, sends the token,
checks the gadget's reply, and never shows the token on screen.

You will create a folder called `muse-setup` in your home folder, set up
Python in it, download the script into it, and run it. Copy each command
exactly and run them one line at a time. Every command is a single line, even
the long ones.

### 2a. Install Python

**Windows**

1. Download Python 3 from <https://www.python.org/downloads/> and run the
   installer with its default choices. If the installer shows an **Add
   python.exe to PATH** checkbox, tick it.
2. Open a **new** PowerShell window (Start menu, type `PowerShell`, press
   Enter) and run:

   ```
   py --version
   ```

   It should print `Python 3.` followed by a version number. If it says `py`
   is not recognised, try `python --version` instead, and use `python` in
   place of `py` in the commands below.

**macOS**

1. Open **Terminal** (Applications > Utilities > Terminal) and run:

   ```
   python3 --version
   ```

2. If it prints `Python 3.` and a version number, Python is ready. If macOS
   offers to install the command line developer tools, accept and wait for
   the installation, then run the command again. You can also install Python
   from <https://www.python.org/downloads/>.

### 2b. Set up the folder, pyserial and the script

These commands create the `muse-setup` folder, give it its own copy of
Python's package installer (a "virtual environment", so nothing else on the
computer changes), install **pyserial** (the library that talks to USB serial
ports), and download the script.

**Windows (PowerShell)**

```
mkdir $HOME\muse-setup
cd $HOME\muse-setup
py -m venv venv
.\venv\Scripts\python -m pip install pyserial
curl.exe -L -O https://raw.githubusercontent.com/cruftbox/muse-gadget/main/tools/load_sdk_token.py
```

Type `curl.exe` exactly as shown, with `.exe`. In PowerShell, plain `curl`
is a different command.

**macOS (Terminal)**

```
mkdir -p ~/muse-setup
cd ~/muse-setup
python3 -m venv venv
venv/bin/python -m pip install pyserial
curl -L -O https://raw.githubusercontent.com/cruftbox/muse-gadget/main/tools/load_sdk_token.py
```

The pip command ends with a line starting `Successfully installed pyserial`.
If the download fails, open the link in a browser instead and save the page
into the `muse-setup` folder as `load_sdk_token.py`, keeping it as plain text.
You can read the script on GitHub before running it:
<https://github.com/cruftbox/muse-gadget/blob/main/tools/load_sdk_token.py>.

### 2c. Connect the gadget

1. Plug the gadget into the computer with the USB-C data cable.
2. Wait about 20 seconds for it to start. The screen lights up and shows the
   Muse character.
3. Close any program that might already be using the gadget's port, such as
   the Arduino IDE or a serial monitor.

To confirm the computer sees it:

- **Windows:** Device Manager, under **Ports (COM & LPT)**, lists a
  **USB Serial Device (COM*n*)** while the gadget is plugged in.
- **macOS:** in Terminal, `ls /dev/cu.usbmodem*` lists one entry.

No driver installation is needed on Windows 10, Windows 11 or macOS.

### 2d. Run the script

In the same PowerShell or Terminal window, still in the `muse-setup` folder:

**Windows**

```
.\venv\Scripts\python load_sdk_token.py
```

**macOS**

```
venv/bin/python load_sdk_token.py
```

When it asks, paste your token and press **Enter**. **Nothing appears while
you paste; that is intended.** To paste: on Windows press **Ctrl+V** or
right-click in the window; on macOS press **Cmd+V**.

A successful run looks like this:

```
Gadget found on COM4.
Paste your SDK token (it will not show) and press Enter:
Waiting for the gadget to answer (it may restart once; allow up to a minute)...
Gadget answered. Sending the token...
Token stored. The gadget is restarting...
Verified: the gadget loaded the token after restarting.
```

The port name differs on each computer (macOS shows something like
`/dev/cu.usbmodem1101`). The last line may instead read `Done. The gadget
confirmed it stored the token...`. Both endings mean the token is stored.

Any line starting with `Problem:` means it did not work. The message says what
to do; the [Troubleshooting](#troubleshooting) section has more.

The token stays in the gadget through restarts, power-offs and firmware
updates. You can unplug the gadget now.

## Stage 3: Pair with the Muse app and connect Wi-Fi

The gadget can be on USB power or battery for this stage. Keep the phone
within a metre or two of the gadget, with Bluetooth on.

1. Turn the gadget on. While it is not yet paired, it advertises itself over
   Bluetooth under a name beginning with `MuseGadget-` followed by six
   characters (the gadget prepared in December 2026 is
   **MuseGadget-35AFE8**). The screen may show only the last six
   characters.
2. On the phone, open the Muse app and go to **Settings > Devices**. Turn on
   **Developer mode**.
3. Tap **+**, choose the `MuseGadget-` device whose name matches the gadget,
   and tap **Connect**.
4. The app warns that this is a community device. Choose **Continue anyway**.
5. **Watch the gadget's screen.** If it shows a card titled **Muse app** with
   **Press** and **+/KEY button**, press the **+/KEY** button on the gadget.
   You have 60 seconds. This confirms that you are holding the gadget being
   paired. If a six-digit **Pairing code** appears instead, type that code on
   the phone when it asks.
6. When the app asks for Wi-Fi, choose your 2.4 GHz network and enter its
   password. Keep the phone on this same network for stage 4.
7. Go back to **Settings > Devices** in the app. Setup is complete when the
   gadget is listed under **Other devices**. If the app returns to the
   connection page after accepting Wi-Fi, close the Muse app completely, open
   it again, and check the Devices page.

To check from the gadget: swipe left to Settings and open **Muse**. The top
lines read **Muse app: paired** and then **Online** once it is connected.
While pairing, that second line moves through **Ready to pair**, **App
connected**, **Confirm pairing** and **Connecting**.

## Stage 4: Turn on spoken replies

Without this stage the gadget still works, but replies are text only.

### 4a. Get a Wit.ai client access token

1. Sign in at <https://wit.ai> and create a new app. Any name works. Choose
   **English** as the language: the gadget uses Wit.ai's English voice
   "Charlie".
2. In the app, open its **Settings** page (in the Wit.ai dashboard it is
   under **Management**; the exact labels may differ slightly).
3. Copy the **Client Access Token**. Do not use the Server Access Token.

### 4b. Give it to the gadget

1. On the gadget, swipe left to Settings and open **Sound**.
2. Tap **Configure Wit.ai token**.
3. The status above the button changes to **Open on this Wi-Fi:** followed by
   an address such as `http://192.168.1.42`.
4. On your phone (connected to the **same Wi-Fi** as the gadget), type that
   exact address into the browser. Include `http://`. A page titled **Muse
   speech setup** opens.
5. Paste the client access token and tap **Save and test**.
6. The gadget shows **Testing token...**, then **Ready** if the token works.
   The button changes to **Replace Wit.ai token**.

The gadget keeps the token only if the test succeeds. Other results:

| Gadget shows | Meaning | What to do |
|---|---|---|
| **Invalid token** / Try again at ... | Wit.ai rejected the token | Copy the Client Access Token again and resubmit at the same address |
| **Wit.ai unavailable** / Retry at ... | The gadget could not reach Wit.ai | Check the internet connection and resubmit |
| **Setup page unavailable** / Connect Wi-Fi and retry | The gadget is not on Wi-Fi | Finish stage 3 first, or check **Settings > Wi-Fi** |
| **Not configured** | No token stored | Start again at step 2 |

After a failed test the page stays open, so you can resubmit at the same
address. It closes itself after a successful save, a **Cancel**, leaving the
Sound page, or five minutes of no activity. If that happens, tap **Configure
Wit.ai token** again.

## Stage 5: Test it

1. On the gadget, open **Settings > Sound**. Make sure **Speaker** is on and
   set **Volume** to a comfortable level.
2. Swipe right until you are back on the main screen.
3. Hold **+/KEY**, say a short request such as "What's the weather like on
   Mars?", and release the button.
4. The caption shows the recording, then your words, then the reply. The reply
   appears as text and plays through the speaker.

Only the first 280 bytes of each reply are spoken (about 280 characters of
English). The full reply is always shown as text.

If the caption says **SET UP MUSE FIRST**, pairing (stage 3) is not complete.

## Everyday use

- **Talk:** hold **+/KEY**, speak, release.
- **Sleep:** press **PWR** or **BOOT/-** once. Wake with any button or a tap.
- **Power off:** hold **PWR** for about 1.5 seconds. Press **PWR** to turn it
  back on.
- **Volume and microphone level:** **Settings > Sound**. The Sound page also
  has a **Mic gain** slider and a live level meter for adjusting it.
- **Screen brightness and auto-sleep:** **Settings > Sound** (brightness) and
  **Settings > Sleep**.
- **Another Wi-Fi network:** open **Settings > Wi-Fi**, tap **Scan for
  networks**, tap a network and enter its password. The gadget remembers up to 8 networks and joins
  the strongest one in range. Tap a saved network twice to forget it.
- **Firmware updates** are only possible over USB with the developer tools,
  and are not part of this guide. Updates keep your pairing and tokens.

## Troubleshooting

**The script says no gadget was found.**
Most often this is the cable. Try another one that you know carries data.
Check Device Manager (Windows) or `ls /dev/cu.usbmodem*` (macOS) as described
in step 2c. If the port shows up but the script still
cannot find it, pass the port name directly, for example
`.\venv\Scripts\python load_sdk_token.py COM5` or
`venv/bin/python load_sdk_token.py /dev/cu.usbmodem1101`.

**The script says it could not open the port, or access is denied.**
Another program has the port open. Close it, unplug and replug the gadget,
wait 20 seconds and run the script again.

**The script says the gadget did not answer.**
Unplug the gadget and wait 10 seconds. If the screen is still on (it is
running on battery), hold **PWR** to turn it off, then press **PWR** to turn
it on. Plug it back in, wait 20 seconds and run the script again.

**`not a valid SDK token`.**
The text you pasted is not a complete SDK token. The message says how many
characters were read; it must be 48. Copy the token again from
gadgets.muse.ai and make sure no characters are missing or added.

**`did not accept the token (reply: @sdk_token error ...)`.**
`error invalid` means the gadget rejected the token's format; copy it again.
`error storage` means the gadget could not save it; run the script once more,
and if it repeats, contact the person who gave you the gadget.

**`py`, `python` or `python3` is not recognised.**
Python is not installed, or the window was opened before installation
finished. Close the window, open a new one, and try again. On Windows,
reinstalling Python with **Add python.exe to PATH** ticked fixes most cases.

**PowerShell says running scripts is disabled.**
The commands in this guide do not need script execution. That message
appears if `venv\Scripts\activate` is run; it is not needed. Use the
commands exactly as written.

**The Muse app cannot find the gadget.**
Check that stage 2 succeeded, the phone's Bluetooth is on, and the phone is
close. On the gadget, open **Settings > Bluetooth** and make sure **Phone
setup** is on (two quick presses of **BOOT/-** also toggle it; the caption
shows **PHONE SETUP ON**). If the app still does not list it, restart the
gadget (hold **PWR**, then press **PWR**) and try again.

**Pairing stops, or the gadget does not show up under Other devices.**
If the gadget showed **Press +/KEY button** and it was not pressed within 60
seconds, the confirmation expired; start pairing again from the app. Close
and reopen the Muse app once, as in stage 3 step 7. If it still fails, reset
the gadget (see [Starting over](#starting-over)) and repeat stages 2 and 3.

**The gadget restarts by itself during pairing.**
This case has not been tested on this board. Capture the gadget's log during a
second pairing attempt (an AI assistant can help, using the notes below) and
send it to the person who gave you the gadget.

**The Wit.ai setup page will not open on the phone.**
The phone and the gadget must be on the same Wi-Fi network. Turn off mobile
data on the phone briefly, check the address carefully (including `http://`,
not `https://`), and avoid guest networks or networks with "client isolation"
enabled.

**Replies show as text but there is no sound.**
Check **Settings > Sound**: **Speaker** on, volume up, and the Wit.ai status
reads **Ready**. If it reads **Not configured**, repeat stage 4.

**The gadget does not respond to the buttons and the screen is dark.**
Press **PWR** to wake or turn it on. If that does nothing, plug it into USB
power and wait a minute (the battery may be flat), then press **PWR**.

## Starting over

To return the gadget to its first-time state, for example to pair it with a
different account or to give it to someone else:

1. Swipe left to Settings and open **Muse**.
2. Tap **Reset pairing**. It changes to **Tap again to reset**.
3. Tap it again within five seconds.

This erases the Wi-Fi settings, the Muse pairing, the SDK token and the Wit.ai
token, and restarts the gadget. Afterwards, start again at
[Stage 2](#stage-2-load-the-sdk-token-over-usb). (The note on that page
mentions only Wi-Fi and pairing; the reset does also erase both tokens.)

To remove only the Wit.ai token: **Settings > Sound > Remove Wit.ai token**,
then tap again within five seconds to confirm.

There is no button-hold factory reset on this firmware. The menu is the only
way to reset.

## Notes for an AI assistant

This section is for an AI assistant helping the user. Everything above is
accurate for firmware commit `0ff9b51` and later in
<https://github.com/cruftbox/muse-gadget>.

**Scope.** The gadget was flashed before the user received it. Do not suggest
erasing or reflashing it: building the firmware needs ESP-IDF 6.0.1 and is
outside this guide, and **Settings > Muse > Reset pairing** already returns
the gadget to first-time setup. Do not ask the user to paste the Muse SDK
token or the Wit.ai token into the conversation. The script reads the SDK
token at a hidden prompt for that reason.

**Hardware.** Waveshare ESP32-S3-Touch-LCD-1.54: ESP32-S3R8, 16 MB flash,
8 MB octal PSRAM, ST7789 240 x 240 LCD, CST816S touch, ES7210 microphones,
ES8311 codec. Buttons: +/KEY GPIO4 (push-to-talk), BOOT/- GPIO0 (aux), PWR
GPIO5. GPIO2 holds the battery power rail on; firmware asserts it at boot and
lowers it to power off. Wi-Fi is 2.4 GHz only.

**USB.** The console is the chip's built-in USB Serial/JTAG, USB VID:PID
`303A:1001`, a CDC-ACM device that needs no driver on Windows 10/11 or macOS.
Windows names it "USB Serial Device (COMn)"; macOS `/dev/cu.usbmodem*`. Baud
rate is nominal; use 115200.

**DTR and RTS.** On this chip's USB Serial/JTAG, DTR and RTS drive the reset
and boot-strapping logic. Asserting them can reset the chip into the ROM
download mode, where the firmware does not run (screen dark or frozen, no log
output). Open the port with both deasserted. In pyserial, set `dtr = False`
and `rts = False` on an unopened `serial.Serial()` object, then call
`open()`. Tested on this board on 2026-12-07: opening the port this way did
not reset it. Many serial terminals assert DTR on open by default; prefer the
script. If the chip is stuck in download mode, a normal restart recovers it:
install esptool into the guide's virtual environment
(`venv/bin/python -m pip install esptool`; on Windows
`.\venv\Scripts\python`), then run
`<that python> -m esptool --chip esp32s3 -p PORT --after hard-reset chip-id`.
Unplugging USB while on battery may not power-cycle it, because the battery
keeps it powered; hold PWR to power off first.

**Serial protocol for the SDK token**
(`firmware/esp32/main/sdk_token_console.c`). Lines beginning with `>` are
commands; lines beginning with `@` are replies. Lines end with `\n`; `\r` is
ignored; lines longer than 95 bytes are dropped. The verified sequence:

1. Open the port. Send a blank line and `>status`.
2. Wait for one complete line `@status {"board":"Waveshare
   ESP32-S3-Touch-LCD-1.54",...}`. If the gadget restarted when the port
   opened, send `>status` again after it boots (a few seconds).
3. Without closing the port, send `>sdk_token=<token>`.
4. Require `@sdk_token ok`. Errors: `@sdk_token error invalid` (format check
   failed) and `@sdk_token error storage` (NVS write failed). Nothing is
   stored on error. Tested on this board: a malformed token returns
   `@sdk_token error invalid`.
5. On success the gadget restarts about 0.5 s later. Its boot log has a line
   `SDK token:  mgst_xxxxxxx` (first 12 characters) instead of
   `SDK token:  (none)`.

Token format, as checked by `identity_sdk_token_valid` in
`firmware/esp32/main/identity.c`: exactly 48 characters, `mgst_` followed by
43 base64url characters (`A-Z a-z 0-9 _ -`), last character one of
`AEIMQUYcgkosw048`. `tools/load_sdk_token.py` implements the sequence above
and the same format check.

**Pairing.** Bluetooth LE provisioning through the Muse app. The gadget
advertises as `MuseGadget-XXXXXX` (last three MAC bytes) while unpaired. The
app may request a physical confirmation: the gadget then shows "Muse app /
Press / +/KEY button" and waits 60 seconds for a +/KEY press. Wi-Fi
credentials are sent by the app during pairing. Link states shown on
**Settings > Muse**: Starting, Ready to pair, App connected, Confirm pairing,
Connecting, Online, Offline, Error.

**Wit.ai.** Text-to-speech via Wit.ai's synthesize API with voice "Charlie",
spoken text capped at 280 bytes. The token is entered through a temporary
HTTP page (`http://<gadget IP>/`, title "Muse speech setup") started from
**Settings > Sound > Configure Wit.ai token**. The gadget test-synthesizes
before storing. The page stops after a successful save, cancel, leaving
the Sound page, or five minutes idle; after a failed test it stays up for a
retry. Statuses: Not configured, Open on this Wi-Fi,
Testing token..., Ready, Invalid token, Wit.ai unavailable, Setup page
unavailable.

**Capturing a log.** Open the port as described (DTR/RTS off, 115200) and
read lines to a file while reproducing the problem. The log shows only
the first 12 characters of the SDK token. Useful markers during pairing: `no refresh_token supplied; minting
device token pair`, `talk button confirmed active pairing session`, and any
`Guru Meditation` or `abort()` line with the backtrace that follows. Ask the
user to send the log file to the person who prepared the gadget.

**State and reset.** Settings are stored in NVS and survive restarts and
firmware updates. **Reset pairing** (two taps within five seconds) erases
Wi-Fi, pairing, the SDK token and the Wit.ai token. **Remove Wit.ai token**
(two taps) erases only that token. **Settings > Muse** also has Server, VM ID,
Device token and SDK token fields and a Test connection button for
developers; normal setup does not use them. The SDK token field there is an
untested alternative to the USB step that requires typing 48 characters on
the touch screen.

**Known untested areas.** Battery charging and runtime. The pairing path in
which the app supplies no refresh token, so the gadget fetches device tokens
over HTTPS during Bluetooth provisioning; whether that fits in the 4 KiB
provisioning task stack has not been checked. If the gadget restarts during
pairing, this is the first suspect.
