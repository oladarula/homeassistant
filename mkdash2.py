"""Haus dashboard, tree layout: start page with area tiles -> one subview per area,
grouped by room. Writes dash-haus.json."""
import json, sys
sys.path.insert(0, "/home/claude/homeassistant")
from rooms import FLOORS
S = json.load(open("/home/claude/homeassistant/ha-states.json"))
BASE = "/dashboard-haus/"
_ets = json.load(open("/home/claude/homeassistant/ets_new.json"))
# covers without a status GA of their own (actuator reports only on the group GA)
NOSTATE = set()  # since 2026-11-27 every shutter channel sends its own status
PRESETS = [{"type": "climate-preset-modes", "style": "dropdown", "preset_modes": ["comfort", "standby", "economy", "building_protection"]}]
NAMES = {  # short tile names inside a room section
 "switch.shelly_akzentleuchte_flur": "Akzentlicht", "switch.tasmota_innen_01_tasmota": "Entfeuchter",
 "sensor.luftfeuchtigkeit_og_elternbad": "Luftfeuchte", "binary_sensor.garage_offen": "Tor offen",
 "binary_sensor.garage_geschlossen": "Tor geschlossen", "switch.garagentor_auf": "Tor auf", "switch.garagentor_zu": "Tor zu",
 "sensor.temperatur_ug_technik_wwtank_ein": "WW-Speicher ein", "sensor.temperatur_ug_technik_wwtank_aus": "WW-Speicher aus",
 "sensor.temperatur_ug_technik_wwtank_solar_ein": "Solar ein", "sensor.temperatur_ug_technik_fbh_ein": "FBH Vorlauf",
 "sensor.temperatur_ug_technik_fbh_aus": "FBH Rücklauf",
 "cover.rollladen_bad_kinder": "Rollladen", "cover.rollladen_wc": "Rollladen", "cover.fenster_wc": "Fenster",
 "cover.rollladen_ankleide": "Rollladen", "light.licht_ug_einlieger_wohnen_decke": "Wohnen Decke", "light.licht_ug_einlieger_kuche": "Küche",
 "sensor.temperatur_ug_technikraum": "Temperatur",
 "sensor.zhb_a4c138ff640003aa_temperature": "Temperatur", "sensor.zhb_a4c138ff640003aa_humidity": "Luftfeuchte", "switch.steckdosen_aussen_eg": "Steckdosen EG", "switch.steckdosen_aussen_og": "Steckdosen OG",
 "binary_sensor.zhb_7cc6b6fffe34ebf7_occupancy": "Anwesenheit", "sensor.zhb_a4c1381c4f94bda3_temperature": "Temperatur", "sensor.zhb_a4c1381c4f94bda3_humidity": "Luftfeuchte",
 "light.licht_garage_innen": "Licht innen", "button.garagentor_stop": "Tor stop",
 **{f"cover.rollladen_{r}": "Alle Rollläden" for r in ("eltern", "bad_eltern", "ruben", "evelyn", "kuche", "einlieger")},
 **{f"cover.rollladen_{r}_{i}": f"Rollladen {i}" for r in ("eltern", "bad_eltern", "ruben", "evelyn", "kuche", "einlieger") for i in range(1, 5)},
 "cover.rollladen_wohnzimmer": "Alle Rollläden", "cover.rollladen_wohnzimmer_schiebe_s": "Schiebetür Süd",
 "cover.rollladen_wohnzimmer_schiebe_w": "Schiebetür West", "cover.rollladen_wohnzimmer_fest_s": "Fenster Süd",
 "cover.rollladen_wohnzimmer_fest_w": "Fenster West", "cover.rollladen_wohnzimmer_fest_sitz": "Fenster Sitzecke",
 "cover.rollladen_wohnzimmer_tur_garage": "Tür Garage",
}
CONFIRM = {"switch.garagentor_auf": "Garagentor öffnen?", "switch.garagentor_zu": "Garagentor schließen?", "switch.haustuer_oeffnen": "Haustür wirklich öffnen?"}
def heading(t, icon=None):
    h = {"type": "heading", "heading": t}
    if icon: h["icon"] = icon
    return h
