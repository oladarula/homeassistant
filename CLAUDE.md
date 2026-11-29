# Notes for Claude

House automation for Tempelstraße 29: Home Assistant (VM 103, http://10.29.1.10:8123, HA 2026.11.x) with KNX, Tasmota, Zigbee (SLZB hubs via MQTT), OpenDTU, Viessmann ViCare, Helios KWL (helios2mqtt on mqtt1).

- Secrets: HA token in `~/ha.env`, UniFi key in `~/unifi.env`. Never print them. Logins (ViCare etc.) are entered by the user in the HA UI.
- Access: REST/websocket with the token (`haws_std.py '<json>'`, stdlib only); SSH add-on `hassio@10.29.1.10` with the TPM key, writes need sudo.
- Scripts: `rooms.py` + `mkdash2.py` build dashboard "dashboard-haus" (live config may differ - diff before saving); `gen_ets.py` ETS -> entities; `mkauto.py` automations; `knxreset.py`; `shift*.py`. ETS exports come from the user via https://pc.wolke42.net/ets (parse with xknxproject in a venv).
- Rules: back up a dashboard/automation before changing it (scratchpad); statistics adjustments need explicit user OK each time; keep the motorised WC window (`cover.fenster_wc`) out of shutter automations.
- Remote: `git@github.com:oladarula/homeassistant.git` (private), Claude pushes with the TPM key.
- Other projects: infra (servers, Proxmox, network, mqtt1 VM) = `~/home-ansible`; ViCare PR = `~/src/ha-core`; fireplace sensor = `~/src/openknx-kamin`.
