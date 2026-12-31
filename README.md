# Home Assistant und ESPHome Configs

Home Assistant und ESPHome Konfigurationen für meine Smart Home Projekte aus dem YouTube Kanal **Carsten's World**.

## 📁 Projekte

### Lokale Spracherkennung: getunter Wyoming-Server für den Mac
- **Hardware:** Mac mit Apple Silicon + Home Assistant (z. B. mit Voice PE)
- **Video:** folgt
- **Files:** [`wyoming-mlx-qwen-stt/`](wyoming-mlx-qwen-stt/)
- **Beschreibung:** Wyoming-STT-Server, der Qwen3-ASR 1.7B über Apples MLX auf dem Grafikchip ausführt. Im Test 82 % richtig erkannte Sprachbefehle bei 0,15 s Wartezeit (Standard-Wyoming-Server: 61 %, 0,39 s). Mit Autostart per launchd.

### Wärmepumpe Tecalor THZ 403 SOL über die AUX-2
- **Hardware:** Home Assistant Connect AUX-2 + Kabel Mate-N-Lok auf 3,5-mm-Klinke
- **Video:** https://youtu.be/kJV82OODDFU
- **Files:** [`tecalor-thz-aux-2/`](tecalor-thz-aux-2/)
- **ESPHome:** ab 2026.12, mit 2026.12.1 validiert
- **Beschreibung:** Wärmepumpe lokal über die serielle Serviceschnittstelle (RS-232) in Home Assistant auslesen und steuern. Mit Steckerbelegung, ESPHome-Konfiguration, Fehlersuche und Liste aller Messwerte und Bedienelemente.

### BLE-Helligkeitssensor mit XIAO nRF52840
- **Hardware:** Seeed Studio XIAO nRF52840 + OPT3001
- **Video:** https://youtu.be/a9gEFRlPrB0
- **Files:** [`ble-light-sensor-nrf52840/`](ble-light-sensor-nrf52840/)
- **ESPHome:** 2026.8.1 getestet, 2026.10.1 kompiliert
- **Beschreibung:** Batteriebetriebener Helligkeitssensor, der Luxwert, Akkuspannung und Akkustand per BTHome an Home Assistant sendet. Durch deaktiviertes USB/UART und weitere nRF52-Low-Power-Anpassungen wurden am fertigen Aufbau rund 10 µA Ruhestrom gemessen.

### IKEA SMÅLOM smart machen (XIAO nRF52840)
- **Hardware:** IKEA SMÅLOM LED-Kerze + Seeed Studio XIAO nRF52840 + BC547B + 2 Widerstände
- **Video:** https://youtu.be/Ndzs7li0S1w
- **Files:** [`ikea-smalom-kerze-nrf52840/`](ikea-smalom-kerze-nrf52840/)
- **ESPHome:** 2026.10 kompiliert
- **Beschreibung:** Batteriebetriebene IKEA-LED-Kerze als Thread-Licht in Home Assistant mit einstellbarem Flackern und Batteriespannung; zusätzlich Zigbee-Beispielkonfiguration. Gemessen 3,37 mA statt 15,1 mA im Original.

### Smartes Teelicht mit XIAO nRF52840
- **Hardware:** Seeed Studio XIAO nRF52840 + RGB-LED + LiPo-Akku + magnetischer Pogo-Pin
- **Video:** https://youtu.be/N8XAjKxaSRA
- **Files:** [`smartes-teelicht-nrf52840/`](smartes-teelicht-nrf52840/)
- **ESPHome:** 2026.10.2 kompiliert
- **Beschreibung:** Akkubetriebenes LED-Teelicht als Thread-Licht in Home Assistant mit Kerzen-Flackereffekt, Unterspannungsabschaltung und magnetischem Ladesockel. Inklusive druckfertigem Gehäuse (STL/STEP) und parametrischer CadQuery-Quelle.

