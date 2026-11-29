# send one "+" on a setpoint-shift GA and print the actuator's current setpoint before/after
import asyncio, json, sys, websockets
T = open('/home/claude/ha.env').read().strip().split('=')[-1].strip().strip('"')
shift, cur = sys.argv[1], sys.argv[2]
async def main():
    async with websockets.connect("ws://10.29.1.10:8123/api/websocket", max_size=None) as ws:
        await ws.recv(); await ws.send(json.dumps({"type": "auth", "access_token": T})); await ws.recv()
        n = 0
        async def call(**m):
            nonlocal n; n += 1; m["id"] = n; await ws.send(json.dumps(m))
            while True:
                r = json.loads(await ws.recv())
                if r.get("id") == n: return r
        async def val():
            await call(type="call_service", domain="knx", service="read", service_data={"address": cur})
            await asyncio.sleep(1.5)
            t = (await call(type="knx/group_monitor_info"))["result"]["recent_telegrams"]
            v = [x for x in t if x["destination"] == cur and x["telegramtype"] != "GroupValueRead"]
            return max(v, key=lambda x: x["timestamp"])["value"]
        b = await val()
        await call(type="call_service", domain="knx", service="send", service_data={"address": shift, "payload": int(sys.argv[3]) if len(sys.argv)>3 else 1})
        await asyncio.sleep(1.5)
        print(shift, cur, b, "->", await val())
asyncio.run(main())