def short(e, room):
    if e in NAMES: return NAMES[e]
    n = S[e][1] or e
    for p in ("Licht ", "Rollladen ", "Heizung ", "OG ", "EG ", "UG ", "Aussen ", "Einlieger "): n = n.replace(p, "")
    n = n.replace("Eltern Bad ", "").replace("Kinder Bad ", "").replace("Bad ", "").replace("Wohnzimmer ", "")
    if e.startswith("climate."): return "Heizung"
    if e.startswith("sensor.stellwert"): return "Ventil"
    if e.startswith("sensor.soll_aktiv"): return "Soll aktiv"
    if e.startswith("cover."): n = n.replace("Schiebe S", "Schiebetür Süd").replace("Schiebe W", "Schiebetür West").replace("Fest S", "Fenster Süd").replace("Fest W", "Fenster West").replace("Fest Sitz", "Fenster Sitzecke").replace("Tür Garage", "Tür Garage")
    n = n.strip()
    for w in (room, room.replace("ü", "u"), "Wirtschaftsraum", "Küche", "Kuche", "Ankleide", "Garage"):
        if n.startswith(w) and room in ("Keller", w, "Küche") and w != n: n = n[len(w):].strip()
        elif n == w: n = ""
    kind = "Licht" if e.startswith("light.") else "Rollladen" if e.startswith("cover.") else room
    if e.startswith("cover.") and n: n = "Rollladen " + n
    return n or kind
def tile(e, name, **kw):
    assert e in S, e
    c = {"type": "tile", "entity": e, "name": name}
    if e.startswith(("light.", "switch.shelly", "switch.tasmota")):
        c["tap_action"] = {"action": "toggle"}; c["hold_action"] = {"action": "more-info"}
    if e.startswith("cover."):
        c.update({"features": [{"type": "cover-open-close"}], "features_position": "inline", "grid_options": {"columns": 12}})
        if e in NOSTATE: c["hide_state"] = True
    if e.startswith("climate."):
        c.update({"features": [{"type": "target-temperature"}], "features_position": "inline", "grid_options": {"columns": 12}, "state_content": ["current_temperature"]})
    if e.startswith("button."):
        c["tap_action"] = c["icon_tap_action"] = {"action": "perform-action", "perform_action": "button.press", "target": {"entity_id": e}}
    if e in CONFIRM:
        c["tap_action"] = c["icon_tap_action"] = {"action": "toggle", "confirmation": {"text": CONFIRM[e]}}
    c.update(kw)
    return c
def nav(entity, name, icon, path):
    return {"type": "tile", "entity": entity, "name": name, "icon": icon, "vertical": False,
            "tap_action": {"action": "navigate", "navigation_path": BASE + path},
            "icon_tap_action": {"action": "navigate", "navigation_path": BASE + path}, "hold_action": {"action": "none"}}
ALLOFF = {"type": "tile", "entity": "script.alle_lichter_aus", "name": "Alle Lichter aus", "icon": "mdi:lightbulb-group-off",
          "color": "red", "hide_state": True,
          "tap_action": {"action": "perform-action", "perform_action": "script.turn_on", "target": {"entity_id": "script.alle_lichter_aus"}},
          "icon_tap_action": {"action": "perform-action", "perform_action": "script.turn_on", "target": {"entity_id": "script.alle_lichter_aus"}},
          "hold_action": {"action": "none"}}
def sec(title, cards, icon=None): return {"type": "grid", "cards": [heading(title, icon)] + cards}
def order(es):  # lights/switches first, then sensors, covers, climate
    rank = lambda e: 0 if e.startswith(("light.", "switch.")) else 1 if e.startswith(("sensor.", "binary_sensor.")) else 2 if e.startswith("cover.") else 3
    return sorted(es, key=rank)