### XIAO ePaper EN04 Wandgehäuse
- **Hardware:** Seeed Studio XIAO ePaper Display Board EN04 (nRF52840) + 4,2" Monochrome ePaper + LiPo-Akku
- **Video:** https://youtu.be/oomAC2TNEEU
- **Files:** [`xiao-epaper-en04-case/`](xiao-epaper-en04-case/)
- **Beschreibung:** 3D-druckbares Wandgehäuse (V7) für ein akkubetriebenes OpenDisplay-E-Ink-Display, inklusive parametrischer Python-Quelle.

### Dashboard Timer (HA Voice PE + Waveshare 7" Display)
- **Hardware:** Home Assistant Voice Preview Edition + Waveshare ESP32-S3 7" LCD Development Board
- **Video:** https://www.youtube.com/watch?v=UrlC64jcwt4
- **Files:** `dashboard-timer/`
- **Hinweis:** Ab Home Assistant 2026.12 nicht mehr nötig, siehe `kuechen-dashboard/` (Timer-Liste statt angepasster Voice-PE-Firmware).
- **Beschreibung:** ESPHome-Konfiguration für die HA Voice PE (Timer-Sensor-Export via Lambda) und das Waveshare 7"-Dashboard (LVGL Timer-Widget mit Fortschrittsbalken).

### Küchen-Dashboard (Waveshare 7")
- **Hardware:** Waveshare ESP32-S3-Touch-LCD-7 (800 × 480)
- **Video:** https://youtu.be/gGdNKDPcNl8 (Voice-PE-Timer), https://youtu.be/0Ee2ARnkhgE (Müll-Kachel)
- **Files:** [`kuechen-dashboard/`](kuechen-dashboard/)
- **ESPHome:** 2026.12.1 validiert, Home Assistant ab 2026.12
- **Beschreibung:** LVGL-Küchen-Dashboard mit Uhr, Temperaturen, Sonnenzeiten, Kalender bzw. laufender Musik, bis zu zwei Voice-PE-Timern (über die Timer-Liste aus Home Assistant 2026.12, inkl. HA-Package und Timer-Liste-Karte) und Müll-Abholtermin. Alle Entitäten und der Standort werden über Substitutions angepasst; die YAML lässt sich direkt in ESPHome importieren.

### E-Ink Display (Xiao 7.5")
- **Hardware:** Seeed Studio Xiao ESP32 + 7.5" E-Paper Display
- **Video:** https://youtu.be/-BWdE85hcqw
- **Files:** `eink-display/`

### Seeed Studio reTerminal Sticky als Fernbedienung
- **Hardware:** Seeed Studio reTerminal Sticky (E-Paper mit Touch, ESP32-S3)
- **Video:** https://youtu.be/FPMGMKTFDNI
- **Files:** [`seeed-sticky-remote/`](seeed-sticky-remote/)
- **ESPHome:** 2026.12.1 kompiliert
- **Beschreibung:** Grundgerüst für eine akkubetriebene Home-Assistant-Fernbedienung mit LVGL-Oberfläche, Hardwaretasten, Akkuanzeige, Summer-Rückmeldung und Deep Sleep mit Aufwecken per Taste oder Bewegung. Ein Beispiel-Button schaltet ein Licht und zeigt dessen Zustand; weitere Buttons nach demselben Muster.

