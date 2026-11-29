"""tiny HA websocket helper: haws.py '<json msg>' ['<json msg>' ...] -> prints results"""
import asyncio, json, sys, websockets
T = open('/home/claude/ha.env').read().strip().split('=')[-1].strip().strip('"')
async def main():
    async with websockets.connect("ws://10.29.1.10:8123/api/websocket", max_size=None) as ws:
        await ws.recv(); await ws.send(json.dumps({"type": "auth", "access_token": T})); await ws.recv()
        for i, m in enumerate(sys.argv[1:], 1):
            m = json.loads(m); m["id"] = i; await ws.send(json.dumps(m))
            while True:
                r = json.loads(await ws.recv())
                if r.get("id") == i: break
            print(json.dumps({"ok": r.get("success"), "error": r.get("error"), "result": r.get("result")}, ensure_ascii=False)[:int(__import__("os").environ.get("HAWS_MAX","3000"))])
asyncio.run(main())
