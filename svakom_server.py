import asyncio
import websockets
import json
import sys

bridge_ws = None

def parse_command(cmd):
    parts = cmd.strip().split()
    if not parts:
        return None

    if parts[0] == "v" and len(parts) == 3:
        mode, strength = int(parts[1]), int(parts[2])
        return {"cmd": "write", "data": [0x55, 0x03, 0x00, 0x00, mode, strength, 0x00], "keepalive": False}

    elif parts[0] == "s" and len(parts) == 3:
        mode, strength = int(parts[1]), int(parts[2])
        return {"cmd": "write", "data": [0x55, 0x09, 0x00, 0x00, mode, strength, 0x00], "keepalive": False}

    elif parts[0] == "t" and len(parts) == 2:
        intensity = int(parts[1])
        return {"cmd": "write", "data": [0x55, 0x04, 0x00, 0x00, 0x03, intensity, 0xAA], "keepalive": True}

    elif parts[0] == "all" and len(parts) == 2:
        intensity = int(parts[1])
        return {"cmd": "write", "data": [0x55, 0x04, 0x00, 0x00, 0x01, intensity, 0xAA], "keepalive": True}

    elif parts[0] == "h":
        on = 0x01 if len(parts) < 2 or parts[1] != "off" else 0x00
        return {"cmd": "write", "data": [0x55, 0x05, on, 0x37, 0x00, 0x00, 0x00], "keepalive": False}

    elif parts[0] == "stop":
        return {"cmd": "multi_write", "data": [
            [0x55, 0x03, 0x00, 0x00, 0x00, 0x00, 0x00],
            [0x55, 0x09, 0x00, 0x00, 0x00, 0x00, 0x00],
            [0x55, 0x04, 0x00, 0x00, 0x00, 0x00, 0xAA],
        ], "keepalive": False}

    elif parts[0] == "raw" and len(parts) >= 2:
        return {"cmd": "write", "data": [int(x, 16) for x in parts[1:]], "keepalive": False}

    return None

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

    elif data.get("role") == "controller":
        print("Controller connected")
        try:
            async for msg in ws:
                data = json.loads(msg)
                cmd_str = data.get("cmd_str", "")
                payload = parse_command(cmd_str)
                if not bridge_ws:
                    await ws.send(json.dumps({"status": "error", "msg": "No bridge connected"}))
                elif payload:
                    await bridge_ws.send(json.dumps(payload))
                    await ws.send(json.dumps({"status": "ok", "sent": cmd_str}))
                    print(f"Controller cmd: {cmd_str}")
                else:
                    await ws.send(json.dumps({"status": "error", "msg": "Bad command"}))
        except websockets.ConnectionClosed:
            print("Controller disconnected")

    else:
        print(f"Unknown client: {data}")
        await ws.close()

async def command_loop():
    global bridge_ws
    while True:
        try:
            cmd = await asyncio.get_event_loop().run_in_executor(None, input, "> ")
        except EOFError:
            await asyncio.Future()
        if not bridge_ws:
            print("No bridge connected")
            continue
        payload = parse_command(cmd)
        if payload:
            await bridge_ws.send(json.dumps(payload))
            print(f"Sent: {cmd.strip()}")
        elif cmd.strip() == "help":
            print("v <mode> <str> vibrate (mode 1-10, strength 1-10)")
            print("s <mode> <str> suction (mode 1-10, strength 1-10)")
            print("t <0-255>     thrust (needs keepalive)")
            print("all <0-255>   all motors together")
            print("h [off]       heating on/off")
            print("stop          stop all")
            print("raw <hex...>  send raw bytes")
        elif cmd.strip():
            print("Unknown. Type 'help'")

async def main():
    server = await websockets.serve(handler, "0.0.0.0", 9876)
    print("Server listening on ws://0.0.0.0:9876")
    await command_loop()

if __name__ == "__main__":
    asyncio.run(main())
