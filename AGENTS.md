# Q20.DevKit

Q20.DevKit is an independent community project with no affiliation to BlackBerry Limited. Keep the kit name and both packaged notices intact.

Target only BlackBerry Classic Q20 with jailbreak v4. Output is an unsigned ARM BAR.
Reply in the user's language. Never connect to a device, query it, transfer files or deploy without current authorization for that action and target. Keep device credentials out of files and reports.

## Build an app

1. For a new app read [Quick start](QUICKSTART.md). Run the kit's `./q20 doctor`. If it fails, resolve the missing SDK or host dependency using [Build](docs/build.md). Host tests remain available without the SDK.
2. Choose minimal for QML only, standard for local state, network for HTTPS or hub for a local Hub entry. Use `./q20 new` with a unique ID and an empty target outside the kit. For an existing app inspect its own build instructions and preserve its identity and data.
3. Edit the generated app. Use Qt 4.8.6, C++98 and fully qualified SIGNAL/SLOT types. Add Q_OBJECT headers to HEADERS. Keep Q_DECL_EXPORT, UTF-8 setup, setScene, the assets/main.qml mapping and --no-undefined.
4. Run the generated project's `./q20 build` and `./q20 test`. Both JSON results must agree on ID, version, SHA-256 and probe=false for delivery. Report path, digest, checks performed and remaining device checks.

Use [topic index](docs/index.md) for input, media, storage and system integration, [symptoms](knowledge/symptoms.md) for failures and [evidence](evidence/source-map.md) for compatibility claims. Build checks cannot verify UI behavior.

## Device and maintenance

For authorized installation or diagnostics read [Device](docs/device.md). Use synthetic data on an isolated network. Never distribute a probe BAR or uninstall by default. For network and Hub see [Acceptance](docs/acceptance.md). A broker round trip alone cannot prove a real Hub tap.

For kit changes follow [Contributing](CONTRIBUTING.md). Record host, build and device results separately.

## Simulator (optional)

Without a phone, or before asking for device time, [Simulator](docs/simulator.md) runs an x86 debug build of a generated project in a loopback-only BB10 10.3.1 Classic simulator with `python3 simulator/q20sim.py`. Use it to check logic, logs and the UI tree. It needs Docker, the SDK and a simulator disk image the user supplies. Report its results as simulator observations, never as device evidence. Never deliver or install an x86 simulator BAR. Simulator commands do not replace device authorization.
