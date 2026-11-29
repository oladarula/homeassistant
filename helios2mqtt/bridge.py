"""Helios easyControls -> MQTT bridge with Home Assistant discovery.

Polls the KWL every POLL seconds, publishes retained states under helios/kwl/<key>,
accepts commands on helios/kwl/<key>/set and announces everything via MQTT discovery.
Entity ids match the former openHAB-REST sensors (sensor.kwl_aussenluft, ...).
"""
import json, os, threading, time, logging
import paho.mqtt.client as mqtt
from helios import Helios, HeliosError

HOST, BROKER, POLL = os.environ.get("HELIOS_HOST", "10.29.1.112"), os.environ.get("MQTT_HOST", "127.0.0.1"), int(os.environ.get("POLL", "30"))
BASE, DISC = "helios/kwl", "homeassistant"
log = logging.getLogger("helios2mqtt")

T = {"device_class": "temperature", "unit_of_measurement": "°C", "state_class": "measurement"}
RPM = {"unit_of_measurement": "rpm", "state_class": "measurement", "icon": "mdi:fan"}
MIN = {"device_class": "duration", "unit_of_measurement": "min"}
# key: (variable, registers to read, component, name, extra discovery fields)
E = {
 "aussenluft":       (104, 8, "sensor", "Außenluft", T),
 "zuluft":           (105, 8, "sensor", "Zuluft", T),
 "fortluft":         (106, 8, "sensor", "Fortluft", T),
 "abluft":           (107, 8, "sensor", "Abluft", T),
 "lufterleistung":   (103, 6, "sensor", "Lüfterleistung", {"unit_of_measurement": "%", "state_class": "measurement", "icon": "mdi:fan"}),
 "drehzahl_zuluft":  (348, 6, "sensor", "Drehzahl Zuluft", RPM),
 "drehzahl_abluft":  (349, 6, "sensor", "Drehzahl Abluft", RPM),
 "filterwechsel_in": (1033, 9, "sensor", "Filterwechsel in", MIN),
 "fehler":           (1123, 9, "sensor", "Fehler", {"icon": "mdi:alert-circle-outline"}),
 "warnungen":        (1124, 6, "sensor", "Warnungen", {"icon": "mdi:alert-outline"}),
 "infos":            (1125, 6, "sensor", "Infos", {"icon": "mdi:information-outline", "entity_category": "diagnostic"}),
 "party_restzeit":   (93, 6, "sensor", "Party Restzeit", MIN),
 "standby_restzeit": (98, 6, "sensor", "Standby Restzeit", MIN),
 "bypass":           (2119, 5, "binary_sensor", "Bypass", {"payload_on": "1", "payload_off": "0", "icon": "mdi:valve"}),
 "filterwechsel_fallig": (1031, 5, "binary_sensor", "Filterwechsel fällig", {"payload_on": "1", "payload_off": "0", "device_class": "problem"}),
 "betriebsart":      (101, 5, "select", "Betriebsart", {"options": ["Auto", "Manuell"], "icon": "mdi:auto-mode"}),
 "lufterstufe":      (102, 5, "number", "Lüfterstufe", {"min": 0, "max": 4, "step": 1, "mode": "slider", "icon": "mdi:fan"}),
 "partymodus":       (94, 5, "switch", "Partymodus", {"payload_on": "1", "payload_off": "0", "icon": "mdi:party-popper"}),
 "party_dauer":      (91, 6, "number", "Party Dauer", {"min": 5, "max": 180, "step": 5, "unit_of_measurement": "min", "mode": "box", "entity_category": "config"}),
 "party_stufe":      (92, 5, "number", "Party Stufe", {"min": 0, "max": 4, "step": 1, "mode": "slider", "entity_category": "config"}),
 "standby":          (99, 5, "switch", "Standby", {"payload_on": "1", "payload_off": "0", "icon": "mdi:power-sleep"}),
 "standby_dauer":    (96, 6, "number", "Standby Dauer", {"min": 5, "max": 180, "step": 5, "unit_of_measurement": "min", "mode": "box", "entity_category": "config"}),
 "standby_stufe":    (97, 5, "number", "Standby Stufe", {"min": 0, "max": 4, "step": 1, "mode": "slider", "entity_category": "config"}),
 "filter_reset":     (1034, 0, "button", "Filterwechsel zurücksetzen", {"payload_press": "1", "entity_category": "config", "icon": "mdi:air-filter"}),
}
SELECT = {"betriebsart": {"0": "Auto", "1": "Manuell"}}
DEVICE = {"identifiers": ["helios_kwl"], "name": "KWL", "manufacturer": "Helios", "model": "KWL EC 500 W R (easyControls)"}

h = Helios(HOST)
cli = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="helios2mqtt")
poll_now = threading.Event()

def discovery():
    for key, (var, cnt, comp, name, extra) in E.items():
        c = {"name": name, "unique_id": f"helios_kwl_{key}", "default_entity_id": f"{comp}.kwl_{key}", "device": DEVICE,
             "availability_topic": f"{BASE}/status", **extra}
        if comp != "button": c["state_topic"] = f"{BASE}/{key}"
        if comp in ("select", "number", "switch", "button"): c["command_topic"] = f"{BASE}/{key}/set"
        cli.publish(f"{DISC}/{comp}/helios_kwl/{key}/config", json.dumps(c, ensure_ascii=False), retain=True)

def on_connect(c, userdata, flags, rc, props=None):
    log.info("mqtt connected rc=%s", rc)
    c.publish(f"{BASE}/status", "online", retain=True)
    discovery()
    c.subscribe(f"{BASE}/+/set")
    poll_now.set()

def on_message(c, userdata, msg):
    key = msg.topic.split("/")[-2]
    if key not in E: return
    var, _, comp, _, extra = E[key]
    val = msg.payload.decode().strip()
    if key in SELECT: val = {v: k for k, v in SELECT[key].items()}.get(val)
    elif comp == "number": val = str(int(float(val)))
    if val is None: return
    try:
        h.set(var, val); log.info("set %s (v%05d) = %s", key, var, val)
    except Exception as e:
        log.error("set %s failed: %s", key, e)
    time.sleep(1); poll_now.set()

def poll():
    ok = True
    for key, (var, cnt, comp, _, _) in E.items():
        if comp == "button": continue
        try:
            v = h.get(var, cnt)
        except Exception as e:
            log.warning("read %s failed: %s", key, e); ok = False; continue
        if key in SELECT: v = SELECT[key].get(v, v)
        cli.publish(f"{BASE}/{key}", v, retain=True)
    cli.publish(f"{BASE}/status", "online" if ok else "offline", retain=True)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cli.will_set(f"{BASE}/status", "offline", retain=True)
    cli.on_connect, cli.on_message = on_connect, on_message
    cli.connect(BROKER, 1883, 60)
    cli.loop_start()
    while True:
        poll_now.wait(POLL); poll_now.clear()
        try: poll()
        except Exception as e: log.error("poll failed: %s", e)
