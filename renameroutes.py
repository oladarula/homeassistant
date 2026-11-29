import json, ssl, urllib.request
K = open('/home/claude/unifi.env').read().strip().split('=')[-1]
c = ssl._create_unverified_context()
U = "https://10.29.3.10/proxy/network/api/s/default/rest/routing"
def req(m, url, body=None):
    r = urllib.request.Request(url, method=m, data=json.dumps(body).encode() if body else None,
        headers={"X-API-KEY": K, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, context=c))["data"]
for r in req("GET", U):
    if r["name"].startswith("openhab1 "):
        r2 = dict(r); r2["name"] = r["name"].replace("openhab1 ", "mqtt1 ", 1)
        req("PUT", f"{U}/{r['_id']}", r2)
for r in req("GET", U): print(r["name"], r["static-route_network"], r["static-route_nexthop"], r["enabled"])
