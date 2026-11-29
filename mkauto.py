"""Port of the openHAB shutter/garage rules to HA automations (POST /api/config/automation/config/<id>)."""
import json, sys, urllib.request
T = open('/home/claude/ha.env').read().strip().split('=')[-1].strip().strip('"')
DEHUM = "switch.tasmota_innen_01_tasmota"   # Luftentfeuchter Elternbad (Tasmota innen_01)
BATH_H = "sensor.luftfeuchtigkeit_og_elternbad"
REF_H = "sensor.zhb_a4c138ff640003aa_humidity"  # TempHum Küche (EG) as whole-house reference
REF_OK = ("{% set bath = states(" + repr(BATH_H) + ") | float(none) %}{% set r = states[" + repr(REF_H) + "] %}"
          "{% set ref = r.state | float(none) if r and (now() - r.last_reported).total_seconds() < 21600 else none %}")
C = lambda n: "cover.rollladen_" + n
DUSK = [C(n) for n in ("einlieger", "wc", "kuche", "wohnzimmer_schiebe_s", "wohnzimmer_fest_s", "wohnzimmer_fest_w", "wohnzimmer_schiebe_w",
        "wohnzimmer_fest_sitz", "wohnzimmer_tur_garage", "eltern", "ankleide", "bad_eltern", "ruben", "evelyn", "bad_kinder")]
DAWN = DUSK[:9]                       # UG + EG; OG stays down until 10:00
ALL = DUSK                            # openHAB group "Rollaeden"
SOUTH = [C(n) for n in ("kuche", "wohnzimmer_schiebe_s", "wohnzimmer_fest_s", "eltern", "bad_eltern", "ruben", "evelyn", "bad_kinder")]
WEST = [C(n) for n in ("einlieger", "wohnzimmer_fest_w", "wohnzimmer_schiebe_w", "wohnzimmer_fest_sitz", "wohnzimmer_tur_garage", "eltern", "ankleide")]
OG_LIGHTS = ["light.licht_og_eltern_bad_decke", "light.licht_og_eltern_bad_spiegel", "light.licht_og_kinder_bad_decke", "light.licht_og_kinder_bad_spiegel",
             "light.licht_og_flur", "light.licht_og_flur_wand", "light.licht_og_ruben", "light.licht_og_evelyn", "light.licht_og_eltern",
             "light.licht_og_ankleide", "switch.akzentleuchte_og_treppe"]
OCC = "binary_sensor.zhb_7cc6b6fffe34ebf7_occupancy"  # Presence Garage Sonoff SNZB-06P
SUMMER = {"condition": "template", "value_template": "{{ now().month in [5, 6, 7, 8] }}"}
def trig(id, **t): return {"id": id, **t}
def shade(ents, only_open):
    # openHAB: 55 % closed  ->  HA position 45 (100 = open); 'only_open' = openHAB 'if (item.state == 0)'
    if not only_open: return [{"action": "cover.set_cover_position", "target": {"entity_id": ents}, "data": {"position": 45}}]
    return [{"repeat": {"for_each": ents, "sequence": [{"if": [{"condition": "template", "value_template": "{{ state_attr(repeat.item, 'current_position') == 100 }}"}],
             "then": [{"action": "cover.set_cover_position", "target": {"entity_id": "{{ repeat.item }}"}, "data": {"position": 45}}]}]}}]