views = []
# ---- start page -------------------------------------------------------------------
views.append({"title": "Haus", "path": "start", "icon": "mdi:home", "type": "sections", "max_columns": 3, "sections": [
  sec("Schnellzugriff", [ALLOFF, tile("cover.garagentor", "Garage"),
      tile("switch.haustuer_oeffnen", "Haustür öffnen", icon="mdi:door-open"), tile("binary_sensor.klingel", "Klingel", icon="mdi:bell")], "mdi:gesture-tap"),
  sec("Bereiche", [nav("sensor.lichter_og", "Obergeschoss", "mdi:home-floor-2", "og"), nav("sensor.lichter_eg", "Erdgeschoss", "mdi:home-floor-1", "eg"),
      nav("sensor.lichter_ug", "Untergeschoss", "mdi:home-floor-negative-1", "ug"), nav("sensor.lichter_aussen", "Außen", "mdi:home-outline", "aussen"),
      nav("sensor.heizung_raume_unter_soll", "Heizung", "mdi:radiator", "heizung"), nav("number.kwl_lufterstufe", "Lüftung (Stufe)", "mdi:fan", "lueftung"),
      nav("sensor.knx_interface_connection_established", "Einrichtung", "mdi:cog", "einrichtung")], "mdi:floor-plan"),
  sec("Wetter & Energie", [{"type": "weather-forecast", "entity": "weather.forecast_home", "forecast_type": "daily", "show_forecast": True, "grid_options": {"columns": 12}},
      tile("sensor.felicity_stack_charge", "Batterie"), tile("sensor.inverters_power", "PV"), tile("sensor.venus_dc_battery_power", "Batterie Leistung"),
      tile("sensor.hauptzaehler_power", "Netz"), tile("sensor.kwl_aussenluft", "Außentemperatur")], "mdi:weather-partly-cloudy"),
  # day-ahead market price, sensor from ha-config/packages/strompreis.yaml (2026-12-05)
  sec("Strompreis", [{"type": "tile", "entity": "sensor.strompreis_borse", "name": "Börsenpreis jetzt", "grid_options": {"columns": 12}},
      json.load(open("/home/claude/homeassistant/ha-config/strompreis-apexcharts.json"))], "mdi:currency-eur"),  # needs /local/apexcharts-card (v2.2.3)
]})
# ---- floors -------------------------------------------------------------------------
for fk, (title, icon, rooms) in FLOORS.items():
    secs = [{"type": "grid", "cards": [ALLOFF]}] if fk != "aussen" else []
    for room, es in rooms:
        secs.append(sec(room, [tile(e, short(e, room)) for e in order(es)]))
    views.append({"title": title, "path": fk, "icon": icon, "subview": True, "back_path": BASE + "start", "type": "sections", "max_columns": 3, "sections": secs})
# ---- heating ----------------------------------------------------------------------
clim = [(fk, room, e) for fk in ("og", "eg", "ug") for room, es in FLOORS[fk][2] for e in es if e.startswith("climate.")]
hsecs = []
for fk in ("og", "eg", "ug"):
    hsecs.append(sec(FLOORS[fk][0], [tile(e, room) for f, room, e in clim if f == fk], FLOORS[fk][1]))
hsecs.append(sec("Verlauf 24 h", [{"type": "history-graph", "hours_to_show": 24, "grid_options": {"columns": 12, "rows": 6},
    "entities": ["sensor.kwl_aussenluft"] + [{"entity": e, "name": f"{fk.upper()} {room}"} for fk, room, e in clim ]}], "mdi:chart-line"))
views.append({"title": "Heizung", "path": "heizung", "icon": "mdi:radiator", "subview": True, "back_path": BASE + "start", "type": "sections", "max_columns": 3, "sections": hsecs})
def conf(e, n, q):
    act = {"action": "perform-action", "perform_action": "button.press", "target": {"entity_id": e}} if e.startswith("button.") else {"action": "toggle"}
    return tile(e, n, tap_action={**act, "confirmation": {"text": q}}, icon_tap_action={**act, "confirmation": {"text": q}})
# ---- hot water (Vitocal 262-A via ViCare, 2026-11-29) -------------------------------
WW = "technikraum_e3_vitocal_262_02_"
[v for v in views if v["path"] == "heizung"][0]["sections"].insert(3, sec("Warmwasser", [
    tile(f"sensor.{WW}dhw_storage_top_temperature", "Speicher oben"), tile(f"sensor.{WW}dhw_storage_temperature", "Speicher Mitte"),
    tile(f"sensor.{WW}dhw_storage_bottom_temperature", "Speicher unten"), tile(f"binary_sensor.{WW}compressor", "Verdichter", icon="mdi:heat-pump"),
    tile(f"sensor.{WW}power_consumption", "Leistung", icon="mdi:flash"),
    tile(f"number.{WW}dhw_temperature", "Solltemperatur", features=[{"type": "numeric-input", "style": "buttons"}], features_position="inline", grid_options={"columns": 12}),
    tile(f"select.{WW}dhw_operating_mode", "Betriebsart", features=[{"type": "select-options"}], features_position="inline", grid_options={"columns": 12}),
    tile(f"sensor.{WW}electricity_consumption_today", "Strom heute"), tile(f"sensor.{WW}seasonal_performance_factor_domestic_hot_water", "JAZ", icon="mdi:speedometer"),
    conf(f"button.{WW}activate_one_time_charge", "Einmal aufladen", "Warmwasser jetzt einmal aufladen?"),
    {"type": "history-graph", "hours_to_show": 48, "grid_options": {"columns": 12, "rows": 4},
     "entities": [{"entity": f"sensor.{WW}dhw_storage_top_temperature", "name": "oben"}, {"entity": f"sensor.{WW}dhw_storage_temperature", "name": "Mitte"},
                  {"entity": f"sensor.{WW}dhw_storage_bottom_temperature", "name": "unten"}]}], "mdi:water-boiler"))
