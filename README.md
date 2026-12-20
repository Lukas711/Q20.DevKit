# Q20.DevKit

<img align="right" src="assets/branding/Q20.DevKit.png" alt="Q20.DevKit" width="128" height="128">

[MIT License](LICENSE) · Copyright (c) 2026 Lukas711

> **Disclaimer** — Q20.DevKit is an independent community project. It is not affiliated with, endorsed by, sponsored by or otherwise authorized by BlackBerry Limited. BlackBerry and related trademarks belong to their respective owners. Product names are used only to identify compatible devices and platforms.

[中文](README.zh-CN.md) · [Quick start](QUICKSTART.md) · [Agent instructions](AGENTS.md) · [Evidence](evidence/source-map.md)

Build native Cascades apps for the **BlackBerry Classic Q20 running jailbreak v4**. The kit generates a standalone project, builds an unsigned ARMv7 BAR and checks its manifest, exported entry point, QML assets and digest. Use it from a Linux terminal or an AI coding agent.

[**Download v1.2.0**](https://github.com/Lukas711/Q20.DevKit/releases/tag/v1.2.0) · Earlier Q20 device tests cover the workflows below. Stock firmware, other jailbreak versions and other models remain unverified. This project contains no firmware, jailbreak tools or BlackBerry SDK.

## Build your first app

Use an x86 Linux host with 32-bit support, Python 3.9+, GNU make, binutils and a separate BB10 NDK. The tested setup pairs host 10.3.1.12 with target 10.3.1.995, Qt 4.8.6 and the SDK's JRE. Set `BB10_NDK` and `BB10_JRE` as shown in [Quick start](QUICKSTART.md). Run from the kit root.

```bash
./q20 doctor
./q20 new TapBook --id org.example.tapbook --target ../TapBook
cd ../TapBook
./q20 build
./q20 test
```

Expect `build/TapBook.bar`, matching SHA-256 values and `probe=false`. Change the button in `app/main.qml` and rebuild. The project carries its own CLI. The [PocketTally example](examples/PocketTally/README.md) adds reset, a limit and save feedback.

## Choose a template

Pass `--template NAME` to `new`. All four have [ordinary and diagnostic builds](evidence/build-matrix-v1.2.0.json).

| Name | What it does | Device evidence |
|---|---|---|
| minimal | Displays a QML label | Build only |
| standard (default) | Calls C++ from a counter button and uses QSettings | [1.0](evidence/validation-report.md) loaded the Chinese scene and updated the app. Persistence after restart remains untested |
| network | Sends an HTTPS HEAD to example.org on demand | [1.1](evidence/device-v1.1.md) received HTTP 200 twice with certificate verification enabled |
| hub | Publishes a local account and message on demand | [1.1](evidence/device-v1.1.md) verified one entry after repeat publishing and a real Hub open and return |

The 1.1.1 diagnostic fix for recognizing a system Hub caller still needs a positive device retest. A successful build alone says nothing about physical input or runtime behavior.

## Check in a simulator first (optional)

No phone at hand? `python3 simulator/q20sim.py` boots the BB10 10.3.1 Classic 720 × 720 simulator under QEMU in Docker, builds an x86 debug variant of your project and exposes the same probe queries on loopback. Snapshots cut the software-emulated cold boot from about 20–40 minutes to under a minute. You supply the SDK and the simulator disk image. Simulator results are not device evidence and x86 builds are never delivered. See the [simulator guide](docs/simulator.md) (Chinese).

## Work with an agent

Start with [AGENTS.md](AGENTS.md). Point `Q20_DEVKIT` to the kit root if working elsewhere. For a skill-enabled client, extract `Q20.DevKit-skill-v1.2.0.tar.gz` into a fresh directory and install its `q20-development` folder. The skill includes the kit in `assets/Q20.DevKit`. Either distribution requires a separate SDK.

## Device access and maintenance

Obtain explicit permission before any device action. Probe BARs start a plaintext diagnostic service. Use only synthetic data on an isolated network and distribute ordinary builds. Hub publishing leaves a local account and message. Read [Security](SECURITY.md) first.

The [topic index](docs/index.md), [troubleshooting guide](knowledge/symptoms.md), [deployment guide](docs/device.md) and [acceptance procedures](docs/acceptance.md) are in Chinese. See [Contributing](CONTRIBUTING.md), [release notes](RELEASE_NOTES.md), [dependency notes](THIRD_PARTY_NOTICES.md) and [change history](CHANGELOG.md).