A = {
 "rollladen_abends_runter": {"alias": "Rollläden abends runter",
   "description": "Sonnenuntergang + 80 min, frühestens 18:00, spätestens 22:30 (aus openHAB from_dusk_till_dawn.rules)",
   "triggers": [trig("sun", trigger="sun", event="sunset", offset="01:20:00"), trig("early", trigger="time", at="18:00:00"), trig("late", trigger="time", at="22:30:00")],
   "conditions": [{"condition": "or", "conditions": [
       {"condition": "and", "conditions": [{"condition": "trigger", "id": "sun"}, {"condition": "time", "after": "18:00:00", "before": "22:30:00"}]},
       {"condition": "and", "conditions": [{"condition": "trigger", "id": "early"}, {"condition": "sun", "after": "sunset", "after_offset": "01:20:00"}]},
       {"condition": "and", "conditions": [{"condition": "trigger", "id": "late"}, {"condition": "sun", "before": "sunset", "before_offset": "01:20:00"}]}]}],
   "actions": [{"action": "cover.close_cover", "target": {"entity_id": DUSK}}], "mode": "single"},
 "rollladen_morgens_hoch": {"alias": "Rollläden morgens hoch (UG/EG)",
   "description": "Sonnenaufgang, frühestens 6:30, spätestens 8:00 (aus openHAB from_dusk_till_dawn.rules)",
   "triggers": [trig("sun", trigger="sun", event="sunrise"), trig("early", trigger="time", at="06:30:00"), trig("late", trigger="time", at="08:00:00")],
   "conditions": [{"condition": "or", "conditions": [
       {"condition": "and", "conditions": [{"condition": "trigger", "id": "sun"}, {"condition": "time", "after": "06:30:00", "before": "08:00:00"}]},
       {"condition": "and", "conditions": [{"condition": "trigger", "id": "early"}, {"condition": "sun", "after": "sunrise"}]},
       {"condition": "and", "conditions": [{"condition": "trigger", "id": "late"}, {"condition": "sun", "before": "sunrise"}]}]}],
   "actions": [{"action": "cover.open_cover", "target": {"entity_id": DAWN}}], "mode": "single"},
 "rollladen_10_uhr": {"alias": "10 Uhr: Rollläden hoch, Licht OG aus",
   "description": "Alle noch (fast) geschlossenen Rollläden hoch, außer Schlafmützen ist an; Licht OG immer aus (aus openHAB 'rest up')",
   "triggers": [{"trigger": "time", "at": "10:00:00"}], "conditions": [],
   "actions": [
     {"if": [{"condition": "state", "entity_id": "input_boolean.schlafmutzen", "state": "off"}],
      "then": [{"repeat": {"for_each": ALL, "sequence": [{"if": [{"condition": "template", "value_template": "{{ state_attr(repeat.item, 'current_position') | int(100) < 45 }}"}],
               "then": [{"action": "cover.open_cover", "target": {"entity_id": "{{ repeat.item }}"}}]}]}}]},
     {"action": "homeassistant.turn_off", "target": {"entity_id": OG_LIGHTS}}], "mode": "single"},
 "beschattung_sud_morgens": {"alias": "Beschattung Süd morgens",
   "description": "Mai–Aug 8:30 und 10:02: offene Südrollläden auf 55 % zu, wenn Beschattung an",
   "triggers": [{"trigger": "time", "at": "08:30:00"}, {"trigger": "time", "at": "10:02:00"}],
   "conditions": [SUMMER, {"condition": "state", "entity_id": "input_boolean.beschattung", "state": "on"}],
   "actions": shade(SOUTH, True), "mode": "single"},
 "beschattung_sud_mittags_auf": {"alias": "Beschattung Süd mittags aufheben",
   "description": "Mai–Aug 13:30: Südrollläden hoch", "triggers": [{"trigger": "time", "at": "13:30:00"}], "conditions": [SUMMER],
   "actions": [{"action": "cover.open_cover", "target": {"entity_id": SOUTH}}], "mode": "single"},
 "beschattung_west": {"alias": "Beschattung West",
   "description": "Mai–Aug 15:00: Westrollläden auf 55 % zu, wenn Beschattung an", "triggers": [{"trigger": "time", "at": "15:00:00"}],
   "conditions": [SUMMER, {"condition": "state", "entity_id": "input_boolean.beschattung", "state": "on"}],
   "actions": shade(WEST, False), "mode": "single"},
 "beschattung_west_auf": {"alias": "Beschattung West aufheben",
   "description": "Mai–Aug 20:00: Westrollläden hoch", "triggers": [{"trigger": "time", "at": "20:00:00"}], "conditions": [SUMMER],
   "actions": [{"action": "cover.open_cover", "target": {"entity_id": WEST}}], "mode": "single"},
 "garage_auto_zu": {"alias": "Garage automatisch schließen",
   "description": "Tor offen und 5 min niemand in der Garage (Sonoff SNZB-06P) -> zufahren. Sensor offline/unbekannt: nach 20 min wie früher in openHAB. 'Arbeit in der Garage' an: bleibt offen.",
   "triggers": [{"trigger": "state", "entity_id": "binary_sensor.garage_offen", "to": "on", "for": "00:05:00"},
                {"trigger": "state", "entity_id": OCC, "to": "off", "for": "00:05:00"},
                {"trigger": "state", "entity_id": "binary_sensor.garage_offen", "to": "on", "for": "00:20:00"}],
   "conditions": [{"condition": "state", "entity_id": "binary_sensor.garage_offen", "state": "on", "for": "00:05:00"},
                  {"condition": "state", "entity_id": "input_boolean.arbeit_in_der_garage", "state": "off"},
                  {"condition": "template", "value_template": "{% set o = states['" + OCC + "'] %}{% set door = (now() - states.binary_sensor.garage_offen.last_changed).total_seconds() %}"
                     "{{ (o.state == 'off' and (now() - o.last_changed).total_seconds() >= 300) or (o.state not in ['on', 'off'] and door >= 1200) }}"}],
   "actions": [{"action": "switch.turn_on", "target": {"entity_id": "switch.garagentor_zu"}}], "mode": "single"},
 "entfeuchter_an": {"alias": "Entfeuchter Elternbad an",
   "description": "Elternbad >= 55 % und mind. 10 Punkte feuchter als Referenz (TempHum Küche EG) -> Entfeuchter an. Referenz fehlt/>6 h alt: nur Bad-Wert. Nur beim Überschreiten von 55 %, damit nach dem 3-h-Stopp kein Neustart.",
   "triggers": [{"trigger": "numeric_state", "entity_id": BATH_H, "above": 54.99}],
   "conditions": [{"condition": "state", "entity_id": DEHUM, "state": "off"},
                  {"condition": "template", "value_template": REF_OK + "{{ ref is none or bath >= ref + 10 }}"}],
   "actions": [{"action": "switch.turn_on", "target": {"entity_id": DEHUM}}], "mode": "single"},
 "entfeuchter_aus": {"alias": "Entfeuchter Elternbad aus",
   "description": "Nach mind. 1 h aus, wenn Bad < 50 % oder kaum feuchter als Referenz (< Ref + 5, ganzes Haus feucht); spätestens nach 3 h. Gilt auch für manuelles Einschalten.",
   "triggers": [{"trigger": "time_pattern", "minutes": "/5"}, {"trigger": "state", "entity_id": BATH_H}],
   "conditions": [{"condition": "state", "entity_id": DEHUM, "state": "on", "for": "01:00:00"},
                  {"condition": "template", "value_template": REF_OK + "{% set mins = (now() - states[" + repr(DEHUM) + "].last_changed).total_seconds() / 60 %}"
                     "{{ mins >= 180 or bath is none or bath < 50 or (ref is not none and bath < ref + 5) }}"}],
   "actions": [{"action": "switch.turn_off", "target": {"entity_id": DEHUM}}], "mode": "single"},
}
for i, a in A.items():
    if len(sys.argv) > 1 and i not in sys.argv[1:]: continue
    r = urllib.request.Request(f"http://10.29.1.10:8123/api/config/automation/config/{i}", data=json.dumps(a).encode(), method="POST",
                               headers={"Authorization": "Bearer " + T, "Content-Type": "application/json"})
    print(i, urllib.request.urlopen(r).read().decode())
