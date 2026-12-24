# Echo

Echo is a Blood library for [Marrow](https://github.com/MarrowMC/marrow). A pack author can link an article to a block, attach a hint to a named lesson step, or add a second explanation without changing the original mod.

| Package | What it provides | Depends on |
| --- | --- | --- |
| [`echo`](packages/echo) | Typed links, catalog replacement, observations and local rules | Blood only |
| [`echo_guide`](packages/guide) | Localized search, navigation and captioned playback | `echo` |
| [`echo_plan`](packages/plan) | Pinned steps, notes and material checklists | `echo` |

All three libraries run without Minecraft. The [field guide](examples/fieldguide) and its [optional planner](examples/planner) use the same APIs available to other mods. This is a preview, not a stable SDK or a server-authoritative quest system.

[Library reference](docs/library.md) · [Write a page](docs/field-guide.md#add-a-page) · [Architecture](ARCHITECTURE.md) · [Roadmap](ROADMAP.md)

## Use the library

With Blood 0.0.19, run from the repository root:

```sh
blood check
blood test
blood test --release
blood lint
blood run research.main -- examples/research/voyage.json
```

Start with the [standalone reader](examples/reader) or [catalog example](docs/library.md#use-the-library). The [research example](examples/research) evaluates a sailing rule without a book or renderer.

## Try the field guide

Use the [pinned Marrow environment](#run-the-minecraft-proof) and a fresh output directory for each run. Add `--pack-only` to build and inspect `guide.clot` without launching Minecraft.

```sh
python3 scripts/verify_guide.py --out dist/guide-test
python3 scripts/verify_guide.py --extended --out dist/guide-extended
python3 scripts/verify_guide.py --planner --out dist/guide-planner
```

Press **G** alone in a world. Open **Redstone lamp** to step through a diagram. With the [Keeper add-on](tests/addons/keeper), that link offers two pages while **Quest hint** still opens the original step. Use **Tab** to search or **Esc** to close.

**Local projects are opt-in.** In the planner build, press **F6** on a page, enter a note or materials and press **F8**. From the library, **F6** opens the first pin. Use the header arrows to select a project, then **F9** to resume its exact step. The pinned SDK bundles saves with `WorldWrite`. The default pack never requests it. See [storage and controls](docs/field-guide.md#local-projects) before enabling it.

These are authored diagrams, not world reads. The [keyboard controls](docs/field-guide.md#controls) avoid a host issue where the camera follows pointer movement. Some accented glyphs display as question marks.

## Check scaling

Run `blood --json bench benchmarks` for [the public workloads](benchmarks/catalog.blood). Compare `allocs_per_iter` and `heap_bytes_per_iter` for 1, 64 and 1,000 siblings. The named lookup returns a single owned reference. The borrowed variants use a prebuilt snapshot; the publication case includes construction and sorting. These are synthetic inputs, not a frame-rate test. [Measurement conditions](docs/perf-ledger.md).

## Run the Minecraft proof

The tested game target is **Minecraft 26.1.2** with [Marrow 8785430](https://github.com/MarrowMC/marrow/tree/878543009f75bec9fffcde638245b9ca04215293), Blood 0.0.19 (834b4810), JDK 25 and a provisioned Prism installation on Linux ARM64. Use that revision, not Marrow’s newer 26.4.1 branch. Python 3.10+ stages and verifies fixtures; the libraries and UI are Blood.

Set `MARROW_SDK` to an absolute path to a built Marrow checkout containing `dist/marrow`, the runtime shared library and host JARs. Set `MARROW_PRISM_DIR` to the Prism data root and `MARROW_JDK25_HOME` to the JDK. A headless run uses `xvfb-run`. The tested ARM installation used the compatible system OpenAL override via `-Dorg.lwjgl.openal.libname`; this is a local JVM setting, not an Echo dependency.

```sh
# Compile and inspect only; does not boot the game.
python3 scripts/verify_pack.py --case baseline --pack-only

# Exercise six catalog switches in one client, including rejected updates.
python3 scripts/verify_pack.py --case reload --out dist/reload-test

# Run all seven scenarios. Use a new output path for each run.
python3 scripts/verify_pack.py --out dist/harbor
```

The [inspector](examples/inspector/lib.blood) starts with just [two subjects](examples/inspector/assets/inspector/queries.json): a vanilla lamp and a contributor-defined route. It displays the discovered leaf paths and unresolved links, up to 12 HUD rows. Adding the [tides extension](tests/addons/tides) changes neither the subject list nor the target or consumer source. The [game scenario](tests/harbor.json) checks that the world loaded, the actual text nodes have nonzero bounds and the runtime reports zero traps and quarantined mods. Each live case retains its pack, scenario and screenshot. Pack-only runs omit the scenario and screenshots. Omit `--out` to run in disposable directories.

| Case | Expected observation |
| --- | --- |
| Baseline | The visual alternative reaches the lamp through the bell, named lesson step and guide. The quest hint takes a shorter path. |
| Reordered | Reverse the source list and the order of lesson entries. All leaf paths stay identical. |
| Missing | Remove the bell from the index and pack. The alternative names the missing bell; the quest hint is unchanged. |
| Restored | Restore the original bell. Both of its dependent links resolve without hand repair. |
| Extended | Add an independent cue to the same waypoint. Both cues are visible. |
| Mismatch | Ask for sound:cue version 2 against version 1. The cue itself is still visible, but the dependent pulse is flagged. |
| Reload | Keep the previous paths and show a reason after each rejected change. Recover in the same world. |

The reload scenario uses Marrow’s `ConfigReload` hook. The test driver sets `inspector.catalog` to select named indexes already packaged as `inspector:<name>.json`. It starts at `catalog`, enables `tides`, rejects `broken` (malformed asset), `absent` (unreadable index) and `incomplete` (missing required route), then accepts `quiet` (optional cue absent) and restores `catalog`. The checks compare all expected HUD rows and the active or rejected status at each step. This is in-world replacement of **prepacked data**, not a filesystem watcher, a new binary load, or a call between independent native providers.

The example demonstrates relationships only. It does not play sounds, award quest credit or change the world.

## Check vanilla server observations

```sh
python3 scripts/verify_station.py --out dist/station-test
```

This separate probe uses the same environment as the Minecraft proof. It runs SDK controls, then manipulates a lamp **only in a disposable world**. It verifies both vanilla server conditions and what a Blood mod actually sees. On the pinned host, server chunk events worked, but the raw SDK fields did not distinguish a powered lamp from an unpowered lamp or an unloaded chunk. A passing run reproduces that limitation; it does not grant gameplay progress. [Evidence, scope and the required host contract](docs/server-observations.md).

## Native provider limit

With the same built SDK, run `python3 scripts/probe_exports.py`. It compiles a [small provider](tests/waypoint) three times in a temporary directory. On the tested revision, declaring `waypoint.current` in `exports` changed the lockfile but produced a byte-identical dispatcher and pack. Adding a real shutdown hook changed all three. The script reports differences rather than treating changed output as proof of a working binding.

This rules out relying on the manifest export alone. The [network service](https://github.com/MarrowMC/marrow/blob/63d009622fa0832c53bb634bf18d8c620ac2dc68/packages/sdk/services_v2.blood#L473-L485) addresses players and servers; it does not identify a native provider to a local consumer. Echo needs a supported way to bind a versioned offer to its owning mod, read a changing value and invalidate the binding on unload or revocation. [Trial C](ROADMAP.md#0-prove-the-integration-boundary) stays open until the separate-mod test succeeds.
