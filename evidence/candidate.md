# Q20.DevKit 1.2.0 · Local release checks

No phone was contacted. [Earlier device observations](source-map.md) retain their original versions. These release checks ran on a Linux development host with a preinstalled SDK. The hosted Actions workflow and installation on a fresh OS remain untested.

| Scope | Observed result |
|---|---|
| HOST-TESTED | 23 Python regression cases including C++98 caller classification and distribution checks. PocketTally's separate in-memory model test passed |
| BUILD-VERIFIED | BB10 target 10.3.1.995, host 10.3.1.12, Qt 4.8.6 and Java 1.7.0_51. [Eight ARM BARs](build-matrix-v1.2.0.json) across minimal, standard, network and hub |
| HOST-TESTED | Both archives checked against the source inventory. Each extracted kit passed 14 core tests. Standalone Skill metadata passed local validation |
| BUILD-VERIFIED | In separate directories, the full kit generated TapBook and the portable Skill generated PortableCount. Changed the button label in one and added a reset method and QML button in the other. Both ordinary rebuilds advanced from 0.1.0.1 to 0.1.0.2 with changed hashes, matching build and test results, and updated QML in the BAR |
| UNVERIFIED | No 1.2.0 app was installed or run on a phone. Neither the UI changes nor the corrected positive Hub caller label have a new device observation |

The two entry points were exercised by a scripted cold start. No separate agent or first-time user participated in this round. Build stamps and diagnostic keys vary. Compare a BAR to its own build record.

## Ordinary examples

| Example | Package ID | Version |
|---|---|---|
| PocketTally | org.example.pockettally | 0.1.0.4 |
| Q20KitCheck | org.q20devkit.check | 0.1.0.6 |
| Q20NetCheck | org.q20devkit.netcheck | 0.1.0.5 |
| Q20HubCheck | org.q20devkit.hubcheck | 0.1.0.7 |

All eight matrix builds and all four examples contained byte-identical copies of LICENSE and the bilingual disclaimer under native/Q20.DevKit-LICENSE.txt and native/Q20.DevKit-NOTICE.txt. All 12 launch icons and all three Hub public icons matched the 90 × 90 PNG in templates/common. The icon has not been visually checked on a device. These are fresh unsigned builds. They share IDs with earlier examples and can update existing installations. Use SHA256SUMS from the same distribution. The local checks inspect manifest fields, expected members and diagnostic markers. See [Contributing](../CONTRIBUTING.md) to reproduce the checks.
