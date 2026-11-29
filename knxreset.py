# remove registry entries of YAML-defined KNX entities (unique_id not from the UI store / interface), then reload KNX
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
        yaml_ents = [e for e in reg if e["platform"] == "knx" and not (e.get("unique_id") or "").startswith("knx_es_") and not e["entity_id"].startswith("sensor.knx_interface")]
        print("removing", len(yaml_ents))
        for e in yaml_ents: await call(type="config/entity_registry/remove", entity_id=e["entity_id"])
        r = await call(type="call_service", domain="knx", service="reload", service_data={})
        print("reload", r.get("success"), r.get("error"))
asyncio.run(main())
