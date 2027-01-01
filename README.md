# Echo

**Echo is the shared framework for in-game information and interfaces in [Marrow](https://github.com/MarrowMC/marrow) mods.** It’s a single library written in Blood. Mods and modpacks use it to help Minecraft players answer three questions: *What am I looking at? How does it work? What do I need to build it?*

**Echo 0.4.0 preview** · Minecraft 26.4.1 · Marrow 0.3.26 · Blood 0.0.29 · JDK 25

[Players](#install-a-player-pack) · [Pack authors](#make-your-first-card) · [Mod developers](#use-the-library) · [Contributors](#what-belongs-in-echo) · [Folder map](ARCHITECTURE.md#repository-layout) · [Roadmap](ROADMAP.md) · [Versions](#versions-and-upgrades)

**Use only what you need.** A mod can show a machine reading without a guidebook, or teach a building technique without adding quests. The [field guide](examples/fieldguide) is an example built with the same public API available to every mod. Adding [Echo](packages/echo) alone installs no controls or overlays and requests no game permissions.

## Start here

- **Playing?** [Install one field guide pack](#install-a-player-pack). In a world, press **H**, choose [**Presets**](docs/hud.md#choose-a-layout), then **In-Game Info** or **Block info (WAILA)**. Edit the draft and press **Apply**. Block info requires inspection. Press **G** to read the guide.
- **Writing a pack?** Choose **G → Write → Try example**. Edit the page and materials, check the preview, and **Copy JSON**. [Build your card](docs/field-guide.md#make-a-block-card).
- **Building a mod?** [Create the sample workspace](#use-the-library) and run its tests with Blood. No Minecraft or Marrow SDK needed for this first step.

## What works today

Open **Harbor signal** and step through a working lamp circuit. Rotate the stand, check one layer against your build and [pin a material list](docs/field-guide.md#local-projects) for the next time you play.

<a href="docs/screenshots/library.png"><img src="docs/screenshots/library.png" alt="Field guide open to the illustrated Harbor signal lesson" width="49%"></a> <a href="docs/screenshots/powered.png"><img src="docs/screenshots/powered.png" alt="Step two: a rotatable lamp stand, its parts and playback controls" width="49%"></a>

With [inspection enabled](docs/field-guide.md#block-inspection), aim at an oak log to see which way the grain runs. Open **About: Oak Log** to learn how to lay a beam. One [JSON card](examples/starter/woodshop/logs.json) supplies the explanation and grain labels.

[Customize the journal](docs/field-guide.md#change-the-journal-design) · [HUD editor](docs/field-guide.md#player-hud) · [Mod list](docs/field-guide.md#browse-mods) · [What the game tests establish](docs/field-guide.md#what-the-tests-establish)

| Feature | What you can do |
| --- | --- |
| [Block information](docs/field-guide.md#block-inspection) | Combine tips and live block properties from several authors. Open a related page or choose between explanations. |
| [Wiki and guided lessons](docs/field-guide.md#controls) | Search translated articles, read steps beside an embedded build, follow another author’s links in both directions, pause a diagram and return to the same place. |
| [Multiblock previews](docs/field-guide.md#inspect-a-build) | Turn a build, isolate a layer and check the visible blocks against a site. The same definition can supply a project checklist. |
| [Personal projects](docs/field-guide.md#local-projects) | Save a note, choose an authored recipe and check off materials. Checkmarks are yours, not an inventory scan. |
| [Heads-up display (HUD)](docs/field-guide.md#player-hud) | [Build panels](docs/hud.md) from up to 16 readings. Set conditions, rename rows and [share a preset](docs/hud.md#share-a-panel) without exporting live readings. |
| [Mods](docs/field-guide.md#browse-mods) | See installed versions and status. Open the settings screen a mod offers through Marrow. |
| [Reader settings](docs/field-guide.md#reader-settings) | Search options, change which details the guide shows, and reset individual choices before applying them. |
| [Rules and observations](docs/library.md#use-rules-without-minecraft) | Test a condition over time without a screen. Tell a real zero apart from a missing reading. |

## How mods build on each other

Echo gives each published piece a stable name. An add-on can refer to a block, a lesson step **or another add-on’s contribution**. Links follow the name, not a list position or translated title.

For example, [Harbor](examples/content/harbor/guide/signal.json) teaches players to power a redstone lamp. [Keeper](tests/addons/keeper/notes.json) adds a tip to the lamp and a third recipe to a lesson step without editing Harbor or Echo. The add-on’s [wiki links](docs/library.md#link-pages) also appear in reverse on the original pages. Players can still choose either original recipe. If Keeper disappears, a project that used its recipe keeps the materials and marks the recipe as missing.

## Make your first card

A single JSON file can supply an article, an inspection tip and a project checklist. Use the [in-game writer](docs/field-guide.md#write-a-card-in-game) or edit [woodshop/logs.json](examples/starter/woodshop/logs.json). From this checkout with Blood 0.0.29, try two sample states without Minecraft or Marrow:

```sh
blood run echo_index.main -- --preview examples/starter/woodshop/logs.json 'minecraft:oak_log[axis=y]' 'minecraft:oak_log[axis=x]'
```

Expect `Grain: Upright`, then `Grain: East / west`, both linked to the same article. Omit the states to list the page, labels and a suggested sample. [Build just your content](docs/field-guide.md#make-a-block-card) without the demo assets.

## Install a player pack

Already playing a modpack with the field guide? [Skip setup](#try-the-field-guide). Otherwise, get a trusted **guide.clot** built for your platform and its **PLAY.txt**. The pack already includes the Echo library. You do not need to compile it or put anything in `mods/`.

For this preview, install Prism Launcher, JDK 25 and the matching [Marrow 0.3.26 CLI and runtime](https://github.com/MarrowMC/marrow/releases/tag/v0.3.26). Close Prism, open a terminal in the unpacked folder, and use an **unused** instance name. Change `EchoGuide` below if it already exists:

```sh
marrow install --prism 26.4.1 --create --name EchoGuide --pack guide.clot
```

Launch the new instance in Prism and create a fresh world. Do not install over another modpack or an existing world. A build marked **Save** can persist your notebook and HUD. **WorldRead** adds inspection and survival readings. Neither is required to read or write a card.

## Try the field guide

The [illustrated journal](docs/field-guide.md#change-the-journal-design) and its [controls](docs/field-guide.md#controls) belong to the example, not the library. **G** and **H** are defaults you can change in Minecraft’s Key Binds screen. With the guide loaded in a world:

1. Press **G** to open the library. Use **Tab** to search or **Esc** to close. With `--inspect`, aim at a block before pressing **G** to see **About** when a page exists.
2. Open **Quest hint** and advance to **Step 2**. Use **Rotate** or **Layer** to inspect the lamp stand. Press **F6** to pin the step. Press **F7** to compare recipes, choose **Use recipe** and add a note. **F8** saves your list. **F9** returns to that step.
3. Press **H**, choose **Panels**, pick an empty position and choose **Time**. Rename a row or use **+ Reading** to add another. Choose **Apply**. [Build a conditional panel](docs/hud.md) or switch back to **Widgets** for the individual meters.
4. From the library, choose **Settings** or press **F8**. Try **Result details** to switch between page types, source IDs and no subtitle. **Apply** returns to your search.
5. Choose **Mods** or press **F9** in the library. Search by name, ID or version. **Settings** beside **Echo field guide** opens Marrow’s defaults for new guides. With [Mod Menu](https://github.com/MarrowMC/modmenu) installed, its title and pause buttons remain the only Mods entries there.

**By default, closing the guide clears its notebook and F8 overrides.** Marrow keeps mod defaults separately. The pack can independently enable crosshair inspection (`--inspect`, `WorldRead`) and [local world saves](docs/field-guide.md#local-projects) (`--world-save`, `Save`). Neither grants `WorldWrite`.

To build the example, use the [pinned SDK](#versions-and-upgrades) and a fresh folder for each command. `--extended` adds Keeper. These commands build or validate packs; they do not install them or launch Minecraft. See [live prerequisites](docs/field-guide.md#live-prerequisites) to run the game checks.

```sh
blood run echo_verify.main -- guide --pack-only --out dist/guide-test
blood run echo_verify.main -- guide --extended --pack-only --out dist/guide-extended
blood run echo_verify.main -- guide --inspect --extended --prepare --out dist/guide-inspection
blood run echo_verify.main -- guide --world-save --extended --prepare --out dist/guide-planner
```

## Use the library

From the checkout, with the pinned Blood compiler:

```sh
blood run echo_verify.main -- starter --out dist/echo-starter
```

Open the new folder. Run `blood test` and `blood run workshop.main`. The [workshop](examples/workshop/src/main.blood) prints a valid card; its [consumer tests](examples/workshop/tests/first_tests.blood) publish an add-on page and a conditional gauge. This command copies the tested source and library, never overwrites a project, and does not install a game mod.

Add [packages/echo](packages/echo) to your Blood workspace and declare `Dep { name: "echo", caps: [] }` in the [consuming package](tests/reader/package.blood). Follow the [library reference](docs/library.md#use-the-library) or the [0.2.x migration guide](docs/library.md#upgrading-from-02x). The library runs without Minecraft, a renderer or filesystem access.

The [sailing example](examples/research) uses Echo’s rules without any interface. It needs wind of at least 12 knots for three consecutive ticks at the same stop. Changing stops or missing a reading breaks the streak. The sample meets the condition on tick 7.

```sh
blood run research.main -- examples/research/voyage.json
```

To [define new behavior](docs/library.md#define-an-extension), supply the data format, validation and logic in your mod. The [kiln alarm](tests/reader/core/extension_tests.blood) defines its own temperature rule and display. Today that code must be built into the consuming mod. A link to public content grants no access to private state. [Calling code in a separately loaded mod](#native-provider-limit) remains an open problem.

## Build a mod interface

Use [panels](docs/library.md#place-a-panel) to fit a screen or overlay around reserved space. Use [signals and HUD profiles](docs/library.md#share-a-live-value) to share a measurement and remember a player’s layout even when a widget provider is absent. The [field guide](examples/fieldguide/src/reader/layout.blood) and [inspector](examples/inspector/src/report.blood) share placement rules, not a required visual style.

Use the [mod directory](docs/library.md#list-mods-and-open-settings) to search a host snapshot and check a settings request after a reload. The directory does not write configuration or require game permissions. [Marrow owns the settings screen](ARCHITECTURE.md#settings-and-menu-ownership); Echo supplies a schema and adds no title or pause button.

**Try settings in your own mod.** The [inspector example](docs/library.md#settings-in-a-second-mod) validates a number and a catalog name together. Row spacing changes immediately; the catalog changes on the next launch. Build its opt-in version with the [pinned SDK](#versions-and-upgrades):

```sh
blood run echo_verify.main -- pack --case settings --prepare --out dist/inspector-demo
```

The staged source is in `dist/inspector-demo/settings/mods`. This variant uses Marrow’s mod configuration, not a new hotkey or a required settings screen. The seven normal inspector cases still need no save permission.

## What belongs in Echo

**Echo provides the parts that mods can share.** Mods define behavior, packs supply content and defaults, and players choose what to display. For example, Echo knows how to position a widget; the mod decides what it shows.

[Responsibilities in the Marrow suite](ARCHITECTURE.md#where-the-boundaries-go):

- **Marrow** loads mods, controls permissions and provides game data, drawing, input, storage and [schematic file formats](docs/library.md#use-a-marrow-schematic). Echo turns the decoded blocks into a build that other mods can inspect.
- **Vessel** focuses on game performance. Echo still has to [measure its own costs](#check-scaling).
- **EBI (Enough Bloody Items)** will own item and recipe browsing. A browser can already [find builds by subject](docs/library.md#publish-a-blueprint) without a guide or separate registration. EBI itself is not connected yet.

Before adding a feature:

- **Can another mod use it without the field guide?** Put shared logic in Echo. Keep specific content, controls and visual choices in the mod or pack.
- **What happens when a dependency disappears?** Preserve player work, explain missing information and never silently substitute a different source.
- **Can someone reproduce it?** Exercise the public API from [outside the library](tests/reader), including a failure case. Verify in-game claims in Minecraft. Keep tested behavior here and proposals on the [roadmap](ROADMAP.md).

### What is still planned

The [settings API](docs/library.md#edit-settings) supports read-only and restart-required options. Each example owns its preferences. The [Mods browser](docs/field-guide.md#browse-mods) lists the packages Marrow has loaded and opens a participating mod’s settings through the host. Custom menus, hotbars and loading screens are still [planned](ROADMAP.md#shared-interface-foundation).

The [longer-term goals](ROADMAP.md#expansion-without-a-second-framework) include in-world ghost blocks, an in-game editor, a questbook, team projects and production planning. The guide draws isometric models and diagrams; it doesn’t assemble or activate a machine. A quest hint opens a page; it doesn’t award progress. [Server-verified quest credit](docs/server-observations.md) is still open.

## Check a change

Start with the [folder map](ARCHITECTURE.md#repository-layout). Shared behavior lives in [packages/echo/src](packages/echo/src), the game clients in [examples](examples), and public API checks in [tests/reader](tests/reader). Keep implementation under `src/` and package tests under `tests/`.

Use the [architecture atlas](ARCHITECTURE.md#explore-the-code) to find where a change belongs, which files depend on it and which tests exercise it. The [setup editor example](ARCHITECTURE.md#responsibilities-inside-one-project) separates reusable geometry from the guide, future browser and game renderer.

Use [Blood](https://blood-lang.org) with Clang 16+ and Git. The [workspace](workspace.blood) pins the compiler. From the repository root:

```sh
blood check
blood test
blood test --release
blood lint
blood run echo_verify.main -- audit
```

[GitHub Actions](.github/workflows/verify.yml) runs `blood test`, including the checkout audit, on pull requests, merge queues, pushes to main and tags. Run it manually from the Actions tab for a branch without a PR. A new PR update cancels the previous check for that PR, not a different PR or a deliberate rerun.

For the fastest feedback on a documentation or release change, run just the last command. The [native verifier](tools/echo_verify) checks pins, manifests, local links and command examples. The full test suite also exercises indexing, staging, rejected inputs and simulated launches. Neither requires Python, Minecraft or a Marrow checkout.

For repeated use, compile once with `blood build echo_verify.main --release -o echo-verify`. Then run `./echo-verify audit` or pass any subcommand below to that binary. Rebuild after changing Echo or its tools. [Timings and cache behavior](docs/perf-ledger.md#verification-cost).

### Test a mod without Minecraft

For a library change, run the Blood checks above. For a client change, point `MARROW_SDK` at the [pinned source checkout](#versions-and-upgrades) and run one of these:

```sh
blood run echo_verify.main -- check --client fieldguide --incremental
blood run echo_verify.main -- check --incremental
```

Both run Marrow’s strict wiring and asset checks on the staged SDK before compiling. The first command checks just the field guide. The second tests and lints the guide, inspector and station together in **one temporary SDK**. Wayfinder stays internal: select it explicitly with `--client wayfinder`. These are real Blood tests using Marrow’s simulator. No Java host, game, display, pack or save is needed.

`--incremental` reuses compiler data, not test verdicts or a staged copy of your sources. The verifier runs `blood load .` under the cache lock to bind the current SDK before running tests. Omit it for a private, cold check. Use [pack verification](#run-the-minecraft-proof) for compiled grants and assets, and a live client only for behavior the simulator cannot show.

### Check scaling

[Blueprint benchmarks](benchmarks/src/blueprint.blood) read a 32-block window from small and million-block models. The separate [scale probe](benchmarks/src/blueprint_scale.blood) uses one million distinct offers and one million uncompressed cells. Run `blood run benchmarks.blueprint_scale --release` explicitly; it is not part of ordinary CI.

Run `blood --json bench benchmarks` and compare `allocs_per_iter` and `heap_bytes_per_iter`. The [catalog](benchmarks/src/catalog.blood) and [guide](benchmarks/src/guide.blood) workloads vary owned selection and navigation across 1, 64 and 1,000 siblings. Borrowed lookup uses 1,000. The [inspection workload](benchmarks/src/inspection.blood) separates provider setup from reading long labels. The [HUD workload](benchmarks/src/hud.blood) compares a three-widget layout with a full profile. [Edit workloads](benchmarks/src/edits.blood) measure typing, saving a checkmark and rejecting a write. These are synthetic inputs, not a frame-rate test. [Measurement conditions](docs/perf-ledger.md).

## Versions and upgrades

[versions.json](versions.json) pins each new verification build to an exact Minecraft release, Marrow revision, host adapter, Blood compiler and set of mod versions. The manifests declare compatible SDK versions (`^0.3.26`), not instructions to upgrade an instance. The [Marrow registry](https://github.com/MarrowMC/registry/blob/main/runtime.json) names one latest Minecraft release and **no LTS yet**. Echo follows latest for features and at most one designated LTS for fixes. Archived releases are not LTS.

- **Stable** is the default. Set `MARROW_SDK` to a clean source checkout at [v0.3.26](https://github.com/MarrowMC/marrow/tree/62cfe63cf2b5819fadf034c956edc7299b90c1a7). The verifier builds its own CLI from that revision. It does not install a runtime or change your default.
- **Nightly** requires `--channel nightly` or `MARROW_CHANNEL=nightly` and Blood 0.0.29. The flag overrides the environment. Use a clean development checkout, preferably separate from stable. The verifier pins its exact commit and generated SDK schema even if the SemVer matches stable. Changing channels does not change the Minecraft target. `--track lts` refuses until an LTS is designated.
- **Keep an existing world pinned.** Retain the pack, both lockfiles and its original source revisions. Build updates separately. Compare a copy of the save before any manual migration. Never point a newer Minecraft at the only copy of a world.

```sh
blood run echo_verify.main -- versions dist/guide-planner/guide.clot
blood run echo_verify.main -- versions dist/guide-planner/guide.clot --world /path/to/copied-world
blood run echo_verify.main -- guide --channel nightly --pack-only --out dist/nightly
```

For the first two commands use the original SDK checkout, compiler, channel and track. They read the existing build and optional world without changing them. After all checks pass, `versions` lists what the pack contains, such as `echo@0.4.0` and `fieldguide@0.4.0`. This is a list of packaged versions, not a claim that each mod is running. The last command builds a separate instance; set `MARROW_SDK` to the desired development checkout first. [Compatibility checks and limits](docs/library.md#instance-pins) explain which mismatches they reject.

**Faster local rechecks:** add `--incremental` to a pack recheck, `--pack-only` or `--prepare` in a trusted checkout. Blood reuses compiler data, not the CLI executable. The verifier still checks the SDK revision and inspects each pack. Live runs require fresh builds.

The first run fills `.blood/verification/`. Competing builds use a private database. To reclaim space or clear an interrupted build’s claim, remove that ignored directory only when no verification is running.

## Run the Minecraft proof

Use the [stable source checkout](#versions-and-upgrades) for pack verification. `--pack-only` builds, inspects and pins a pack. `--prepare` also writes scenarios and asks `marrow e2e --validate` to validate each launch independently. Neither mode claims a live pass. All commands require a fresh output location.

```sh
blood run echo_verify.main -- pack --case baseline --pack-only
blood run echo_verify.main -- pack --case reload --prepare --out dist/reload-test
blood run echo_verify.main -- pack --prepare --out dist/harbor
```

Omitting both flags requests [live `mc-driver` verification](docs/field-guide.md#live-prerequisites) on the pinned release by default. The verifier rebuilds the native runtime and Java host in a temporary checkout of that exact commit. It does not use previously built JARs or fall back to an older game.

The verifier calls the [Blood indexer](tools/echo_index) in-process and tests each selected consumer against an isolated SDK once per invocation. It runs seven [inspector](examples/inspector/tests/report_tests.blood) cases by default. Use `--case` for one case or `--include-wayfinder` to add the [internal stress test](tests/wayfinder/README.md) as a separate pack.

<details>
<summary>What the seven inspector cases check</summary>

The [inspector](examples/inspector/src/report.blood) starts with just [two subjects](examples/inspector/assets/inspector/queries.json): a vanilla lamp and a contributor-defined route. It displays the discovered leaf paths and unresolved links, up to 12 HUD rows. Adding the [tides extension](tests/addons/tides) changes neither the subject list nor the target or consumer source. The [game scenario](tests/harbor.json) checks that the world loaded, the actual text nodes have nonzero bounds and the runtime reports zero traps and quarantined mods. Each live case retains its pack, scenario and screenshot. Pack-only runs omit the scenario and screenshots. Omit `--out` to run in disposable directories.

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

The inspector demonstrates relationships only. It does not play sounds, award quest credit or change the world.

</details>

## Check vanilla server observations

```sh
blood run echo_verify.main -- station --prepare --out dist/station-test
```

This builds the probe and checks its scenario, not the server. In the [Marrow 0.3.7 station test](docs/server-observations.md#marrow-037-baseline), the signal changed with the lamp but stayed positive when vanilla reported the location was not loaded. The verifier flags this stale result and keeps the server markers. Echo does not award quest credit.

## Native provider limit

With the same pinned SDK, run `blood run echo_verify.main -- exports`. It compiles a [small provider](tests/waypoint) three times in a temporary directory. On Marrow 0.3.7, declaring `waypoint.current` in `exports` changed the lockfile but produced a byte-identical dispatcher and pack. Adding a real shutdown hook changed all three. The script reports differences rather than treating changed output as proof of a working binding.

That test only covers manifest exports. Marrow 0.3.26 also exposes [local service calls](https://github.com/MarrowMC/marrow/blob/62cfe63cf2b5819fadf034c956edc7299b90c1a7/packages/sdk/services_v2.blood#L1049-L1068). [Trial C](ROADMAP.md#0-prove-the-integration-boundary) stays open until two separately built mods demonstrate verified provider identity, delivery and revocation.
