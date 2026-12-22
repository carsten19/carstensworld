# Seeed Studio reTerminal Sticky als Home-Assistant-Fernbedienung (Grundgerüst)

ESPHome-Grundgerüst für den **Seeed Studio reTerminal Sticky** (E-Paper mit Touch, ESP32-S3) als akkubetriebene Fernbedienung für Home Assistant – mit einem Beispiel-Button, der ein Licht schaltet und dessen Zustand anzeigt.

📺 Video: [Universal-Fernbedienung oder Touch-Display? Sofabaton X1S vs. Seeed Sticky mit Home Assistant](https://youtu.be/FPMGMKTFDNI)

Das ist bewusst **nicht** meine komplette Konfiguration aus dem Video, sondern das Gerüst, auf dem sie aufbaut. Weitere Buttons ergänzt du nach dem Muster des Beispiel-Buttons.

## Was drin ist

- **Oberfläche mit LVGL** auf dem E-Paper (800 × 480), Touch über GT911 (Achsen für Querformat korrigiert)
- **Beispiel-Button:** schaltet ein Licht per `light.toggle`; Symbol und kräftiger Rahmen zeigen den echten Zustand aus Home Assistant
- **Rückmeldung beim Drücken:** Button wird kurz invertiert (mindestens bis zum nächsten gerenderten Bild + 1,5 s) und der Summer piept
- **Hardwaretasten:** Hoch, Runter, OK als Entitäten; OK kurz löst im Beispiel dieselbe Aktion aus wie der Button
- **Akku:** Ladezustand und Spannung direkt aus dem Akku-Chip BQ27220, Akkuanzeige oben rechts, Lade-Sensor
- **Deep Sleep:** nach 90 s ohne Bedienung zeigt das Display „Zzz Schlaf“ (bleibt stromlos stehen) und das Gerät schläft
- **Aufwecken** per Hardwaretaste oder **Bewegung** (Beschleunigungssensor LSM6DS3TR-C); ein Fehlalarm vom Akku-Chip auf derselben Leitung wird erkannt und das Gerät schläft sofort weiter
- **Startschutz:** 2 s nach dem Aufwachen werden keine Befehle ausgelöst, damit der Weck-Tastendruck nichts schaltet
- Schalter **„Wach bleiben für Wartung“** für OTA-Updates, Sensor **Weckgrund**

Nicht enthalten (bewusst weggelassen): Assist/Mikrofon, Musiksteuerung, Temperatursensor, RTC.

## Dateien

| Datei | Inhalt |
|---|---|
| `sticky-remote.yaml` | ESPHome-Konfiguration |
| `secrets.example.yaml` | Vorlage für WLAN und API-Schlüssel |

## Voraussetzungen

- Seeed Studio reTerminal Sticky
- ESPHome **2026.12** oder neuer (getestet mit 2026.12.1; nutzt das Displaymodell `seeed-reterminal-sticky` der Komponente `epaper_spi`)
- Home Assistant mit ESPHome-Integration

## Installation

1. `secrets.example.yaml` als `secrets.yaml` neben die Konfiguration (bzw. in die Secrets des Device Builders) kopieren und Werte eintragen.
2. In `sticky-remote.yaml` unter `substitutions` anpassen:
   - `light_entity`: deine Licht-Entität, z. B. `light.wohnzimmer`
   - `light_label`: Beschriftung des Buttons
   - optional `name`, `friendly_name`, `sleep_after`
3. Erstes Flashen per USB.
4. In Home Assistant beim ESPHome-Gerät unter **Konfigurieren** die Option **„Gerät darf Home-Assistant-Aktionen ausführen“** aktivieren – sonst kommt der Lichtbefehl nicht an.

## Weitere Buttons ergänzen

Für jeden neuen Button drei Stellen:

1. **LVGL:** Block `btn_light` kopieren, neue `id` (Button und Symbol), Position (`x`/`y`) und `key`-Nummer im `on_press` vergeben.
2. **Zustand (optional):** einen `homeassistant`-Binärsensor wie `light_state` anlegen und im Skript `light_ui` Symbol/Rahmen des neuen Buttons aktualisieren.
3. **Aktion:** im Skript `remote_action` einen weiteren `if`-Zweig mit `key == <Nummer>` und der gewünschten `homeassistant.action` ergänzen (z. B. `media_player.media_play_pause`, `scene.turn_on`, `script.turn_on`). Im Skript `press_feedback` den neuen Button wie `btn_light` mit `checked` setzen und zurücksetzen.

## Hinweise

- **OTA-Update:** Gerät aufwecken, warten bis es verbunden ist, Schalter „Wach bleiben für Wartung“ einschalten, flashen, Schalter wieder ausschalten.
- Nach dem Aufwachen dauert es ein paar Sekunden, bis WLAN und Home Assistant verbunden sind. Ein Druck davor zeigt „Nicht verbunden – bitte erneut drücken“.
- E-Paper ist langsam: Mehrere schnelle Eingaben können auf dem Display zusammengefasst erscheinen.
- Die Warnungen zu Strapping-Pins (GPIO0/3/45/46) beim Kompilieren sind normal – das ist die Pinbelegung von Seeed.
- Die Bewegungsschwelle steht im Skript `inactivity` (`WAKE_UP_THS`, Standard ~156 mg). Höher = unempfindlicher.

## Quellen

- Seeed Pinbelegung: https://github.com/Seeed-Projects/sticky-esp-idf-peripherals/blob/main/main/pin_config.h
- Seeed ESPHome-Dokumentation: https://www.seeedstudio.com/sticky/docs/en/playground-docs/esphome/
