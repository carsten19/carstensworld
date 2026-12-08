# IKEA SMÅLOM smart machen (XIAO nRF52840, ESPHome)

Die batteriebetriebene LED-Blockkerze SMÅLOM von IKEA (9 cm) wird mit einem
Seeed Studio XIAO nRF52840 zum smarten Licht in Home Assistant: an/aus,
Helligkeit, einstellbares Kerzenflackern und Anzeige der Batteriespannung.
Die Originalplatine fliegt raus, alles ist fliegend verdrahtet.

## Video

[Carsten's World auf YouTube](https://www.youtube.com/@carstensworld) – Link folgt mit der Veröffentlichung.
Grundlagen zu Chip, Software und Thread:
[Smartes Adventslicht selbst bauen](https://www.youtube.com/watch?v=N8XAjKxaSRA).

## Dateien

| Datei | Inhalt |
|---|---|
| `smalom-kerze-thread.yaml` | ESPHome-Konfiguration mit OpenThread, erscheint in HA als Licht |
| `smalom-kerze-zigbee.yaml` | Beispielkonfiguration für Zigbee (ZHA oder Zigbee2MQTT ≥ 2.8.0) |
| `smalom-akku-schaetzung.yaml` | HA-Package: Akku-Füllstand über den Verbrauch schätzen (für Lithium-Zellen mit konstanter Spannung) |
| `secrets.example.yaml` | benötigte Secrets mit Platzhaltern |

## Hardware

- IKEA SMÅLOM Blockkerze LED, 9 cm (2× AA)
- Seeed Studio XIAO nRF52840
- NPN-Transistor BC547B
- Widerstände 47 Ω (LED-Vorwiderstand) und 2,2 kΩ (Basiswiderstand)
- optional: Schottky-Diode 1N5817 als Verpolschutz, siehe unten

## Verdrahtung

| Von | Nach |
|---|---|
| XIAO **3V3** | weißes Kabel (Batterie +) **und** 47 Ω → braunes Kabel (LED +) |
| blaues Kabel (LED −) | BC547B **C** |
| BC547B **E** | schwarzes Kabel (Batterie −) **und** XIAO **GND** |
| XIAO **D1** | 2,2 kΩ → BC547B **B** |

BC547B mit der flachen Seite nach vorn: Beine C – B – E von links nach rechts.
Pinbelegung des eigenen Exemplars mit dem Datenblatt vergleichen.

> **Wichtig:** Batterie-Plus an **3V3**, nicht an die BAT-Pads.
> Niemals USB und Batterien gleichzeitig anschließen.

### Verpolschutz (optional)

Die Schaltung ist **nicht gegen Verpolung geschützt**. Die Batterien liegen
direkt an 3V3. Sind **beide** Zellen verkehrt herum eingelegt, bekommt der
XIAO rund −3 V ab und ist vermutlich hinüber. Eine einzelne verdrehte Zelle
ist harmlos, die Kerze bleibt dann einfach aus.

Wer sich absichern will, setzt eine Schottky-Diode (z. B. 1N5817) in die
Plusleitung: Anode an das weiße Kabel (Batterie +), Kathode (Ring) an XIAO
**3V3** und den 47-Ω-Widerstand. Die Diode kostet dabei einige Zehntel Volt.
Die Kerze wird mit sinkender Batteriespannung deshalb früher dunkel, die
Laufzeit wird kürzer.

## Installation

1. Im ESPHome Device Builder ein neues Gerät anlegen und den Inhalt der
   gewünschten YAML einfügen.
2. `secrets.example.yaml` als Vorlage nehmen und die Werte in deiner
   `secrets.yaml` eintragen (Thread: `api_encryption_key`, `openthread_tlv`).
3. XIAO **ohne Batterien** per USB anschließen, den Reset-Knopf zweimal kurz
   drücken und direkt aus dem Device Builder flashen.
4. USB abziehen, verdrahten, Batterien einlegen. Die Thread-Variante taucht
   danach in Home Assistant auf.

## Anpassen

- `max_power: 70%` begrenzt die maximale Helligkeit (und damit den Strom).
- Das Flackern lässt sich in Home Assistant auf der Geräteseite unter
  „Konfiguration“ einstellen, ohne neu zu flashen. Die Werte bleiben nach
  einem Neustart erhalten:

  | Regler | Wirkung | Standard |
  |---|---|---|
  | Flackerstärke | Schwankung um den Grundpegel | 40 % |
  | Windstöße | Häufigkeit kurzer Einbrüche, schon 4–12 % wirken deutlich | 6 % |
  | Tiefe der Einbrüche | wie stark die Flamme dabei absackt | 50 % |
  | Unruhe | niedrig = träge, hoch = hektisch | 20 % |

  Dazu gibt es die Auswahl **Flackerprofil** mit den Voreinstellungen
  „Ruhig“, „Normal“ und „Zugluft“. Sie setzt die vier Regler, die man danach
  weiter anpassen kann. Weil die Kerze zum Stromsparen schläft, wirkt eine
  Änderung mit bis zu einer Sekunde Verzögerung. Die Zigbee-Variante hat die
  vier Regler, aber keine Profilauswahl.

## Akku-Füllstand bei Lithium-Akkus (USB-C)

Die Batteriespannung taugt nur bei normalen Alkaline-Batterien als
Füllstandsanzeige. 1,5-V-Lithium-Akkus halten die Spannung konstant und
schalten am Ende schlagartig ab. Für sie schätzt das Package
`smalom-akku-schaetzung.yaml` den Füllstand über den Verbrauch:

- Aus Licht an/aus und Helligkeit berechnet HA den aktuellen Strom
  (Messwerte siehe unten) und summiert ihn zu verbrauchten mAh.
- **Akkukapazität** als Eingabefeld, daraus der Sensor **Akku** in %.
- Nach dem Wechsel den Knopf **Batterien gewechselt** drücken.
- **Lernfunktion:** Ist die eingeschaltete Kerze 30 Minuten lang nicht
  erreichbar und schon mindestens die Hälfte der Kapazität verbraucht, gilt
  der Akku als leer. Die bis dahin gezählten mAh werden zur neuen Kapazität.
  Nach einem vollen Zyklus passt die Schätzung zu den eigenen Akkus.

Einbinden: `homeassistant: packages: !include_dir_named packages` in der
`configuration.yaml`, Datei nach `config/packages/` kopieren, HA neu starten.
Heißt das Licht nicht `light.smalom_kerze_kerze`, die Entity-ID in der Datei
ersetzen. Der Strom steigt nicht exakt linear mit der Helligkeit, rechne mit
etwa ±20 %. Für „bald wechseln“ reicht das.

### Anzeige im Dashboard

Die Werte aus dem Package erscheinen **nicht auf der Geräteseite** der Kerze:
Helfer und Template-Sensoren aus YAML lassen sich keinem Gerät zuordnen. Zu
finden sind sie unter *Einstellungen → Entitäten* (Suche „SMÅLOM Kerze“).
Die beiden Automationen lassen sich nicht im Automationseditor bearbeiten,
da sie aus dem Package stammen. Änderungen direkt in der Datei vornehmen.

Zur Bedienung eine Karte ins Dashboard einfügen (*Karte hinzufügen →
Manuell*):

```yaml
type: entities
title: SMÅLOM Kerze Akku
entities:
  - entity: sensor.smalom_kerze_akku
    name: Akku
  - entity: sensor.smalom_kerze_akku_verbraucht
    name: Verbraucht
  - entity: input_number.smalom_kerze_akku_kapazitaet
    name: Kapazität
  - entity: input_button.smalom_kerze_batterien_gewechselt
    name: Batterien gewechselt
  - entity: sensor.smalom_kerze_strom_geschatzt
    name: Strom (geschätzt)
```

## Zigbee-Variante

ESPHome überträgt über Zigbee keine Lichter. Die Kerze erscheint deshalb als
**Schalter „Kerze“**, **Zahl „Helligkeit“** (10–100 %) und
**Batteriespannung**. Sie läuft als Sleepy End Device und reagiert mit einigen
Sekunden Verzögerung. Nach jeder Änderung der YAML das Gerät neu anlernen
(bei Zigbee2MQTT auch neu interviewen). Kompiliert, aber nicht an echter
Hardware getestet.

## Messwerte (PPK2, 3,0 V)

| Zustand | Strom |
|---|---|
| Original-Elektronik, an | 15,1 mA |
| Diese Kerze, an (Flackern) | 3,37 mA |
| Diese Kerze, Standby | 29 µA |

Mit der IKEA-Angabe von 140 h für das Original ergibt das hochgerechnet rund
620 h. Bei sinkender Batteriespannung wird die Kerze langsam dunkler.

## Getestet

ESPHome Device Builder 2026.10 kompiliert (Thread und Zigbee),
Thread-Variante an der eigenen Kerze im Betrieb.
Flacker-Regler und Profile an der eigenen Kerze (Thread), Zigbee nur kompiliert.
Akku-Package in HA eingebunden, Langzeittest mit Lithium-Akkus läuft.
