"""Generate HA knx.yaml from the ETS project loaded in HA (knx/get_knx_project dump).
Keeps names of entities that already exist (matched by their command address)."""
import json, re, collections
SP = "/home/claude/src/homeassistant/"
p = json.load(open(SP + "knxproj.json"))["result"]
GA, CO = p["group_addresses"], p["communication_objects"]
old = json.load(open(SP + "ents.json"))  # parsed current knx.yaml
oldname = {}
for e in old:
    for k in ("address", "move_long_address", "operation_mode_address", "state_address"):
        if k in e: oldname.setdefault((e["_sec"], e[k]), e["name"])
# hand-made climate 'UG Einlieger Wohnen' used mode GAs, key it by its temperature address
oldname[("climate", "4/0/66")] = "UG Einlieger Wohnen"
oldname[("climate", "4/0/26")] = "Heizung UG Keller"
def nlinks(g): return len(GA[g]["communication_object_ids"])
def chans(devs):
    ch = collections.defaultdict(dict)
    for c in CO.values():
        if c["device_address"] in devs and c["group_address_links"]:
            ch[(c["device_address"], re.sub(r"^(Kanal|Channel)\s+", "", (c.get("channel") or c["text"]).strip()))][c["function_text"]] = c["group_address_links"]
    return ch
def own(links):  # the channel's own GA: linked to this object only (fallback: last)
    o = [g for g in links if nlinks(g) == 1]
    return o[0] if o else links[-1]
FLOOR = {"0": "UG", "1": "EG", "2": "OG", "3": "Garage", "4": "Aussen"}
def floor(g): return FLOOR.get(g.split("/")[1], "")
def clean(n):
    n = re.sub(r"\s*(An\s*/\s*Aus|An/Aus|Auf\s*/\s*Ab|Auf/Ab|Auf/Zu|Messwert|Stellwert|Decke An / Aus)\s*$", "", n).strip()
    n = re.sub(r"^Wohnzimmer Einliegerwohnung", "Einlieger", n); n = re.sub(r"^(Küche|Bad|Essen) Einliegerwohnung", r"Einlieger \1", n)
    n = n.replace("Küche Rolladen", "Küche").replace("Garage innen", "innen").replace("Einlieger Decke", "Einlieger Wohnen Decke")
    return n.replace("Einliegerwohnung", "Einlieger").replace("Bad Gäste", "WC").replace("Kind 1", "Ruben").replace("Kind 2", "Evelyn").replace("  ", " ")
out = collections.defaultdict(list)
# ---------------- lights -----------------
for (dev, ch), f in sorted(chans({"1.1.10", "1.1.21", "1.1.41", "1.2.2", "1.1.12", "1.1.42"}).items()):
    sw = f.get("Switch On/Off") or f.get("Switch")
    st = f.get("State") or f.get("State On/Off")
    if not sw or ch.startswith("Central"): continue
    a = own(sw) if not any(nlinks(g) == 1 for g in sw) else [g for g in sw if nlinks(g) == 1][0]
    a = sw[0]  # first link = the channel's own switch GA here (second is the floor central 0/x/0)
    if a.startswith(("8/", "2/")):  # door opener, garage pulses, sockets -> switches below
        if a.startswith("2/"): out["switch"].append({"name": oldname.get(("switch", a)) or "Steckdosen " + ("Aussen EG" if a == "2/1/100" else "Aussen OG"), "address": a, "state_address": st[0]})
        continue
    d = {"name": oldname.get(("light", a)) or "Licht " + floor(a) + " " + clean(GA[a]["name"]), "address": a}
    if st: d["state_address"] = st[0]
    if "Dim absolutely" in f:
        d["brightness_address"] = f["Dim absolutely"][0]; d["brightness_state_address"] = f["State dim value"][0]
    out["light"].append(d)
# ---------------- covers -----------------
cch = chans({"1.1.11", "1.1.14", "1.1.24", "1.1.25", "1.1.43", "1.1.44"})
sendcount = collections.Counter(f["Status current position"][0] for f in cch.values())
groups = {}
for (dev, ch), f in sorted(cch.items()):
    st = f["Status current position"][0]; ud = f["Shutter up/down"]
    grp = [g for g in ud if nlinks(g) > 1]
    if sendcount[st] > 1 and grp:
        g = grp[0]
        if g not in groups:
            i = int(g.split("/")[2])
            groups[g] = {"name": oldname.get(("cover", g)) or "Rollladen " + clean(GA[g]["name"]) + " gesamt", "move_long_address": g,
                         "stop_address": f"{g.rsplit('/',1)[0]}/{i+1}", "position_address": f["Absolute position"][[x for x in f["Absolute position"]].index(next(x for x in f["Absolute position"] if nlinks(x) > 1))],
                         "position_state_address": st}
    mine = own(ud)
    d = {"name": oldname.get(("cover", mine)) or "Rollladen " + clean(GA[mine]["name"]), "move_long_address": mine,
         "stop_address": own(f["Stop"]), "position_address": own(f["Absolute position"])}
    if sendcount[st] == 1: d["position_state_address"] = st
    out["cover"].append(d)
out["cover"] = list(groups.values()) + out["cover"]
# ---------------- climate + valve sensors ------------------
hch = chans({"1.1.13", "1.1.26", "1.1.45"})
seen = set()
for (dev, ch), f in sorted(hch.items()):
    mode = f["Mode selection"][0]; t = f["Temperature value"][0]
    if mode not in seen and "Setpoint comfort" in f:
        seen.add(mode)
        room = clean(GA[mode]["name"].replace(" Betriebsartvorwahl", ""))
        out["climate"].append({"name": oldname.get(("climate", mode)) or f"Heizung {floor(mode)} {room}", "temperature_address": t,
            "target_temperature_address": f["Setpoint comfort"][0], "target_temperature_state_address": f["Current setpoint"][0],
            "operation_mode_address": mode, "controller_status_state_address": f["DPT_HVAC Status"][0],
            "operation_modes": ["comfort", "standby", "economy", "building_protection"], "min_temp": 15, "max_temp": 26, "temperature_step": 0.5})
    sv = f["State control value"][0]
    out["sensor"].append({"name": oldname.get(("sensor", sv)) or "Stellwert " + floor(sv) + " " + clean(GA[sv]["name"]), "state_address": sv, "type": "percent"})
# ---------------- other sensors, switches, button --------------------
for e in old:
    if e["_sec"] == "sensor" and not e["name"].startswith("Stellwert"): out["sensor"].append({k: v for k, v in e.items() if not k.startswith("_")})
    if e["_sec"] == "switch" and (e["name"].startswith("Heizung zentral") or e["name"].startswith("Referenzfahrt")): out["switch"].append({k: v for k, v in e.items() if not k.startswith("_")})
out["sensor"].append({"name": "Temperatur UG Technikraum", "state_address": "4/0/40", "type": "temperature"})
out["button"].append({"name": "Garagentor stop", "address": "8/2/2"})
json.dump(out, open(SP + "ets_new.json", "w"), ensure_ascii=False, indent=1)
for k, v in out.items(): print(k, len(v))
