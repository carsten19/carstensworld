# Getunter Wyoming-Server: Qwen3-ASR auf dem Mac (MLX)

Lokale Spracherkennung (STT) für Home Assistant auf einem Apple-Silicon-Mac. Der Server spricht das Wyoming-Protokoll und lässt Qwen3-ASR 1.7B über Apples MLX auf dem Grafikchip laufen – mit voller Modellqualität statt der stark komprimierten CPU-Variante des Standard-Wyoming-Servers.

- **Video:** folgt
- **Getestet:** Mac mini M4 Pro (24 GB) und Mac mini M1, macOS 26, Home Assistant mit Voice PE

| Variante (Qwen3-ASR 1.7B, Mac mini M4 Pro) | richtig erkannt | Wartezeit |
|---|---|---|
| Standard-Wyoming-Server (`wyoming-faster-whisper`, CPU) | 61 % | 0,39 s |
| **Dieser Server (MLX, 8-bit)** | **82 %** | **0,15 s** |

28 echte Sprachbefehle über ein Voice PE, teils mit Musik im Hintergrund. Wartezeit = Median nach Sprechende.

## Voraussetzungen

- Mac mit Apple Silicon (M1 oder neuer), ab 16 GB RAM empfohlen
- Python 3.12, am einfachsten über [uv](https://docs.astral.sh/uv/) (`brew install uv`)
- Home Assistant im selben Netzwerk

## Installation

```bash
uv venv -p 3.12 ~/wyomlx
uv pip install --python ~/wyomlx/bin/python -r requirements.txt
cp wyoming_mlx_qwen.py ~/wyomlx/
~/wyomlx/bin/python ~/wyomlx/wyoming_mlx_qwen.py --uri tcp://0.0.0.0:10300
```

Beim ersten Start wird das Modell (ca. 2 GB) von Hugging Face geladen. Sobald `ready on tcp://0.0.0.0:10300` erscheint, ist der Server bereit. macOS fragt beim ersten Start nach Netzwerkzugriff für Python – erlauben.

## In Home Assistant einbinden

1. **Einstellungen → Geräte & Dienste → Integration hinzufügen → Wyoming Protocol**
2. Host: IP-Adresse des Mac, Port: `10300`
3. **Einstellungen → Sprachassistenten →** Pipeline bearbeiten und bei *Sprache-zu-Text* den neuen Eintrag wählen, Sprache Deutsch.

## Optionen

| Option | Standard | Bedeutung |
|---|---|---|
| `--model` | `mlx-community/Qwen3-ASR-1.7B-8bit` | Anderes MLX-Modell, z. B. `mlx-community/Qwen3-ASR-1.7B-bf16` (volle Genauigkeit, etwas langsamer) oder `mlx-community/Qwen3-ASR-0.6B-8bit` (schneller, ungenauer) |
| `--uri` | `tcp://0.0.0.0:10300` | Adresse und Port des Servers |
| `--language` | `de` | Standardsprache, falls Home Assistant keine mitschickt |
| `--hotwords` | leer | Kommagetrennte Namen, die das Modell bevorzugen soll, z. B. `"Esszimmer,Teelicht,Sofa-Steckdose"`. In unseren Tests ohne messbaren Effekt – kann bei ungewöhnlichen Gerätenamen helfen. |

## Autostart (launchd)

1. In `de.carstensworld.wyoming-mlx-qwen.plist` `DEINNAME` durch deinen macOS-Benutzernamen ersetzen.
2. Installieren:
   ```bash
   cp de.carstensworld.wyoming-mlx-qwen.plist ~/Library/LaunchAgents/
   launchctl load ~/Library/LaunchAgents/de.carstensworld.wyoming-mlx-qwen.plist
   ```
3. Log: `/tmp/wyoming-mlx-qwen.log`. Stoppen mit `launchctl unload …`.

Der Server läuft als LaunchAgent, also nur solange du am Mac angemeldet bist.

## Hinweise

- Der Server verarbeitet Anfragen nacheinander. Für einen Haushalt mit wenigen Satelliten reicht das.
- Das Voice PE schickt Wyoming-Servern bereits ein im Gerät aufbereitetes Signal – eine zusätzliche Pegelanhebung (`volume_multiplier`) ist nicht nötig und führt zu Übersteuerung.
- Bei Hintergrundlärm liegt die Home-Assistant-Cloud in unseren Tests weiterhin vorn.
