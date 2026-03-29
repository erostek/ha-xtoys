# XToys Integration for Home Assistant

[![HACS Validation](https://github.com/erostek/ha-xtoys/actions/workflows/validate.yaml/badge.svg)](https://github.com/erostek/ha-xtoys/actions/workflows/validate.yaml)
[![Hassfest Validation](https://github.com/erostek/ha-xtoys/actions/workflows/hassfest.yaml/badge.svg)](https://github.com/erostek/ha-xtoys/actions/workflows/hassfest.yaml)

Custom Home Assistant integration for [XToys.app](https://xtoys.app). Runs a WebSocket server that XToys connects to as a **Custom WebSocket Toy**, providing bidirectional device control, real-time state monitoring, and Home Assistant automation triggers.

## Features

- **Real-time bidirectional WebSocket** communication with XToys
- **6 sensor entities** — connection status, vibrator frequency/amplitude, stroker position, suction speed/state
- **4 number entities** — control vibration intensity/frequency, stroke position, and suction from HA dashboards
- **Event entity** — fires on every XToys command for automation triggers
- **5 services** — `xtoys.vibrate`, `xtoys.stroke`, `xtoys.suction`, `xtoys.stop`, `xtoys.set_intensity`
- **Supports all 3 XToys device types** — Vibrator (2-channel), Stroker, Suction
- **R&D combo blueprints** — reward/punishment patterns triggered by DTT sessions and Lockbox state

## Requirements

- [XToys.app](https://xtoys.app) account
- Home Assistant accessible on local network from the device running XToys

## Installation

### HACS (Recommended)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=erostek&repository=ha-xtoys&category=integration)

Or manually:

1. Open HACS in Home Assistant
2. Click the three dots menu > **Custom repositories**
3. Add `https://github.com/erostek/ha-xtoys` with category **Integration**
4. Search for "XToys" and install
5. Restart Home Assistant

### Manual

1. Copy `custom_components/xtoys/` to your HA `config/custom_components/` directory
2. Restart Home Assistant

## Setup

1. In Home Assistant: **Settings** > **Devices & Services** > **Add Integration** > **XToys**
2. Set the WebSocket port (default: **8095**)
3. In the **XToys app**: add a **Custom WebSocket Toy**
4. Enter the URL: `ws://YOUR_HA_IP:8095/ws`
5. Select your device type (Vibrator, Stroker, or Suction)
6. Save — the HA connection sensor will show "Connected"

## Entities

### Sensors

| Sensor | Description |
|--------|-------------|
| Connection Status | Connected / Disconnected |
| Vibrator Frequency | Current vibration frequency (0-100%) |
| Vibrator Amplitude | Current vibration intensity (0-100%) |
| Stroker Position | Current stroke position (0-100%) |
| Suction Speed | Current suction speed (0-100%) |
| Suction State | Air In / Idle / Air Out |

### Number Controls

| Control | Description |
|---------|-------------|
| Vibration Intensity | Set vibration amplitude (0-100) |
| Vibration Frequency | Set vibration frequency (0-100) |
| Stroke Position | Set stroke position (0-100) |
| Suction Control | Set suction speed (0-100) |

### Events

| Entity | Event Types |
|--------|-------------|
| Command Received | `vibrator`, `stroker`, `suction`, `connected`, `disconnected` |

## Services

| Service | Parameters | Description |
|---------|------------|-------------|
| `xtoys.vibrate` | `frequency` (0-100), `amplitude` (0-100) | Set vibration |
| `xtoys.stroke` | `position` (0-100), `duration` (ms) | Move to position |
| `xtoys.suction` | `speed` (0-100) | Set suction (0-45: out, 46-55: idle, 56-100: in) |
| `xtoys.stop` | — | Stop all devices |
| `xtoys.set_intensity` | `intensity` (0-100) | Quick set vibration intensity |

## Automation Blueprints

### Sync Vibration to Light Brightness

Map XToys vibration intensity to a light's brightness in real-time.

[![Import Blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Ferostek%2Fha-xtoys%2Frefs%2Fheads%2Fmaster%2Fblueprints%2Fautomation%2Fxtoys%2Fintensity_syncs_lights.yaml)

### Activity Start/Stop Notification

Get notified when XToys device activity starts or stops.

[![Import Blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Ferostek%2Fha-xtoys%2Frefs%2Fheads%2Fmaster%2Fblueprints%2Fautomation%2Fxtoys%2Factivity_notification.yaml)

### XToys + R&D: DTT Session Reward Vibration

When a Research and Desire DTT session is passed, activate XToys vibration as a reward. Configurable intensity and duration.

[![Import Blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Ferostek%2Fha-xtoys%2Frefs%2Fheads%2Fmaster%2Fblueprints%2Fautomation%2Fxtoys%2Frnd_dtt_reward_vibrate.yaml)

### XToys + R&D: DTT Session Punishment Pattern

When a DTT session is failed, activate a pulsing punishment vibration pattern. Configurable intensity and pulse count.

[![Import Blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Ferostek%2Fha-xtoys%2Frefs%2Fheads%2Fmaster%2Fblueprints%2Fautomation%2Fxtoys%2Frnd_dtt_punishment_pattern.yaml)

### XToys + R&D: Lockbox Unlock Reward

Activate XToys vibration when the R&D Lockbox is unlocked. Automatically stops when locked again.

[![Import Blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fraw.githubusercontent.com%2Ferostek%2Fha-xtoys%2Frefs%2Fheads%2Fmaster%2Fblueprints%2Fautomation%2Fxtoys%2Frnd_lockbox_reward.yaml)

## Dashboard Samples

Ready-to-use dashboard YAML — copy into your Raw Configuration Editor:

| Dashboard | Description | YAML |
|-----------|-------------|------|
| **XToys Control Panel** | Full control with gauges, sliders, quick action buttons, activity history | [`dashboards/xtoys_control_panel.yaml`](dashboards/xtoys_control_panel.yaml) |
| **XToys + R&D Combined** | Combined view with XToys controls, DTT training data, and Lockbox status | [`dashboards/xtoys_rnd_combined.yaml`](dashboards/xtoys_rnd_combined.yaml) |

**How to import:** Settings > Dashboards > Add Dashboard > three dots > Raw configuration editor > paste YAML > Save

## Combining with Research and Desire

This integration pairs perfectly with the [Research and Desire HA integration](https://github.com/erostek/ha-research-and-desire). Example automations:

- **DTT passed → XToys reward** — vibration reward for successful training
- **DTT failed → XToys punishment** — pulsing punishment pattern for failed sessions
- **Grade-based intensity** — higher DTT grade = stronger XToys reward
- **Lockbox unlock → XToys activate** — vibration during Lockbox break time
- **Lockbox lock → XToys stop** — enforce device shutdown when locked
- **Missed training → XToys punishment** — no DTT session by deadline triggers punishment

## License

MIT License — see [LICENSE](LICENSE).
