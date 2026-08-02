"""
Quick test: connect to QCPW and vibrate for 3 seconds then stop.
Usage: python kisstoy_quick.py [speed]
  speed: 0-100, default 30
"""

import asyncio
import sys

from bleak import BleakClient, BleakScanner
from galaku_protocol import cmd_vibrate, cmd_stop

SERVICE_UUID = "00001000-0000-1000-8000-00805f9b34fb"
TX_CHAR_UUID = "00001001-0000-1000-8000-00805f9b34fb"

DEVICE_NAME = "QCPW"


async def main():
    speed = int(sys.argv[1]) if len(sys.argv) > 1 else 30

    print("Scanning...")
    devices = await BleakScanner.discover(timeout=5.0, return_adv=True)
    target = None
    for address, (device, adv_data) in devices.items():
        if device.name and DEVICE_NAME in device.name:
            target = device
            print(f"Found: {device.name} [{device.address}]")
            break

    if not target:
        print("No QCPW device found!")
        return

    print(f"Connecting...")
    async with BleakClient(target.address) as client:
        print(f"Connected!")
        print(f"Vibrating at {speed}% for 3 seconds...")
        await client.write_gatt_char(TX_CHAR_UUID, cmd_vibrate(speed), response=False)
        await asyncio.sleep(3)
        print("Stopping...")
        await client.write_gatt_char(TX_CHAR_UUID, cmd_stop(), response=False)
        await asyncio.sleep(0.5)
        print("Done!")


if __name__ == "__main__":
    asyncio.run(main())
