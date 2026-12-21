# Q20.DevKit

<img align="right" src="assets/branding/Q20.DevKit.png" alt="Q20.DevKit" width="128" height="128">

[MIT License](LICENSE) · Copyright (c) 2026 Lukas711

> **Disclaimer** — Q20.DevKit is an independent community project. It is not affiliated with, endorsed by, sponsored by or otherwise authorized by BlackBerry Limited. BlackBerry and related trademarks belong to their respective owners. Product names are used only to identify compatible devices and platforms.

[简体中文](README.zh-CN.md) · [Quick start](QUICKSTART.md) · [Agent instructions](AGENTS.md#english) · [Evidence](evidence/source-map.md#english)

Develop native Cascades apps for the **BlackBerry Classic Q20 running jailbreak v4** from a Linux terminal or coding agent. Generate a standalone project, optionally exercise its UI in a BB10 Classic virtual machine, then build and inspect an unsigned ARMv7 BAR.

| Goal | Start here | What you can check |
|---|---|---|
| Build an app for delivery | [Download v1.3.2](https://github.com/Lukas711/Q20.DevKit/releases/tag/v1.3.2) or use `main` and follow [Quick start](QUICKSTART.md) | Manifest, exported entry point, QML assets, SHA-256 and probe mode |
| Debug without a phone | Use v1.3.2 and [set up the simulator](docs/simulator.md#english) with Docker or Podman, the SDK and a disk image | Startup, UI tree, simulated input and logs in an x86 debug build |
| Check physical behavior | With permission, follow [device deployment](docs/device.md#english) and [template acceptance](docs/acceptance.md#english) | Test physical input, actual HTTPS, system Hub and updates individually |

**New in v1.3.2** · The release includes V4 hardware evidence for all four templates and a positive system Hub caller=hub retest, alongside the validated Docker and Podman simulator workflow. See [release verification](evidence/release-v1.3.2.md#english). Supply your own SDK and simulator disk. No firmware or jailbreak tools are bundled. Stock firmware, other jailbreak versions and other models remain unverified.

## Build your first app

Use an x86 Linux host with 32-bit support, Python 3.9+, GNU make, binutils and a separate BB10 NDK. The tested setup pairs host 10.3.1.12 with target 10.3.1.995, Qt 4.8.6 and the SDK's JRE. Set `BB10_NDK` and `BB10_JRE` as shown in [Quick start](QUICKSTART.md). Run from the kit root.

```bash
export Q20_DEVKIT="$PWD"
./q20 doctor
./q20 new TapBook --id org.example.tapbook --target ../TapBook
cd ../TapBook
./q20 build
./q20 test
```

Expect `build/TapBook.bar`, matching SHA-256 values and `probe=false`. Change the button in `app/main.qml` and rebuild. The project carries its own CLI. The [PocketTally example](examples/PocketTally/README.md#english) adds reset, a limit and save feedback.

## Choose a template

Pass `--template NAME` to `new`. All four have [ordinary and diagnostic builds](evidence/build-matrix-v1.3.2.json).

| Name | What it does | Device evidence |
|---|---|---|
| minimal | Displays a QML label | [1.3.1 · V4](evidence/device-v1.3.1.md#english) device startup and Chinese UI tree |
| standard (default) | Calls C++ from a counter button and uses QSettings | [1.3.1 · V4](evidence/device-v1.3.1.md#english) actual button tap and process restart persistence |
| network | Sends an HTTPS HEAD to example.org on demand | [1.3.1 · V4](evidence/device-v1.3.1.md#english) two real HTTPS HEAD requests, HTTP 200 / Qt 0 |
| hub | Publishes a local account and message on demand | [1.3.1 · V4](evidence/device-v1.3.1.md#english) repeat publication, three self-tests, real Hub open/return and positive caller=hub |

On 2026-12-21 [V4](evidence/device-v1.3.1.md#english) confirmed the 1.1.1 caller classification fix on a real device, and all four ordinary updates ran with diagnostic ports closed. Physical input beyond the observed button tap and other application behaviors need separate checks.

## Check in a simulator first (optional)

After [first-time setup](docs/simulator.md#english), run these commands in TapBook. Use the first two lines only with a stopped VM and an existing `classic_ready` snapshot. If the VM is already ready, start at `run --probe`.

```bash
cd "$Q20_DEVKIT/../TapBook"
python3 "$Q20_DEVKIT/simulator/q20sim.py" start --snapshot classic_ready
python3 "$Q20_DEVKIT/simulator/q20sim.py" wait
python3 "$Q20_DEVKIT/simulator/q20sim.py" run --probe
python3 "$Q20_DEVKIT/simulator/q20sim.py" state
python3 "$Q20_DEVKIT/simulator/q20sim.py" ui
python3 "$Q20_DEVKIT/tests/accept_sim.py" standard
python3 "$Q20_DEVKIT/simulator/q20sim.py" stop
```

[S2](evidence/simulator-v1.3.0.md#english) records Fedora KVM testing with Docker and Podman, including a cold boot, snapshots and all four template acceptance cases. KVM reached deployment readiness in about 2.5–3 minutes and snapshot wait took about 0.4 seconds. In [S1](evidence/simulator.md#english), software emulation took about 26–37 minutes to reach deployment readiness from cold and about 25 seconds from a snapshot. After a snapshot boot the display may freeze. Check `app.state=ready` and the UI tree. S2 verified the expected HTTPS error under restricted guest networking, repeated synthetic Hub publication and broker/card calls. [V4](evidence/device-v1.3.1.md#english) separately verified two successful HTTPS HEAD requests and an actual system Hub open and return with `caller=hub` on Q20 jailbreak v4. Retest the target service and Hub actions when developing a new app. Keep x86 BARs in `build/sim/` for the VM only. Run `./q20 build` and `./q20 test` again for delivery.

## Work with an agent

Start with [AGENTS.md](AGENTS.md#english). Point `Q20_DEVKIT` to the kit root if working elsewhere. For a skill-enabled client, extract `Q20.DevKit-skill-v1.3.2.tar.gz` into a fresh directory and install its `q20-development` folder. The skill includes the kit in `assets/Q20.DevKit`. Either distribution requires a separate SDK.

[The 1.0 independent-agent trial](evidence/validation-report.md#english) produced PocketTally using only the kit and Skill. Both v1.3.2 distribution archives passed scripted fresh-project build, edit and rebuild checks. A new independent-agent development trial with v1.3.2 and installation of the SDK on a clean host remain to be verified.

## Device access and maintenance

Obtain explicit permission before any device action. Probe BARs start a plaintext diagnostic service. Use only synthetic data on an isolated network and distribute ordinary builds. Hub publishing leaves a local account and message. Read [Security](SECURITY.md#english) first.

The [topic index](docs/index.md#english), [troubleshooting guide](knowledge/symptoms.md#english), [deployment guide](docs/device.md#english) and [acceptance procedures](docs/acceptance.md#english) include both English and Chinese. See [Contributing](CONTRIBUTING.md#english), [release notes](RELEASE_NOTES.md#english), [dependency notes](THIRD_PARTY_NOTICES.md#english) and [change history](CHANGELOG.md#english).
