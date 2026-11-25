import asyncio
import websockets
import json

bridge_ws = None

async def handler(ws):
    global bridge_ws
    msg = await ws.recv()
    data = json.loads(msg)

    if data.get("role") == "bridge":
        bridge_ws = ws
        print("Bridge connected")
        try:
            async for msg in ws:
                print(f"Bridge says: {msg}")
        finally:
            bridge_ws = None
            print("Bridge disconnected")
    else:
        print(f"Unknown client: {data}")
        await ws.close()

async def command_loop():
    global bridge_ws
    while True:
        cmd = await asyncio.get_event_loop().run_in_executor(None, input, "> ")
        if not bridge_ws:
            print("No bridge connected")
            continue

        parts = cmd.strip().split()
        if not parts:
            continue

        if parts[0] == "v" and len(parts) == 2:
            intensity = int(parts[1])
            frame = [0x55, 0x04, 0x00, 0x00, 0x01, intensity, 0xAA]
            await bridge_ws.send(json.dumps({"cmd": "write", "data": frame, "keepalive": True}))
            print(f"Vibrate intensity={intensity}")

        elif parts[0] == "p" and len(parts) == 3:
            mode = int(parts[1])
            level = int(parts[2])
            frame = [0x55, 0x03, 0x00, 0x00, mode, level, 0x00]
            await bridge_ws.send(json.dumps({"cmd": "write", "data": frame, "keepalive": True}))
            print(f"Pattern mode={mode} level={level}")

        elif parts[0] == "stop":
            frame = [0x55, 0x04, 0x00, 0x00, 0x00, 0x00, 0xAA]
            await bridge_ws.send(json.dumps({"cmd": "write", "data": frame, "keepalive": False}))
            print("Stop")

        elif parts[0] == "raw" and len(parts) >= 2:
            frame = [int(x, 16) for x in parts[1:]]
            await bridge_ws.send(json.dumps({"cmd": "write", "data": frame, "keepalive": False}))
            print(f"Raw: {[hex(b) for b in frame]}")

        elif parts[0] == "help":
            print("v <0-255>     vibrate intensity")
            print("p <1-8> <1-5> pattern mode + level")
            print("stop          stop all")
            print("raw <hex...>  send raw bytes")

        else:
            print("Unknown. Type 'help'")

async def main():
    server = await websockets.serve(handler, "0.0.0.0", 9876)
    print("Server listening on ws://0.0.0.0:9876")
    await command_loop()

if __name__ == "__main__":
    asyncio.run(main())
