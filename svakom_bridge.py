import asyncio
import json
import sys
from bleak import BleakClient, BleakScanner

SERVICE_UUID = "0000ffe0-0000-1000-8000-00805f9b34fb"
WRITE_UUID = "0000ffe1-0000-1000-8000-00805f9b34fb"
NOTIFY_UUID = "0000ffe2-0000-1000-8000-00805f9b34fb"
DEVICE_NAME = "SL278B"

KEEPALIVE_INTERVAL = 1.2

ws_module = None
try:
    import websockets
    ws_module = websockets
except ImportError:
    print("pip install websockets")
    sys.exit(1)

class BLEBridge:
    def __init__(self, server_url):
        self.server_url = server_url
        self.ble_client = None
        self.keepalive_frame = None
        self.keepalive_task = None

    async def find_device(self):
        print(f"Scanning for {DEVICE_NAME}...")
        devices = await BleakScanner.discover(timeout=10)
        for d in devices:
            if d.name and DEVICE_NAME in d.name:
                print(f"Found: {d.name} [{d.address}]")
                return d.address
        return None

    def on_notify(self, sender, data):
        print(f"Notify: {data.hex()}")

    async def keepalive_loop(self):
        while True:
            await asyncio.sleep(KEEPALIVE_INTERVAL)
            if self.keepalive_frame and self.ble_client and self.ble_client.is_connected:
                try:
                    await self.ble_client.write_gatt_char(WRITE_UUID, bytes(self.keepalive_frame), response=False)
                except Exception as e:
                    print(f"Keepalive error: {e}")

    async def write_to_device(self, frame):
        if self.ble_client and self.ble_client.is_connected:
            await self.ble_client.write_gatt_char(WRITE_UUID, bytes(frame), response=False)
            print(f"Sent: {bytes(frame).hex()}")
        else:
            print("BLE not connected")

    async def run(self):
        addr = await self.find_device()
        if not addr:
            print(f"{DEVICE_NAME} not found. Make sure it's on.")
            return

        async with BleakClient(addr) as client:
            self.ble_client = client
            print(f"BLE connected to {addr}")

            await client.start_notify(NOTIFY_UUID, self.on_notify)

            self.keepalive_task = asyncio.create_task(self.keepalive_loop())

            async with ws_module.connect(self.server_url) as ws:
                await ws.send(json.dumps({"role": "bridge"}))
                print(f"WebSocket connected to {self.server_url}")

                async for msg in ws:
                    try:
                        data = json.loads(msg)
                        if data["cmd"] == "write":
                            frame = data["data"]
                            await self.write_to_device(frame)
                            if data.get("keepalive"):
                                self.keepalive_frame = frame
                            else:
                                self.keepalive_frame = None
                            await ws.send(json.dumps({"status": "ok", "frame": bytes(frame).hex()}))
                        elif data["cmd"] == "multi_write":
                            for frame in data["data"]:
                                await self.write_to_device(frame)
                                await asyncio.sleep(0.05)
                            self.keepalive_frame = None
                            await ws.send(json.dumps({"status": "ok", "frames": len(data["data"])}))
                    except Exception as e:
                        print(f"Error: {e}")
                        await ws.send(json.dumps({"status": "error", "msg": str(e)}))

if __name__ == "__main__":
    server = sys.argv[1] if len(sys.argv) > 1 else "wss://italiano-precious-problems-trading.trycloudflare.com"
    bridge = BLEBridge(server)
    asyncio.run(bridge.run())
