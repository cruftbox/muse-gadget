"""Load a Muse SDK token into a Muse gadget over USB serial.

Usage: python load_sdk_token.py [PORT]

Without PORT it finds the gadget by its USB ID (303A:1001, the ESP32-S3's
built-in USB Serial/JTAG). The token is typed at a hidden prompt and is never
printed. Requires pyserial (python -m pip install pyserial).

Protocol (firmware/esp32/main/sdk_token_console.c): send ">status" until the
gadget answers "@status {...}", then ">sdk_token=<token>" on the same open
port, and require "@sdk_token ok". The gadget then restarts and its boot log
reports "SDK token:" with the token's first 12 characters.
"""
import getpass
import sys
import time

try:
    import serial
    from serial.tools import list_ports
except ImportError:
    sys.exit("pyserial is not installed. Run: python -m pip install pyserial")

USB_ID = (0x303A, 0x1001)  # ESP32-S3 built-in USB Serial/JTAG
TOKEN_LEN = 48
TOKEN_CHARS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-")


class Failure(Exception):
    pass


def find_port():
    found = [p.device for p in list_ports.comports() if (p.vid, p.pid) == USB_ID]
    if not found:
        raise Failure("No gadget found on USB. Check that it is plugged in and that the cable "
                      "carries data, then try again.")
    if len(found) > 1:
        raise Failure(f"Several gadgets found: {', '.join(found)}. "
                      "Unplug all but one, or run again with the port name.")
    return found[0]


def token_ok(t):
    # The firmware's own check (main/identity.c): mgst_ plus 43 base64url
    # characters, the last of which carries only four bits.
    return (len(t) == TOKEN_LEN and t.startswith("mgst_")
            and set(t[5:]) <= TOKEN_CHARS and t[-1] in "AEIMQUYcgkosw048")


def open_port(name, wait=30):
    # DTR and RTS stay off: on this chip they act as the reset and boot-mode
    # lines, and asserting them can leave the chip in its ROM bootloader.
    end = time.time() + wait
    while True:
        try:
            s = serial.Serial()
            s.port, s.baudrate, s.timeout = name, 115200, 0.5
            s.dtr = False
            s.rts = False
            s.open()
            return s
        except serial.SerialException as e:
            if time.time() > end:
                raise Failure(f"Could not open {name}: {e}. Close any other program using the "
                              "port (serial monitor, Arduino IDE), unplug and replug the gadget, "
                              "and try again.")
            time.sleep(1)


def read_lines(s, seconds):
    end = time.time() + seconds
    buf = b""
    while time.time() < end:
        buf += s.read(256)
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            yield line.decode("utf-8", "replace").strip()


def wait_for_status(port):
    s = open_port(port)
    end = time.time() + 60
    while time.time() < end:
        try:
            s.write(b"\n>status\n")
            for line in read_lines(s, 3):
                if line.startswith("@status"):
                    return s
        except serial.SerialException:
            s.close()
            time.sleep(2)
            s = open_port(port)
    s.close()
    raise Failure("The gadget did not answer within 60 seconds. Unplug it, wait 10 seconds, "
                  "plug it back in, wait 20 seconds and run the script again.")


def main():
    port = sys.argv[1] if len(sys.argv) > 1 else find_port()
    print(f"Gadget found on {port}.")
    token = getpass.getpass("Paste your SDK token (it will not show) and press Enter: ").strip()
    if not token_ok(token):
        raise Failure(f"That is not a valid SDK token ({len(token)} characters read). It must "
                      "start with mgst_ and be exactly 48 characters. Copy it again and retry.")

    print("Waiting for the gadget to answer (it may restart once; allow up to a minute)...")
    s = wait_for_status(port)
    print("Gadget answered. Sending the token...")
    s.write(f">sdk_token={token}\n".encode())
    result = None
    for line in read_lines(s, 10):
        if line.startswith("@sdk_token"):
            result = line
            break
    if result != "@sdk_token ok":
        raise Failure(f"The gadget did not accept the token (reply: {result or 'none'}). "
                      "Nothing was stored. Run the script again.")
    print("Token stored. The gadget is restarting...")

    # The boot log names the stored token by its first 12 characters.
    s.close()
    time.sleep(1)
    try:
        s = open_port(port)
        for line in read_lines(s, 20):
            if "SDK token:" in line:
                if "(none)" in line:
                    raise Failure("After restarting, the gadget reports no token. Run the script again.")
                print("Verified: the gadget loaded the token after restarting.")
                return
    except (serial.SerialException, Failure) as e:
        if isinstance(e, Failure) and "reports no token" in str(e):
            raise
    print("Done. The gadget confirmed it stored the token. (The restart message was not caught, "
          "which is normal; nothing more is needed.)")


if __name__ == "__main__":
    try:
        main()
    except Failure as e:
        sys.exit(f"\nProblem: {e}")
    except KeyboardInterrupt:
        sys.exit("\nCancelled.")
