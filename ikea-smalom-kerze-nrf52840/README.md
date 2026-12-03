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
| `secrets.example.yaml` | benötigte Secrets mit Platzhaltern |

## Hardware

- IKEA SMÅLOM Blockkerze LED, 9 cm (2× AA)
- Seeed Studio XIAO nRF52840
- NPN-Transistor BC547B
- Widerstände 47 Ω (LED-Vorwiderstand) und 2,2 kΩ (Basiswiderstand)
- optional: P-Kanal-MOSFET DMG2305UX (SOT-23) als Verpolschutz, siehe unten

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

In der Grundschaltung liegen die Batterien direkt an 3V3. Sind **beide**
Zellen verkehrt herum eingelegt, bekommt der XIAO rund −3 V ab und ist
vermutlich hinüber. Eine einzelne verdrehte Zelle ist harmlos, die Spannungen
heben sich dann auf und die Kerze bleibt einfach aus.

Eine Schottky-Diode in Reihe würde schützen, kostet aber 0,2–0,3 V. Bei
2× AA (3,0 V frisch, gegen Ende um 2 V) ist das ein spürbarer Teil der
Laufzeit. Besser ist ein P-Kanal-MOSFET in der Plusleitung, der im Betrieb
voll durchschaltet:

| MOSFET-Pin | Verbindung |
|---|---|
| **D** (Drain) | weißes Kabel (Batterie +) |
| **S** (Source) | XIAO **3V3** und 47 Ω → LED + (statt bisher direkt Batterie +) |
| **G** (Gate) | **GND** (schwarzes Kabel / Batterie −) |

So funktioniert es: Beim Einlegen leitet zuerst die interne Body-Diode,
danach liegt am Gate die volle negative Spannung und der MOSFET schaltet
verlustarm durch. Bei verkehrter Polung sperren Kanal und Body-Diode.

Warum der **DMG2305UX** (Diodes Inc.): Gate-Schwellspannung höchstens
−0,9 V und ein garantierter Durchlasswiderstand von max. 200 mΩ schon bei
−1,8 V Gate-Spannung. Er schaltet also auch bei fast leeren Batterien sicher
durch, der Spannungsverlust liegt bei den wenigen mA der Kerze im
Millivolt-Bereich. Gate-Source-Grenze ±8 V, Drain-Source −20 V – reichlich
Reserve. Andere P-MOSFETs gehen auch, wenn ihr Datenblatt R<sub>DS(on)</sub>
ausdrücklich bei −1,8 V (oder weniger) angibt; Typen, die nur bei −4,5 V
spezifiziert sind, passen hier nicht.

Der SOT-23 ist klein, lässt sich aber mit etwas Geduld fliegend verlöten.
Die Batteriespannungsanzeige misst hinter dem MOSFET und ändert sich dadurch
praktisch nicht. Die Schutzschaltung ist berechnet, aber noch nicht an der
Kerze aufgebaut und gemessen.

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
- Das Flackern steuern vier Stellschrauben oben im Effekt-Lambda:
  `TIEFE` (Stärke), `DIP_RATE` (Häufigkeit der Einbrüche), `DIP_AUF`
  (Tiefe der Einbrüche) und `WEICH` (0 = träge, 1 = hektisch).
  Schon kleine Werte bei `DIP_RATE` wirken deutlich, z. B. 0,04–0,12.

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
