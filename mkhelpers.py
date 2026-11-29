import json, sys, urllib.request
sys.path.insert(0, "/tmp/claude-1001/-home-claude/a70c1cd0-3579-495a-aa45-1ceda618f54d/scratchpad")
from rooms import FLOORS, lights
t = open('/home/claude/ha.env').read().strip().split('=')[-1].strip().strip('"')
H = {"Authorization": "Bearer " + t, "Content-Type": "application/json"}
def post(p, b):
    r = urllib.request.Request("http://10.29.1.10:8123" + p, data=json.dumps(b).encode(), method="POST", headers=H)
    return json.load(urllib.request.urlopen(r, timeout=30))
st = {x["entity_id"] for x in json.load(urllib.request.urlopen(urllib.request.Request("http://10.29.1.10:8123/api/states", headers=H)))}
def helper(name, tmpl):
    f = post("/api/config/config_entries/flow", {"handler": "template", "show_advanced_options": False})
    f = post("/api/config/config_entries/flow/" + f["flow_id"], {"next_step_id": "sensor"})
    f = post("/api/config/config_entries/flow/" + f["flow_id"], {"name": name, "state": tmpl})
    print(name, f.get("type"), f.get("result", {}).get("title") if isinstance(f.get("result"), dict) else f.get("errors"))
for fk, (title, icon, rooms) in FLOORS.items():
    name = "Lichter " + {"og": "OG", "eg": "EG", "ug": "UG", "aussen": "Außen"}[fk]
    ents = json.dumps(lights(fk))
    tmpl = "{% set n = " + ents + " | select('is_state', 'on') | list | count %}{{ 'alle aus' if n == 0 else (n ~ ' Licht an' if n == 1 else n ~ ' Lichter an') }}"
    if ("sensor." + name.lower().replace(" ", "_").replace("ß", "ss")) in st: print("exists", name); continue
    helper(name, tmpl)
rooms_c = [e for fk in ("og", "eg", "ug") for _, es in FLOORS[fk][2] for e in es if e.startswith("climate.")]
if "sensor.heizung_raume_unter_soll" not in st:
    helper("Heizung Räume unter Soll", "{% set n = namespace(c=0) %}{% for e in " + json.dumps(rooms_c) + " %}{% set a = state_attr(e, 'current_temperature') %}{% set s = state_attr(e, 'temperature') %}{% if a is number and s is number and a < s - 0.5 %}{% set n.c = n.c + 1 %}{% endif %}{% endfor %}{{ 'alle auf Soll' if n.c == 0 else n.c ~ ' unter Soll' }}")
