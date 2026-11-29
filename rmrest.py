import asyncio, json, websockets
T = open('/home/claude/ha.env').read().strip().split('=')[-1].strip().strip('"')
async def main():
    async with websockets.connect("ws://10.29.1.10:8123/api/websocket", max_size=None) as ws:
        await ws.recv(); await ws.send(json.dumps({"type": "auth", "access_token": T})); await ws.recv()
        n = 0
        async def call(**m):
            nonlocal n; n += 1; m["id"] = n; await ws.send(json.dumps(m))
            while True:
                r = json.loads(await ws.recv())
                if r.get("id") == n: return r
        reg = (await call(type="config/entity_registry/list"))["result"]
        old = [e for e in reg if e["platform"] == "rest" and (e.get("unique_id") or "").startswith("openhab_kwl_")]
        for e in old:
            r = await call(type="config/entity_registry/remove", entity_id=e["entity_id"]); print("removed", e["entity_id"], r.get("success"))
asyncio.run(main())
