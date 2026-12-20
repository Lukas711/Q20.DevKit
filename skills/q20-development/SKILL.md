---
name: q20-development
description: Use Q20.DevKit to build or debug native Cascades apps and unsigned ARM BARs for BlackBerry Classic Q20 jailbreak v4. Use for Qt 4, physical keyboard and trackpad, HTTPS, Hub cards and authorized Q20 device diagnostics. 黑莓 Q20 越狱 v4 应用开发、编译、排错和验收。
---

# Q20.DevKit

Q20.DevKit is an independent community project. It is not affiliated with, endorsed by, sponsored by or otherwise authorized by BlackBerry Limited. BlackBerry and related trademarks belong to their respective owners. Product names are used only to identify compatible devices and platforms.

1. Locate the kit from the user-specified path or Q20_DEVKIT. Otherwise check assets/Q20.DevKit beside this file in a standalone installation, or the repository two levels above this file. Confirm q20, templates/ and AGENTS.md are present together.
2. Read AGENTS.md and QUICKSTART.md there. Keep generated apps outside the skill directory. Use the kit CLI for creation, then the project's own CLI for build and test. Preserve existing project files.
3. Follow docs/index.md for feature work and knowledge/symptoms.md for failures. Cite the version and limits in evidence/source-map.md when reporting hardware behavior.
4. Stop at offline checks unless the user authorizes the specific device operations. Report the ordinary BAR path, ID, version, SHA-256, probe flag and untested behavior.
5. Without a phone, docs/simulator.md describes an optional loopback-only simulator check. Report its results as simulator observations, never as device evidence, and never deliver an x86 build.