### Seeed Studio reTerminal E1004 Picture Frame
- **Hardware:** Seeed Studio reTerminal E1004 (13,3" Sechsfarben-E-Paper)
- **Video:** https://youtu.be/B2D3pNJRpu8
- **Files:** `seeed-reterminal-e1004/`
- **Beschreibung:** ESPHome-Konfiguration für einen dreiseitigen Bilderrahmen mit KI-Bild, Wetter-Dashboard und Bilderklärung sowie die dazugehörigen Home-Assistant-Template-Sensoren.

### M5Stack Atom Echo IR Proxy
- **Hardware:** M5Stack Atom Echo
- **Video:** https://youtu.be/94_GbODLIN0
- **Files:** `ir-proxy/`
- **ESPHome:** 2026.1.0 oder neuer
- **Beschreibung:** ESPHome-Konfiguration für einen kompakten IR-Proxy mit Home-Assistant-Actions zum Senden von Pronto-, NEC-, Panasonic- und Sony-IR-Codes.

### ESP32-C6 Outdoor-Sensor mit Akku (Thread + MQTT)
- **Hardware:** ESP32-C6 (z. B. Seeed Studio XIAO ESP32-C6) + DS18B20 + Akku mit Spannungsteiler
- **Video:** https://youtu.be/l48ehZmMlDc
- **Files:** [`esp32-outdoor-sensor-akku/`](esp32-outdoor-sensor-akku/)
- **ESPHome:** 2026.9.1 validiert
- **Beschreibung:** Batteriebetriebener Außentemperatur-Sensor mit Deep Sleep (20 min), Thread als Funkweg und MQTT statt ESPHome-API für kurze Wachzeiten. Inklusive Wartungsmodus per MQTT-Topic für OTA-Updates sowie Diagnose-Sensoren für Verbindungs- und Wachzeit.

### Xiao ESP32-C6 SHTC3 Gehäuse
- **Hardware:** Seeed Studio Xiao ESP32-C6 + SHTC3 Temperatur-/Feuchtigkeitssensor
- **Video:** https://youtu.be/xsSsGEaRrT0
- **Files:** `xiao-esp32-c6-shtc3-case/`
- **Beschreibung:** STL-Datei für ein 3D-druckbares Gehäuse zum ESP32-Temperatursensor-Projekt.

### Home Assistant Battery Card
- **Typ:** Lovelace Custom Card für Batterie-SOC mit Lade-/Entladebalken
- **Video:** https://youtube.com/shorts/lcRq-HvQT7c
- **Files:** `home-assistant/battery-card/`

### Home Assistant Dashboard
- **Typ:** Anonymisierte Lovelace-Beispielkonfiguration für den Home-Tab
- **Video:** https://youtu.be/GuiE_T9ik78
- **Files:** `home-assistant-dashboard/`
- **Beschreibung:** Beispiel-Dashboard mit Energie-, Wetter-, Auto-, Kalender- und Status-Kacheln. Entity-IDs, User-IDs und Hintergrundbild sind anonymisiert und müssen an das eigene Home-Assistant-Setup angepasst werden.

### Home Assistant Notification Hub
- **Typ:** Zentraler Skript-Blueprint für Informationen, Warnungen und kritische Meldungen
- **Video:** https://youtu.be/EfXObDNgm7k
- **Files:** [`home-assistant-notification-hub/`](home-assistant-notification-hub/)
- **Beschreibung:** Generischer Benachrichtigungs-Router mit frei konfigurierbaren Aktionen, Dashboard-Kurztexten, Timer-Rücksetzung und direktem Home-Assistant-TTS.

## 🚀 Quick Start

1. **Repository klonen:**
   ```bash
   git clone https://github.com/carsten19/carstensworld.git
   cd carstensworld
   ```

2. **Secrets einrichten:**
   ```bash
   cp <projekt>/secrets.example.yaml <projekt>/secrets.yaml
   # Bearbeite secrets.yaml mit deinen Werten
   ```

3. **In ESPHome einbinden:**
   - ESPHome Dashboard → New Device → Import existing YAML
   - Oder per CLI: `esphome run <projekt>/<config>.yaml`

4. **Auf ESP32 flashen:**
   - USB anschließen
   - In ESPHome Dashboard auf "Install" klicken

## 🔒 Secrets

Die Datei `secrets.yaml` enthält sensible Daten (WiFi, API Keys) und ist in `.gitignore` eingetragen. **Niemals committen!**

Verwende `secrets.example.yaml` als Template mit Platzhaltern.

## 📺 YouTube Kanal

Besuche [Carsten's World](https://youtube.com/@carstensworld) für Videos zu:
- Home Assistant Integrationen
- ESPHome Projekte
- Smart Home Automation mit AI

## 📄 Lizenz

MIT License - Siehe [LICENSE](LICENSE)

---

**Happy Hacking! 🤖**
