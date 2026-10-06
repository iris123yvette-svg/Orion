import asyncio
import websockets
import json
import sys

GROUP = "f3dbe29e26e54370ae261d19c031a308"
DEVICE_ID = "12"

async def send_control(session_id, motor, value):
    ws_url = f"wss://api.app.knightjenay.cn/websocket-kisstoy?group={GROUP}"
    async with websockets.connect(ws_url) as ws:
        await asyncio.wait_for(ws.recv(), timeout=5)
        bind = json.dumps({
            "event": "binding",
            "data": {"id": session_id, "group": GROUP, "device_id": DEVICE_ID}
        })
        await ws.send(bind)
        await asyncio.wait_for(ws.recv(), timeout=5)
        try:
            await asyncio.wait_for(ws.recv(), timeout=3)
        except asyncio.TimeoutError:
            pass
        ctrl = json.dumps({
            "event": "control",
            "data": {
                "target": GROUP,
                "device_id": DEVICE_ID,
                "motors": {str(motor): value}
            }
        })
        await ws.send(ctrl)
        resp = await asyncio.wait_for(ws.recv(), timeout=5)
        print(f"motor {motor}={value} | {resp}")

if __name__ == "__main__":
    asyncio.run(send_control(sys.argv[1], int(sys.argv[2]), int(sys.argv[3])))
