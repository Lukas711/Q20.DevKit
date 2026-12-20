# Contributing to Q20.DevKit

Reproduce the issue in a fresh generated project. State the kit version, template, host and SDK versions. Keep device reports separate from build results. Use synthetic data and read [Security](SECURITY.md) before sharing evidence.

## Local checks

From a clean kit root run `bash tests/offline.sh` with Python 3.9+, Bash, GNU coreutils, tar and g++. It tests the CLI, model and release tools, then checks both extracted archives. It requires no SDK or device. Use a fresh checkout for packaging. Generate application projects outside the kit.

With an installed SDK run `./q20 doctor` and `bash tests/build.sh`. The latter creates eight local builds under .work and retains private diagnostic keys. Keep those files local. Update the [evidence index](evidence/source-map.md) and record the scope of any device tests. See [device procedures](docs/acceptance.md). The optional simulator tool has offline unit tests in tests/test_sim.py. Its live workflow needs Docker and user-supplied images; record simulator observations separately from device results, see [simulator guide](docs/simulator.md).

## Prepare a candidate

Review added or removed files and update the sorted, root-relative list in `tools/source-files.txt`. Do not add generated artifacts or private material. Keep VERSION, release notes, README files and CHANGELOG in sync. Run `python3 tools/bundle.py` for source and skill archives. To add ordinary examples, first run `bash tools/examples.sh` with the SDK, then `python3 tools/bundle.py --examples`. The output directory dist must be dedicated to the current version. Run `python3 tools/check_release.py` before considering publication. Review every file separately, including dependency rights and any new assets. The scanner covers common patterns only.

Share an explanation, regression case and limitations with each change. Reports on other models are welcome. Preserve the Q20-only verification boundary until reproducible evidence is reviewed.

## Artwork

Both READMEs display [the 512 px project icon](assets/branding/Q20.DevKit.png). The [1280 × 640 social preview](assets/branding/social-preview.png) is ready for the [repository social preview setting](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview). It is a separate manual setting.

The Skill uses 32 and 256 px PNGs in its assets folder. The four app templates share one 90 × 90 transparent PNG for the Classic's 720 × 720 screen, following the [BlackBerry 10 UI guidelines](https://developer.blackberry.com/devzone/files/design/bb10/UI_Guidelines_BlackBerry_10.pdf#page=152). Keep the image dimensions and paths in tools/check_release.py in sync. Check both native/icon.png and public/assets/hub.png when rebuilding the Hub example.

## Reuse and sources

Contribute only material you may share under the [MIT License](LICENSE). Identify reference projects and their licenses in [the component notes](THIRD_PARTY_NOTICES.md). Record any copied or adapted code separately from API research. Keep LICENSE and Q20.DevKit-NOTICE.txt in both archives and verify the two files in every example. Keep the Skill identifier q20-development, CLI q20 and Q20_DEVKIT environment variable stable across releases.
