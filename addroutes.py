import json, ssl, urllib.request
K = open('/home/claude/unifi.env').read().strip().split('=')[-1]
c = ssl._create_unverified_context()
U = "https://10.29.3.10/proxy/network/api/s/default/rest/routing"
def req(m, url, body=None):
    r = urllib.request.Request(url, method=m, data=json.dumps(body).encode() if body else None,
        headers={"X-API-KEY": K, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, context=c))["data"]
have = {r.get("static-route_network") for r in req("GET", U)}
for ip in ("10.29.100.2", "10.29.100.3"):
    if ip + "/32" in have: print("exists", ip); continue
    r = req("POST", U, {"name": "openhab1 " + ip, "enabled": True, "type": "static-route",
        "static-route_type": "nexthop-route", "static-route_network": ip + "/32",
        "static-route_nexthop": "10.29.1.20", "static-route_distance": 1})
    print("added", r[0]["_id"], r[0]["static-route_network"], r[0]["static-route_nexthop"])
for r in req("GET", U): print(r["name"], r["static-route_network"], r["static-route_nexthop"], r["enabled"])
