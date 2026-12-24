# Echo

**Echo 0.3.0 preview** · Minecraft 26.4.1 · Marrow 0.3.3 · Blood 0.0.22 · JDK 25

Echo is a Blood library for [Marrow](https://github.com/MarrowMC/marrow). A pack author can link an article to a block, attach a hint to a named lesson step, or add a second explanation without changing the original mod.

**One library, one dependency:** add [`echo`](packages/echo) with `Dep { name: "echo", caps: [] }`. A catalog connects typed subjects, articles, lesson steps and recipe choices. The same reader turns a lesson into a project and returns to its named step. Use just the catalog or rules if your mod has no book. The library needs no Minecraft installation, world permissions or renderer.

The [field guide](examples/fieldguide) is one example app built on that API. It supplies the game controls and storage, not a second set of planning rules. [Migrating a 0.2.x consumer](docs/library.md#upgrading-from-02x) requires a source change. This is a preview, not a stable SDK or a server-authoritative quest system.

[Versions and upgrades](#versions-and-upgrades) · [Library reference](docs/library.md) · [Define an extension](docs/library.md#define-an-extension) · [Write a page](docs/field-guide.md#add-a-page) · [Architecture](ARCHITECTURE.md) · [Roadmap](ROADMAP.md)

## Use the library

Run from the repository root with the compiler above. Python 3.10+ runs the same [release and documentation checks](.github/workflows/verify.yml) as CI:

```sh
blood check
blood test
blood test --release
blood lint
python3 -B -m unittest discover -s scripts
blood run research.main -- examples/research/voyage.json
```

Start with the [standalone reader](examples/reader) or [catalog example](docs/library.md#use-the-library). The [research example](examples/research) evaluates a sailing rule without a book or renderer.

## Try an independent mod

[Wayfinder](examples/wayfinder) turns the [Voyage jetty](examples/content/voyage/channel.json) into a destination. [Pilots](tests/addons/pilots/marks.json) and [Ferries](tests/addons/ferries/marks.json) publish marker data. The mod supplies the [validator, navigation rule and HUD model](examples/wayfinder/beacon.blood). Echo supplies the typed link and selection. The field guide, inspector and quests are not dependencies.

With the [pinned SDK](#versions-and-upgrades), build just Echo and Wayfinder:

```sh
python3 scripts/verify_pack.py --case wayfinder --prepare --out dist/navigation
```

The pack is `dist/navigation/wayfinder/wayfinder.clot`. For a [live run](docs/field-guide.md#live-prerequisites) use a fresh output directory, omit `--prepare` and add `--channel nightly`. The test driver moves the player; the mod only reads the local camera. It reports directions and arrival, rejects a zero-radius marker without losing the last valid destination, then switches publishers. This demonstrates linked Blood behavior, not calls between separately loaded native mods.

For a smaller example without a game, the [kiln alarm](examples/reader/extension_tests.blood) uses the same public interface with a temperature sample, a different decision type and a lamp indicator.

## Try the field guide

Use the [pinned SDK](#run-the-minecraft-proof) and a fresh output directory for each pack. These commands do not launch the game or touch a world.

```sh
python3 scripts/verify_guide.py --pack-only --out dist/guide-test
python3 scripts/verify_guide.py --extended --pack-only --out dist/guide-extended
python3 scripts/verify_guide.py --world-save --extended --prepare --out dist/guide-planner
```

**Host status:** the stable tag builds the packs, but its test driver rejects the current Minecraft version. [Live checks](docs/field-guide.md#what-the-tests-establish) used a separate development host with input and lifecycle fixes. With a compatible host, press **G** alone in a world. Open **Redstone lamp** to step through a diagram. With the [Keeper add-on](tests/addons/keeper), that link offers two pages while **Quest hint** still opens the original step. Use **Tab** to search or **Esc** to close.

**Try the whole flow:** open **Quest hint**, advance a step, then press **F6** to pin it. Press **F7** for recipes, compare the ingredients and choose **Use recipe**. Add a note or personal materials, check rows, and press **F8** to save. **F9** returns to the exact step. The [Keeper add-on](tests/addons/keeper/notes.json) contributes another recipe without editing the original lesson.

The default notebook lasts until you close the guide. For [local world saves](docs/field-guide.md#local-projects), build with `--world-save`. The pinned SDK bundles that service with `WorldWrite`, so the default pack never requests it.

These are authored diagrams, not world reads. The [keyboard controls](docs/field-guide.md#controls) avoid a host issue where the camera follows pointer movement. Some accented glyphs display as question marks.

## Check scaling

Use [snapshot visitors](docs/library.md#visit-links-without-building-lists) to inspect links without copying whole branches. Run `blood --json bench benchmarks` and compare `allocs_per_iter` and `heap_bytes_per_iter` for 1, 64 and 1,000 siblings. The [catalog workloads](benchmarks/catalog.blood) separate construction from lookup. The [guide workloads](benchmarks/guide.blood) open the expected page and go Back. These are synthetic inputs, not a frame-rate test. [Measurement conditions](docs/perf-ledger.md).

## Versions and upgrades

[versions.json](versions.json) pins each new verification build to an exact Minecraft release, Marrow revision, host adapter, Blood compiler and set of mod versions. The manifests declare compatible SDK versions (`^0.3.2`), not instructions to upgrade an instance. The [Marrow registry](https://github.com/MarrowMC/registry/blob/main/runtime.json) names one latest Minecraft release and **no LTS yet**. Echo follows latest for features and at most one designated LTS for fixes. Archived releases are not LTS.

- **Stable** is the default. Set `MARROW_SDK` to a clean source checkout at [v0.3.3](https://github.com/MarrowMC/marrow/tree/cd43f16a0472d06d40f598b1420362775ab160c2). The verifier builds its own CLI from that revision. It does not install a runtime or change your default.
- **Nightly** requires `--channel nightly` or `MARROW_CHANNEL=nightly` and Blood 0.0.22. The flag overrides the environment. Use a clean development checkout, preferably separate from stable. The verifier pins its exact commit and generated SDK schema even if the SemVer matches stable. Changing channels does not change the Minecraft target. `--track lts` refuses until an LTS is designated.
- **Keep an existing world pinned.** Retain the pack, both lockfiles and its original source revisions. Build updates separately. Compare a copy of the save before any manual migration. Never point a newer Minecraft at the only copy of a world.

```sh
python3 scripts/versions.py dist/guide-planner/guide.clot
python3 scripts/versions.py dist/guide-planner/guide.clot --world /path/to/copied-world
python3 scripts/verify_guide.py --channel nightly --pack-only --out dist/nightly
```

For the first two commands use the original SDK checkout, compiler, channel and track. They read the existing build and optional world without changing them. The last command builds a separate instance; set `MARROW_SDK` to the desired development checkout first. [Compatibility checks and limits](docs/library.md#instance-pins) explain which mismatches they reject.

## Run the Minecraft proof

Use the [stable source checkout](#versions-and-upgrades) for pack verification. `--pack-only` builds, inspects and pins a pack. `--prepare` also writes scenarios and asks `marrow e2e --validate` to validate each launch independently. Neither mode claims a live pass. All commands require a fresh output location.

```sh
python3 scripts/verify_pack.py --case baseline --pack-only
python3 scripts/verify_pack.py --case reload --prepare --out dist/reload-test
python3 scripts/verify_pack.py --prepare --out dist/harbor
```

Omitting both flags requests live `mc-driver` verification. **The v0.3.3 driver rejects Minecraft 26.4.1.** For a [live run](docs/field-guide.md#live-prerequisites) use a compatible development checkout with `--channel nightly`. The verifier rebuilds the native runtime and Java host in a temporary checkout of that exact commit. It does not use previously built JARs or fall back to an older game.

The pack verifier tests each selected consumer against an isolated SDK once per invocation. With no `--case`, it runs seven [inspector](examples/inspector/report_tests.blood) cases and the independent Wayfinder case. The [inspector](examples/inspector/lib.blood) starts with just [two subjects](examples/inspector/assets/inspector/queries.json): a vanilla lamp and a contributor-defined route. It displays the discovered leaf paths and unresolved links, up to 12 HUD rows. Adding the [tides extension](tests/addons/tides) changes neither the subject list nor the target or consumer source. The [game scenario](tests/harbor.json) checks that the world loaded, the actual text nodes have nonzero bounds and the runtime reports zero traps and quarantined mods. Each live case retains its pack, scenario and screenshot. Pack-only runs omit the scenario and screenshots. Omit `--out` to run in disposable directories.

| Case | Expected observation |
| --- | --- |
| Baseline | The visual alternative reaches the lamp through the bell, named lesson step and guide. The quest hint takes a shorter path. |
| Reordered | Reverse the source list and the order of lesson entries. All leaf paths stay identical. |
| Missing | Remove the bell from the index and pack. The alternative names the missing bell; the quest hint is unchanged. |
| Restored | Restore the original bell. Both of its dependent links resolve without hand repair. |
| Extended | Add an independent cue to the same waypoint. Both cues are visible. |
| Mismatch | Ask for sound:cue version 2 against version 1. The cue itself is still visible, but the dependent pulse is flagged. |
| Reload | Keep the previous paths and show a reason after each rejected change. Recover in the same world. |
| Wayfinder | Follow two publishers’ markers, reject an invalid switch and keep the previous destination. |

The reload scenario uses Marrow’s `ConfigReload` hook. The test driver sets `inspector.catalog` to select named indexes already packaged as `inspector:<name>.json`. It starts at `catalog`, enables `tides`, rejects `broken` (malformed asset), `absent` (unreadable index) and `incomplete` (missing required route), then accepts `quiet` (optional cue absent) and restores `catalog`. The checks compare all expected HUD rows and the active or rejected status at each step. This is in-world replacement of **prepacked data**, not a filesystem watcher, a new binary load, or a call between independent native providers.

The inspector demonstrates relationships only. It does not play sounds, award quest credit or change the world.

## Check vanilla server observations

```sh
python3 scripts/verify_station.py --prepare --out dist/station-test
```

This builds the probe and checks its scenario, not the server. The earlier [server experiment](docs/server-observations.md) did not establish reliable redstone readings. That condition remains disabled; it cannot grant progress.

## Native provider limit

With the same pinned SDK, run `python3 scripts/probe_exports.py`. It compiles a [small provider](tests/waypoint) three times in a temporary directory. On the tested revision, declaring `waypoint.current` in `exports` changed the lockfile but produced a byte-identical dispatcher and pack. Adding a real shutdown hook changed all three. The script reports differences rather than treating changed output as proof of a working binding.

This rules out relying on the manifest export alone. The [network service](https://github.com/MarrowMC/marrow/blob/cd43f16a0472d06d40f598b1420362775ab160c2/packages/sdk/services_v2.blood#L470-L482) addresses players and servers; it does not identify a native provider to a local consumer. Echo needs a supported way to bind a versioned offer to its owning mod, read a changing value and invalidate the binding on unload or revocation. [Trial C](ROADMAP.md#0-prove-the-integration-boundary) stays open until the separate-mod test succeeds.
