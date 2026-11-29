# floor -> room -> entities (shared by the helper and dashboard scripts)
L, C, H, X = "light.", "cover.", "climate.", ""
FLOORS = {
 "og": ("Obergeschoss", "mdi:home-floor-2", [
   ("Flur", ["light.licht_og_flur", "light.licht_og_flur_wand", "switch.shelly_akzentleuchte_flur", "climate.heizung_og_flur", "sensor.soll_aktiv_og_flur", "sensor.stellwert_og_flur"]),
   ("Eltern", ["light.licht_og_eltern", "cover.rollladen_eltern", "cover.rollladen_eltern_1", "cover.rollladen_eltern_2", "cover.rollladen_eltern_3", "cover.rollladen_eltern_4", "climate.heizung_og_eltern", "sensor.soll_aktiv_og_eltern", "sensor.stellwert_og_eltern"]),
   ("Ankleide", ["light.licht_og_ankleide", "cover.rollladen_ankleide", "sensor.stellwert_og_ankleide"]),
   ("Elternbad", ["light.licht_og_eltern_bad_decke", "light.licht_og_eltern_bad_spiegel", "cover.rollladen_bad_eltern", "cover.rollladen_bad_eltern_1", "cover.rollladen_bad_eltern_2", "climate.heizung_og_elternbad", "sensor.soll_aktiv_og_elternbad", "sensor.stellwert_og_elternbad", "sensor.luftfeuchtigkeit_og_elternbad", "switch.tasmota_innen_01_tasmota"]),
   ("Ruben", ["light.licht_og_ruben", "cover.rollladen_ruben", "cover.rollladen_ruben_1", "cover.rollladen_ruben_2", "climate.heizung_og_ruben", "sensor.soll_aktiv_og_ruben", "sensor.stellwert_og_ruben"]),
   ("Evelyn", ["light.licht_og_evelyn", "cover.rollladen_evelyn", "cover.rollladen_evelyn_1", "cover.rollladen_evelyn_2", "climate.heizung_og_evelyn", "sensor.soll_aktiv_og_evelyn", "sensor.stellwert_og_evelyn"]),
   ("Kinderbad", ["light.licht_og_kinder_bad_decke", "light.licht_og_kinder_bad_spiegel", "cover.rollladen_bad_kinder", "climate.heizung_og_kinderbad", "sensor.soll_aktiv_og_kinderbad", "sensor.stellwert_og_kinderbad"]),
 ]),
 "eg": ("Erdgeschoss", "mdi:home-floor-1", [
   ("Eingang", ["light.licht_eg_eingang", "climate.heizung_eg_eingang", "sensor.soll_aktiv_eg_eingang", "sensor.stellwert_eg_eingang"]),
   ("WC", ["light.licht_eg_wc_decke", "light.licht_eg_wc_spiegel", "cover.rollladen_wc", "cover.fenster_wc", "climate.heizung_eg_wc", "sensor.soll_aktiv_eg_wc", "sensor.stellwert_eg_bad"]),
   ("Küche", ["light.licht_eg_kuche_decke", "cover.rollladen_kuche", "cover.rollladen_kuche_1", "cover.rollladen_kuche_2", "cover.rollladen_kuche_3", "climate.heizung_eg_kuche", "sensor.soll_aktiv_eg_kuche", "sensor.stellwert_eg_kuche"]),
   ("Essen", ["light.licht_eg_essen_tisch", "light.licht_eg_essen_flur", "climate.heizung_eg_essen", "sensor.soll_aktiv_eg_essen", "sensor.stellwert_eg_essen", "sensor.zhb_a4c138ff640003aa_temperature", "sensor.zhb_a4c138ff640003aa_humidity"]),
   ("Wohnen", ["light.licht_eg_wohnzimmer_sitzen", "light.licht_eg_wohnzimmer_couch", "climate.heizung_eg_wohnen", "sensor.soll_aktiv_eg_wohnen", "sensor.stellwert_eg_wohnen",
               "cover.rollladen_wohnzimmer", "cover.rollladen_wohnzimmer_schiebe_s", "cover.rollladen_wohnzimmer_schiebe_w", "cover.rollladen_wohnzimmer_fest_s",
               "cover.rollladen_wohnzimmer_fest_w", "cover.rollladen_wohnzimmer_fest_sitz", "cover.rollladen_wohnzimmer_tur_garage"]),
 ]),
 "ug": ("Untergeschoss", "mdi:home-floor-negative-1", [
   ("Flur", ["light.licht_ug_flur", "sensor.stellwert_ug_flur"]),
   ("Keller", ["light.licht_ug_wirtschaftsraum", "climate.heizung_ug_keller", "sensor.soll_aktiv_ug_keller", "sensor.stellwert_ug_keller"]),
   ("Technikraum", ["light.licht_ug_technikraum", "sensor.temperatur_ug_technikraum", "sensor.temperatur_ug_technik_wwtank_ein", "sensor.temperatur_ug_technik_wwtank_aus",
                    "sensor.temperatur_ug_technik_wwtank_solar_ein", "sensor.temperatur_ug_technik_fbh_ein", "sensor.temperatur_ug_technik_fbh_aus"]),
   ("Einlieger", ["light.licht_ug_einlieger_flur", "light.licht_ug_einlieger_essen", "light.licht_ug_einlieger_fenster", "light.licht_ug_einlieger_schrank", "light.licht_ug_einlieger_wohnen_decke", "light.licht_ug_einlieger_kuche",
                  "cover.rollladen_einlieger", "cover.rollladen_einlieger_1", "cover.rollladen_einlieger_2", "cover.rollladen_einlieger_3", "climate.ug_einlieger_wohnen", "sensor.soll_aktiv_ug_einlieger_wohnen", "sensor.stellwert_ug_wohnen"]),
   ("Bad", ["light.licht_ug_einlieger_bad_decke", "light.licht_ug_einlieger_bad_spiegel", "climate.heizung_ug_bad", "sensor.soll_aktiv_ug_bad", "sensor.stellwert_ug_bad"]),
 ]),
 "aussen": ("Außen", "mdi:home-outline", [
   ("Licht", ["light.licht_aussen_hauseingang", "light.licht_aussen_terasse", "light.licht_aussen_treppe_terasse", "light.licht_aussen_treppe_garage",
              "light.licht_aussen_garage_seite", "light.licht_aussen_garage_hinten", "switch.steckdosen_aussen_eg", "switch.steckdosen_aussen_og"]),
   ("Garage", ["light.licht_garage_innen", "cover.garagentor", "binary_sensor.garage_offen", "binary_sensor.garage_geschlossen", "switch.garagentor_auf", "switch.garagentor_zu", "button.garagentor_stop", "binary_sensor.zhb_7cc6b6fffe34ebf7_occupancy", "sensor.zhb_a4c1381c4f94bda3_temperature", "sensor.zhb_a4c1381c4f94bda3_humidity"]),
 ]),
}
def lights(fk): return [e for _, es in FLOORS[fk][2] for e in es if e.startswith("light.") or e == "switch.shelly_akzentleuchte_flur"]
