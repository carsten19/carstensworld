# Küchen-Dashboard (Waveshare 7" + ESPHome + LVGL)

ESPHome-Konfiguration für mein Küchen-Dashboard auf dem Waveshare ESP32-S3-Touch-LCD-7 (800 × 480). Angezeigt werden Uhrzeit mit Sekunden, Innen- und Außentemperatur, Sonnenauf-/-untergang, der nächste Kalendertermin oder die laufende Musik, bis zu zwei Timer der Home Assistant Voice PE und der nächste Müll-Abholtermin.

## Video

- YouTube: Voice-PE-Timer auf Dashboard und ESPHome-Display (Video 47, Link folgt nach Veröffentlichung)
- Müll-Kachel: [Müllabfuhr aufs ESPHome-Display: So kommt jede Info aus Home Assistant drauf](https://youtu.be/0Ee2ARnkhgE)
- Vorgängervideo zum Dashboard: https://youtu.be/v1UE3SAf5vI

## Hardware

- Waveshare ESP32-S3-Touch-LCD-7 (800 × 480): https://link.amazon/B0i6uTKOs *(Affiliate-Link)*
- Gehäuse: https://makerworld.com/de/models/1858825-waveshare-esp32-s3-lcd-touch-7-case#profileId-1987829
- Optional: Home Assistant Voice Preview Edition für die Timer

## Dateien

- `kuechen-dashboard.yaml` – komplette ESPHome-Konfiguration
- `home-assistant/kuechen-timer-package.yaml` – Helfer und Automationen für die Timer (Package)
- `home-assistant/timer-liste-karte.yaml` – Timer-Liste-Karte fürs normale HA-Dashboard
- `images/` – Hintergrundbild und Boot-Logo (werden beim Kompilieren direkt aus diesem Repo geladen)

## Installation

1. ESPHome Device Builder öffnen → **New Device** → **Import from File** bzw. neues Gerät anlegen und den Inhalt von `kuechen-dashboard.yaml` hineinkopieren.
2. In deiner `secrets.yaml` müssen `wifi_ssid` und `wifi_password` stehen (im ESPHome Device Builder ist das Standard).
3. Den Block `substitutions` ganz oben anpassen (siehe unten).
4. Kompilieren und beim ersten Mal per USB flashen, danach per OTA.
5. Das Gerät in Home Assistant über die ESPHome-Integration hinzufügen.

Die Konfiguration wurde mit ESPHome 2026.12.1 validiert (`esphome config`).

## Was du anpassen musst

Alles steht im Block `substitutions` am Anfang der YAML:

| Substitution | Bedeutung |
|---|---|
| `name`, `friendly_name` | Gerätename in ESPHome/Home Assistant |
| `latitude`, `longitude` | Dein Standort für Sonnenauf-/-untergang (Dezimalgrad) |
| `timezone` | Zeitzone, z. B. `Europe/Berlin` |
| `entity_temp_indoor` | Sensor für die Innentemperatur |
| `entity_temp_outdoor` | Sensor für die Außentemperatur |
| `entity_timer_json` | `input_text`-Helfer mit den Timern als JSON, siehe „Voice-PE-Timer“ unten |
| `entity_media_player` | Media Player in der Küche (Titel, Interpret und Cover werden angezeigt) |
| `entity_calendar` | Template-Sensor mit dem Attribut `next_event` |
| `entity_date` | Template-Sensor mit dem Datum als Text |
| `entity_tts_timer` | Timer-Helfer, der während TTS-Ansagen läuft |
| `entity_trash` | Text-Sensor mit dem nächsten Abholtermin |

Optional: `wallpaper_url` und `boot_logo_url`, wenn du eigene Bilder verwenden willst (URL oder lokaler Pfad).

Weitere optionale Punkte in der YAML:
- `api:` – Verschlüsselung ist auskommentiert. Empfohlen: Schlüssel erzeugen und als `api_encryption_key` in `secrets.yaml` eintragen.
- `bluetooth_proxy:` – kann entfernt werden, wenn du keinen Bluetooth-Proxy brauchst.
- Anti-Burn-in läuft nachts zwischen 1 und 5 Uhr jeweils 15 Minuten (`time:` → `on_time`).

## Benötigte Helfer in Home Assistant

### Voice-PE-Timer (ab Home Assistant 2026.12)
Seit Home Assistant 2026.12 hat jede Voice PE eine eigene **Timer-Liste** (`timer_list.…`). Eine angepasste Voice-PE-Firmware wie im früheren Video ([`dashboard-timer/`](../dashboard-timer/)) ist dafür nicht mehr nötig.

**Nur Dashboard (Browser/App):** Die eingebaute Timer-Liste-Karte reicht, siehe `home-assistant/timer-liste-karte.yaml`.

**ESPHome-Display:** Der Weg hat vier Bausteine:

1. **Timer erstellen** – per Sprache an der Voice PE oder über die Timer-Liste-Karte.
2. **Automation** – reagiert auf die sechs Timer-Ereignisse (`created`, `paused`, `unpaused`, `time_changed`, `finished`, `cancelled`) und schreibt alle Timer als JSON in einen Text-Helfer. Alle 5 Minuten räumt sie abgelaufene Einträge weg.
3. **`input_text`-Helfer** – hält das JSON, z. B. `{"timers": [{"es": 1797868030, "i": "01MA…", "n": "Timer", "r": null, "s": "active"}]}`. `es` ist die Endzeit als Unix-Zeitstempel.
4. **ESPHome-Display** – liest den Helfer, sortiert die aktiven Timer nach Endzeit und rechnet jede Sekunde selbst `Restzeit = es − jetzt`. Zwischendurch sind keine Updates aus Home Assistant nötig. Der Timer, der zuerst abläuft, steht unten.

Einrichtung:
1. `home-assistant/kuechen-timer-package.yaml` als Package einbinden (Anleitung im Dateikopf) und die Entitäten `timer_list.kueche_voice_pe_timer` und `switch.kueche_voice_pe_timer_ringing` per Suchen & Ersetzen auf deine Voice PE ändern. Die IDs findest du unter Einstellungen → Geräte → deine Voice PE.
2. In der Dashboard-YAML `entity_timer_json` auf den Helfer setzen (Standard `input_text.kuechen_timer_json`).

Grenzen:
- Ein `input_text` fasst 255 Zeichen, das reicht für **zwei Timer** (je ~95 Zeichen). Ein dritter Timer wird nicht gespiegelt.
- Pausierte Timer werden auf dem Display nicht angezeigt.
- Timer liegen in Home Assistant nur im Arbeitsspeicher: Nach einem HA-Neustart oder dem Neuladen der ESPHome-Integration sind sie weg.

**Alarm automatisch beenden:** Die zweite Automation im Package schaltet den Alarm nach 5 Sekunden ab. Sie braucht den Schalter **„Timer ringing“**, den es ab Voice-PE-Firmware 26.12.0 gibt (Stand Dezember 2026 nur im Beta-Kanal: Gerät → Schalter „Beta firmware“ einschalten, dann das Update einspielen). Ohne diesen Schalter einfach die zweite Automation löschen.

### Müll-Abholtermin
Der Text muss mit „Heute“ oder „Morgen“ beginnen, damit die Kachel rot bzw. hell eingefärbt wird. Zwei Wege:

**Weg 1 – Kalender (so wie im Video):** Die Abfuhrtermine deiner Gemeinde als Kalenderdatei (ICS) in einen eigenen Kalender importieren, z. B. einen Google-Kalender „Trash“, und in Home Assistant einbinden. Ein Template-Sensor macht daraus einen kurzen Text:

```yaml
template:
  - sensor:
      - name: Müll nächste Abholung
        state: >-
          {% set start = as_datetime(state_attr('calendar.trash', 'start_time')) %}
          {% set text = state_attr('calendar.trash', 'message') %}
          {% if start is none %}Keine Termine{% else %}
          {% set tage = (start.date() - now().date()).days %}
          {% if tage == 0 %}Heute{% elif tage == 1 %}Morgen{% else %}{{ start.strftime('%d.%m.') }}{% endif %} {{ text }}
          {% endif %}
```

Sind die Termintitel sehr lang, kannst du `text` hier kürzen, z. B. mit `text | replace('Abfuhr ', '')`.

**Weg 2 – HACS-Integration [Waste Collection Schedule](https://github.com/mampfes/hacs_waste_collection_schedule):** unterstützt viele deutsche Entsorger direkt:

```yaml
sensor:
  - platform: waste_collection_schedule
    name: Müll nächste Abholung
    value_template: >-
      {% if value.daysTo == 0 %}Heute{% elif value.daysTo == 1 %}Morgen{% else %}In {{ value.daysTo }} Tagen{% endif %}
      {{ value.types | join(", ") }}
```

### Nächster Kalendertermin
Trigger-basierter Template-Sensor (Kalender-Entität anpassen):

```yaml
template:
  - trigger:
      - trigger: time_pattern
        minutes: /5
      - trigger: homeassistant
        event: start
    action:
      - action: calendar.get_events
        target:
          entity_id: calendar.familie
        data:
          duration:
            hours: 48
        response_variable: kalender
    sensor:
      - name: Dashboard Calendar Events
        state: "{{ kalender['calendar.familie'].events | count }}"
        attributes:
          next_event: >-
            {% set e = kalender['calendar.familie'].events | first %}
            {% if e %}{{ as_datetime(e.start).strftime('%H:%M') }} - {{ as_datetime(e.end).strftime('%H:%M') }}: {{ e.summary }}{% endif %}
```

### Datum als Text

```yaml
template:
  - sensor:
      - name: Datum
        state: >-
          {% set tage = ['Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag','Sonntag'] %}
          {% set monate = ['Januar','Februar','März','April','Mai','Juni','Juli','August','September','Oktober','November','Dezember'] %}
          {{ tage[now().weekday()] }}, {{ now().day }}. {{ monate[now().month - 1] }}
```

### TTS-Sperre (optional)
Ein Timer-Helfer (z. B. `timer.tts_active`, Dauer 5 s), den deine TTS-Automation vor jeder Ansage startet. Solange er läuft, zeigt das Dashboard statt der Ansage weiter den Kalender an und schaltet erst wieder auf die Musik um, wenn die Wiedergabe beendet ist. Ohne diesen Helfer die Substitution auf eine beliebige, nie aktive Timer-Entität setzen.

## Hinweise

- Die Material-Design-Icons und die Roboto-Schrift werden beim Kompilieren automatisch heruntergeladen.
- Der Touchscreen weckt das Display wieder auf, wenn die Hintergrundbeleuchtung aus ist.