# ---- ventilation --------------------------------------------------------------------
views.append({"title": "Lüftung", "path": "lueftung", "icon": "mdi:fan", "subview": True, "back_path": BASE + "start", "type": "sections", "max_columns": 3, "sections": [
  sec("Betrieb", [tile("select.kwl_betriebsart", "Betriebsart", features=[{"type": "select-options"}], features_position="inline", grid_options={"columns": 12}),
      tile("number.kwl_lufterstufe", "Lüfterstufe", features=[{"type": "numeric-input", "style": "buttons"}], features_position="inline", grid_options={"columns": 12}),
      tile("sensor.kwl_lufterleistung", "Leistung", icon="mdi:fan"), tile("binary_sensor.kwl_bypass", "Bypass")], "mdi:fan"),
  sec("Party / Standby", [tile("switch.kwl_partymodus", "Partymodus"), tile("sensor.kwl_party_restzeit", "Restzeit"),
      tile("switch.kwl_standby", "Standby"), tile("sensor.kwl_standby_restzeit", "Restzeit"),
      tile("number.kwl_party_stufe", "Party Stufe"), tile("number.kwl_party_dauer", "Party Dauer"),
      tile("number.kwl_standby_stufe", "Standby Stufe"), tile("number.kwl_standby_dauer", "Standby Dauer")], "mdi:party-popper"),
  sec("Temperaturen", [tile("sensor.kwl_aussenluft", "Außenluft"), tile("sensor.kwl_zuluft", "Zuluft"), tile("sensor.kwl_abluft", "Abluft"), tile("sensor.kwl_fortluft", "Fortluft")], "mdi:thermometer"),
  sec("Status", [tile("sensor.kwl_drehzahl_zuluft", "Drehzahl Zuluft"), tile("sensor.kwl_drehzahl_abluft", "Drehzahl Abluft"),
      tile("binary_sensor.kwl_filterwechsel_fallig", "Filter fällig"), tile("sensor.kwl_filterwechsel_in", "Filter in"),
      tile("sensor.kwl_fehler", "Fehler"), tile("sensor.kwl_warnungen", "Warnungen"),
      conf("button.kwl_filter_reset", "Filter zurücksetzen", "Filterwechsel-Zähler zurücksetzen?")], "mdi:information-outline"),
]})
# ---- setup --------------------------------------------------------------------------
ref = sorted(e for e in S if e.startswith("switch.referenzfahrt_"))
views.append({"title": "Einrichtung", "path": "einrichtung", "icon": "mdi:cog", "subview": True, "back_path": BASE + "start", "type": "sections", "max_columns": 3, "sections": [
  sec("Automatik", [tile("input_boolean.schlafmutzen", "Schlafmützen (10 Uhr nicht hoch)"), tile("input_boolean.beschattung", "Beschattung (Mai–Aug)"),
      tile("input_boolean.arbeit_in_der_garage", "Arbeit in der Garage (Tor bleibt offen)"),
      # UniFi policy "Kinder Nachtsperre", switched 23:00-09:00 by automation kinder_nachtsperre (2026-12-06)
      {"type": "tile", "entity": "switch.unifi_network_kinder_nachtsperre", "name": "Kinder-Internet gesperrt", "icon": "mdi:web-cancel"}], "mdi:robot"),
  sec("Heizung zentral", [conf("switch.heizung_zentral_komfortbetrieb", "Komfort", "Alle Räume auf Komfort?"),
      conf("switch.heizung_zentral_nachtabsenkung", "Nachtabsenkung", "Nachtabsenkung für alle Räume?"),
      conf("switch.heizung_zentral_frostschutz", "Frostschutz", "Frostschutz für alle Räume?")], "mdi:radiator"),
  sec("Rollläden Referenzfahrt", [conf(e, S[e][1].replace("Referenzfahrt ", ""), f"{S[e][1]} starten?") for e in ref], "mdi:window-shutter-cog"),
  sec("KNX", [tile("sensor.knx_interface_connection_established", "Verbunden seit"), tile("sensor.knx_interface_telegrams", "Telegramme")], "mdi:lan"),
]})
cfg = {"title": "Haus", "views": views}
json.dump(cfg, open("/home/claude/homeassistant/dash-haus.json", "w"), ensure_ascii=False, indent=1)
print("views", len(views), "| per view:", [(v["path"], sum(len(s["cards"]) - 1 for s in v["sections"])) for v in views])
for v in views[1:4]:
    for s_ in v["sections"][1:3]: print(v["path"], [c.get("name") for c in s_["cards"][1:]])
