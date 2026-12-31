# Tecalor THZ 403 SOL über die Home Assistant Connect AUX-2 auslesen und steuern

Meine Wärmepumpe **Tecalor THZ 403 SOL (Firmware 4.39)** hängt mit ihrer seriellen Serviceschnittstelle an einer **Home Assistant Connect AUX-2**. Home Assistant liest darüber Messwerte und Zustände aus und kann Einstellungen ändern, lokal und ohne ISG.

📺 Video: [Meine alte Wärmepumpe in Home Assistant – mit der 59-€-Box AUX-2](https://youtu.be/kJV82OODDFU)

```text
Wärmepumpe ──RS-232──> AUX-2 (ESPHome, uart_tcp) ──Netzwerk──> Home Assistant (LWZ/THZ-Integration)
```

Die eigentliche Arbeit macht die Integration [mochlast/lwz-thz](https://github.com/mochlast/lwz-thz). Hier steht nur, was dort fehlt: der Anschluss über die AUX-2 und die Liste der Entitäten, die meine Anlage tatsächlich liefert.

## Bitte zuerst lesen

- **Getestet ist nur meine Anlage.** Andere Modelle und Firmwarestände können anders belegt sein oder andere Werte liefern. Ob deine unterstützt wird, steht in der [Modellliste der Integration](https://github.com/mochlast/lwz-thz#supported-units). Firmware 2.x wird dort als nicht unterstützt geführt.
- **Nichts auf Verdacht anschließen.** Miss die Belegung an deinem Stecker nach. Vor Arbeiten am Gerät die Wärmepumpe spannungsfrei schalten. Im Gehäuse liegt Netzspannung an; wer sich dort nicht auskennt, lässt das eine Fachkraft machen.
- **RS-232 gehört nicht direkt an einen ESP32.** Die Pegel sind dafür zu hoch. Die AUX-2 hat passende RS-232-Anschlüsse, ein nackter ESP32 braucht einen Pegelwandler (z. B. MAX3232).
- **Geänderte Werte wirken direkt auf die Heizung.** Notiere dir die Ausgangswerte, bevor du etwas verstellst.
- Nachbau auf eigenes Risiko.

## Dateien

| Datei | Inhalt |
|---|---|
| `aux-2-waermepumpe.yaml` | ESPHome-Konfiguration für die AUX-2 |
| `secrets.example.yaml` | Vorlage für WLAN und API-Schlüssel |
| `images/` | Fotos vom Serviceanschluss und von der AUX-2 |

## Voraussetzungen

- Home Assistant Connect AUX-2
- Kabel vom dreipoligen Serviceanschluss (Mate-N-Lok) auf 3,5-mm-Klinke (TRS)
- Multimeter
- ESPHome **2026.12** oder neuer (verlangt das AUX-2-Paket)
- Home Assistant mit HACS und der Integration *Stiebel Eltron LWZ / Tecalor THZ* (bei mir v0.10.0)

## 1. Kabel und Belegung

<img src="images/serviceanschluss.jpg" alt="Weißer dreipoliger Mate-N-Lok-Stecker am Serviceanschluss der THZ 403 SOL, gelbe Ader oben, rote Adern in der Mitte und unten" width="450">

*Serviceanschluss meiner THZ 403 SOL: oben TX (gelb), Mitte RX (rot), unten GND (rot). Die Aderfarben gelten nur für mein Kabel. Zwei Adern sind gleichfarbig, deshalb unbedingt durchmessen.*

| Mate-N-Lok | Signal der Wärmepumpe | Lage an meinem Stecker | Klinke zur AUX-2 |
|---|---|---|---|
| Pin 1 | TX (sendet) | oben | Spitze oder Ring |
| Pin 2 | RX (empfängt) | Mitte | Spitze oder Ring |
| Pin 3 | GND | unten | Hülse |

Spitze und Ring dürfen vertauscht sein: An der Unterseite der AUX-2 gibt es für die RS-232-Ports einen Schalter, der TX und RX tauscht. **Masse muss dagegen auf der Hülse liegen.**

„Oben“ und „unten“ gelten nur für die Einbaulage bei mir. Verlass dich auch nicht auf die Führungsnase, sie ist ein Verpolschutz und markiert nicht Pin 1. So habe ich geprüft:

1. Die Aderfarben des Kabels mit dem Durchgangsprüfer den Kontakten der Klinke zuordnen.
2. Bei eingeschalteter Wärmepumpe Gleichspannung messen, schwarze Messspitze an GND.
3. TX hatte im Ruhezustand etwa **−8,5 V**, RX etwa 0 V.

Die Zuordnung deckt sich mit der [Beschreibung von Robert Penz](https://robert.penz.name/heat-pump-lwz/).

## 2. AUX-2 flashen

Ab Werk stellt die AUX-2 ihre seriellen Ports nicht als TCP-Port bereit. Die Integration braucht aber entweder einen USB-Port oder eine TCP-Verbindung (ser2net). Diese Aufgabe übernimmt die ESPHome-Komponente [`uart_tcp`](https://esphome.io/components/uart_tcp/).

1. `aux-2-waermepumpe.yaml` in den ESPHome Device Builder übernehmen und die Secrets eintragen.
2. `home_assistant_ip` auf die IPv4-Adresse deines Home Assistant setzen. Sie sollte fest vergeben sein.
3. **Beim ersten Mal per USB-C flashen.** Die Werksfirmware nimmt über das Netzwerk nur vom Hersteller signierte Updates an. Danach kannst du deine eigene Konfiguration auch über das Netzwerk aktualisieren.
4. Das Kabel in **RS-232 Port 1** stecken, nicht in die grüne Audiobuchse. Beide haben dasselbe Klinkenformat.

<img src="images/aux-2-rs232-port-1.jpg" alt="Anschlussseite der AUX-2 mit Klinkenstecker in RS-232 Port 1, rechts daneben Port 2, Grove Port und die grüne Audiobuchse" width="600">

*Das Kabel zur Wärmepumpe steckt in RS-232 Port 1.*

Beim Kompilieren warnt ESPHome, dass die NVS-Verschlüsselung beim ersten Start **dauerhaft einen Schlüssel in den Chip schreibt** (eFuse). Diese Einstellung stammt aus dem offiziellen AUX-2-Paket von Nabu Casa, nicht aus dieser Konfiguration.

Die Verbindung ist unverschlüsselt und ohne Anmeldung, `allowed_ips` filtert nur nach Adresse. Also nur im eigenen Netz verwenden und den Port nie ins Internet freigeben.

## 3. Integration einrichten

1. In HACS *Stiebel Eltron LWZ / Tecalor THZ* installieren und Home Assistant neu starten.
2. *Einstellungen → Geräte & Dienste → Integration hinzufügen* und die Netzwerkverbindung (ser2net) wählen.
3. Als Host die IP-Adresse der **AUX-2** eintragen, als Port `8899`.
4. Das Modell auswählen. Die Schnittstelle meldet nur die Firmware, nicht das Modell.
5. Einige Temperaturen mit der Anzeige an der Wärmepumpe vergleichen, bevor du etwas verstellst.

Es kann immer nur **ein** Programm verbunden sein. FHEM oder andere Leser vorher beenden.

## Wenn es nicht klappt

| Symptom | Ursache bzw. Prüfung |
|---|---|
| TCP steht, aber es kommt nur das eigene Echo zurück (`expected DLE, got 02`) | Bei mir lag Masse auf dem falschen Pin. Belegung nachmessen |
| TCP steht, aber die Wärmepumpe antwortet gar nicht | Belegung nachmessen, dann den TX/RX-Schalter an der AUX-2 umstellen |
| Belegung stimmt sicher, trotzdem keine Antwort | Baudrate prüfen. Meine Anlage läuft mit 115200 8N1, für Firmware 4.x wird anderswo auch 57600 genannt |
| `Name does not resolve` | Leerzeichen hinter der IP-Adresse im Hostfeld |
| Verbindung wird sofort geschlossen | `home_assistant_ip` stimmt nicht oder ein anderes Programm ist schon verbunden |
| Update über das Netzwerk wird abgelehnt | Noch die Werksfirmware, einmal per USB-C flashen |

Zur Fehlersuche hilft außerdem die Entität **„Wärmepumpe TCP verbunden“** aus der ESPHome-Konfiguration.

## Entitäten meiner THZ 403 SOL

Stand 31.12.2026 mit Integration v0.10.0: **69 Messwerte und Zustände** sowie **50 Bedienelemente**. Das sind die bei mir nutzbaren Entitäten. Weitere Parameter bringt die Integration standardmäßig deaktiviert mit.

### Messwerte (56)

**Verbrauch, Wärmemengen und Laufzeiten**

| Name | Einheit |
|---|---|
| Betriebsstunden Booster Heizen | h |
| Betriebsstunden Booster Warmwasser | h |
| Betriebsstunden Verdichter Heizen | h |
| Betriebsstunden Verdichter Warmwasser | h |
| Elektrische Leistung | kW |
| Heizstab Heizen gesamt | kWh |
| Heizstab Warmwasser gesamt | kWh |
| Stromverbrauch Heizen gesamt | kWh |
| Stromverbrauch Heizen heute | Wh |
| Stromverbrauch Warmwasser gesamt | kWh |
| Stromverbrauch Warmwasser heute | Wh |
| Thermische Leistung | kW |
| Wärmemenge Heizen gesamt | kWh |
| Wärmemenge Heizen heute | Wh |
| Wärmemenge Warmwasser gesamt | kWh |
| Wärmemenge Warmwasser heute | Wh |
| Wärmerückgewinnung gesamt | kWh |
| Wärmerückgewinnung heute | Wh |

**Lüftung**

| Name | Einheit |
|---|---|
| Abluft-Volumenstrom | m³/h |
| Abluftmenge Lüfterstufe 1 (p40) | m³/h |
| Abluftmenge Lüfterstufe 2 (p41) | m³/h |
| Abluftmenge Lüfterstufe 3 (p42) | m³/h |
| Abluftventilator Drehzahl | Hz (vor v0.10.1 fälschlich als „rpm“ angezeigt) |
| Abluftventilator Leistung | % |
| Zuluft-Volumenstrom | m³/h |
| Zuluftmenge Lüfterstufe 1 (p37) | m³/h |
| Zuluftmenge Lüfterstufe 2 (p38) | m³/h |
| Zuluftmenge Lüfterstufe 3 (p39) | m³/h |
| Zuluftventilator Drehzahl | Hz (vor v0.10.1 fälschlich als „rpm“ angezeigt) |
| Zuluftventilator Leistung | % |

**Temperaturen**

| Name | Einheit |
|---|---|
| Außentemperatur | °C |
| Außentemperatur (gefiltert) | °C |
| Heißgastemperatur | °C |
| Heizkreis-Isttemperatur | °C |
| Raum-Solltemperatur | °C |
| Raumtemperatur (Fernbedienung) | °C |
| Rücklauftemperatur | °C |
| Verdampfertemperatur | °C |
| Verflüssigertemperatur | °C |
| Vorlauf-Solltemperatur | °C |
| Vorlauftemperatur | °C |
| Warmwasser-Solltemperatur | °C |
| Warmwassertemperatur | °C |

**Kältekreis, Regelung und Diagnose**

| Name | Einheit |
|---|---|
| Anzahl Fehler | – |
| Betriebsart Saison | – |
| Geräteuhr | – |
| Heizintegral | K·min |
| Heizkreis-Modus | – |
| Hochdruck | bar |
| Hysterese-Stufe Ausschalten | – |
| Hysterese-Stufe Einschalten | – |
| Letzter Fehler | – |
| Niederdruck | bar |
| Uhr-Abweichung | min |
| Wärmeanforderung | – |
| Warmwasser-Modus | – |

### Zustände (13)

- Abtauung
- Booster Stufe 1
- EVU-Freigabe
- Fenster offen
- Filterwechsel
- Heizen
- Heizkreispumpe
- Service
- Heizstab-Versorgung (STB)
- Verdampfer-Vereisungsschutz
- Verdichter
- Warmwasserbereitung
- Warmwasserpumpe

### Bedienelemente (50)

**Zahlenwerte**

| Name | Bereich | Schritt |
|---|---|---|
| Heizkurve Fußpunkt (p14) | 0–20 K | 0.1 |
| Heizkurve Raumeinfluss (p15) | 0–100 % | 1 |
| Heizkurve Steilheit (p13) | 0–5 | 0.01 |
| Raum-Soll Nacht | 10–32 °C | 0.1 |
| Raum-Soll Nacht, Sommerbetrieb | 12–32 °C | 0.1 |
| Raum-Soll Tag | 10–32 °C | 0.1 |
| Raum-Soll Tag, Sommerbetrieb | 12–32 °C | 0.1 |
| Sonderlüftung Dauer Stufe 0 | 0–1000 min | 5 |
| Sonderlüftung Dauer Stufe 1 | 0–1000 min | 5 |
| Sonderlüftung Dauer Stufe 2 | 0–1000 min | 5 |
| Sonderlüftung Dauer Stufe 3 | 0–1000 min | 5 |
| Warmwasser-Soll Nacht | 10–65 °C | 0.1 |
| Warmwasser-Soll Tag | 10–65 °C | 0.1 |

Der Bereich ist das, was die Integration anbietet. Die Wärmepumpe kann engere Grenzen haben und Werte ablehnen.

**Auswahlfelder**

| Name | Optionen (interne Werte) |
|---|---|
| Betriebsart | `automatic`, `day`, `setback`, `dhw`, `standby`, `manual`, `emergency` |
| Lüfterstufe Bereitschaft | `stage_0`, `stage_1`, `stage_2`, `stage_3` |
| Lüfterstufe Nacht | `stage_0`, `stage_1`, `stage_2`, `stage_3` |
| Lüfterstufe Tag | `stage_0`, `stage_1`, `stage_2`, `stage_3` |
| Passivkühlung (p75) | `off`, `exhaust_air`, `supply_air` |
| Sonderlüftung starten | `stage_0`, `stage_1`, `stage_2`, `stage_3` |

**Weitere**

- Thermostat für den Heizkreis (`climate`) und Warmwasser (`water_heater`)
- Schaltfläche „Uhr mit HA synchronisieren“
- Schalter „Warmwasser ECO (p89)“
- Zeitprogramme: je drei für Heizung, Warmwasser und Lüftung, jeweils mit Schalter, Start- und Endzeit

## Quellen und Dank

- [mochlast/lwz-thz](https://github.com/mochlast/lwz-thz): die verwendete Integration (GPL-2.0)
- [Robert Penz](https://robert.penz.name/heat-pump-lwz/): Belegung und Protokollanalyse
- [FHEM-Wiki: Tecalor THZ Wärmepumpe](https://wiki.fhem.de/wiki/Tecalor_THZ_W%C3%A4rmepumpe)
- [ESPHome: UART TCP](https://esphome.io/components/uart_tcp/)
- [Nabu Casa: ESPHome-Paket der AUX-2](https://github.com/NabuCasa/aux-2)

Dieses Projekt steht in keiner Verbindung zu Stiebel Eltron, Tecalor oder Nabu Casa.
