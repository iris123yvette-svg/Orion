"""
KissToy KST-082 BLE Controller
Connects to QCPW device via BLE GATT and sends vibrate commands.

Usage:
  python kisstoy_control.py scan          # Find nearby QCPW devices
  python kisstoy_control.py connect       # Connect and enter interactive mode
  python kisstoy_control.py pulse         # Connect and run a pulse pattern

Requirements:
  pip install bleak
"""

import asyncio
import sys

from bleak import BleakClient, BleakScanner
from galaku_protocol import cmd_vibrate, cmd_vibrate_dual, cmd_stop, cmd_battery

SERVICE_UUID = "00001000-0000-1000-8000-00805f9b34fb"
TX_CHAR_UUID = "00001001-0000-1000-8000-00805f9b34fb"
RX_CHAR_UUID = "00001002-0000-1000-8000-00805f9b34fb"

DEVICE_NAME = "QCPW"


async def scan():
    print("Scanning for QCPW devices...")
    devices = await BleakScanner.discover(timeout=5.0, return_adv=True)
    found = []
    for address, (device, adv_data) in devices.items():
        if device.name and DEVICE_NAME in device.name:
            found.append(device)
            print(f"  Found: {device.name} [{device.address}] RSSI={adv_data.rssi}")
    if not found:
        print("  No QCPW devices found. Make sure device is on and nearby.")
    return found


def notification_handler(sender, data: bytearray):
    print(f"  << Notify: {data.hex()}")


async def connect_and_control(address: str = None):
    if not address:
        devices = await scan()
        if not devices:
            return
        address = devices[0].address
        print(f"\nConnecting to {address}...")

    async with BleakClient(address) as client:
        if not client.is_connected:
            print("Failed to connect!")
            return

        print(f"Connected! MTU={client.mtu_size}")
        await client.start_notify(RX_CHAR_UUID, notification_handler)

        print("\nInteractive mode:")
        print("  v <speed>    - vibrate (0-100)")
        print("  d <s1> <s2>  - dual motor (0-100 each)")
        print("  b            - battery query")
        print("  s            - stop")
        print("  q            - quit")
        print()

        while True:
            try:
                line = await asyncio.get_event_loop().run_in_executor(
                    None, lambda: input("> ")
                )
            except (EOFError, KeyboardInterrupt):
                break

            parts = line.strip().split()
            if not parts:
                continue

            cmd = parts[0].lower()
            try:
                if cmd == "q":
                    await client.write_gatt_char(TX_CHAR_UUID, cmd_stop(), response=False)
                    break
                elif cmd == "s":
                    await client.write_gatt_char(TX_CHAR_UUID, cmd_stop(), response=False)
                    print("  Stopped.")
                elif cmd == "v" and len(parts) >= 2:
                    speed = int(parts[1])
                    data = cmd_vibrate(speed)
                    await client.write_gatt_char(TX_CHAR_UUID, data, response=False)
                    print(f"  Vibrate: {speed}%")
                elif cmd == "d" and len(parts) >= 3:
                    s1, s2 = int(parts[1]), int(parts[2])
                    data = cmd_vibrate_dual(s1, s2)
                    await client.write_gatt_char(TX_CHAR_UUID, data, response=False)
                    print(f"  Dual: {s1}% / {s2}%")
                elif cmd == "b":
                    await client.write_gatt_char(TX_CHAR_UUID, cmd_battery(), response=False)
                    print("  Battery query sent (check notify)")
                else:
                    print("  Unknown command")
            except Exception as e:
                print(f"  Error: {e}")

        await client.stop_notify(RX_CHAR_UUID)
        print("Disconnected.")


async def pulse_pattern(address: str = None):
    """A gentle pulse pattern demo"""
    if not address:
        devices = await scan()
        if not devices:
            return
        address = devices[0].address

    async with BleakClient(address) as client:
        if not client.is_connected:
            print("Failed to connect!")
            return

        print("Connected. Running pulse pattern (Ctrl+C to stop)...")
        try:
            while True:
                for speed in range(0, 60, 5):
                    await client.write_gatt_char(TX_CHAR_UUID, cmd_vibrate(speed), response=False)
                    await asyncio.sleep(0.15)
                for speed in range(60, 0, -5):
                    await client.write_gatt_char(TX_CHAR_UUID, cmd_vibrate(speed), response=False)
                    await asyncio.sleep(0.15)
                await asyncio.sleep(0.5)
        except KeyboardInterrupt:
            pass
        finally:
            await client.write_gatt_char(TX_CHAR_UUID, cmd_stop(), response=False)
            print("\nStopped.")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "connect"

    if mode == "scan":
        asyncio.run(scan())
    elif mode == "connect":
        asyncio.run(connect_and_control())
    elif mode == "pulse":
        asyncio.run(pulse_pattern())
    else:
        print(f"Unknown mode: {mode}")
        print("Usage: python kisstoy_control.py [scan|connect|pulse]")
