# Echo implementation roadmap

**Echo is one Blood library for in-game information and interfaces.** The first playable path is **inspect a block, understand it, plan the build, come back later**. The [field guide](docs/field-guide.md) demonstrates that path. Installing the library alone adds no screen, rule or shortcut.

## Current results and next work

**30 December 2026** · Echo 0.4.0 preview · Minecraft 26.4.1 · Blood 0.0.29

[PR #16](https://github.com/MarrowMC/echo/pull/16) moved new builds to Marrow 0.3.25. The [local build](versions.json) targets 0.3.26. This is not a published release.

A tick covers only the behavior described. Checked work is in [main at 26d3786](https://github.com/MarrowMC/echo/tree/26d3786b9989728089b566391db53d8da0441797) unless marked **Local** (tested, not merged). Open **Marrow** items need a host capability or proof on that host. Tasks vary in size; the count is not a completion percentage.

**Review point:** [settings and menu ownership](ARCHITECTURE.md#settings-and-menu-ownership) now follow Marrow and Mod Menu. Keep quest credit disabled until a [server reading](docs/server-observations.md) proves when and where it was sampled.

[Library](#0-prove-the-integration-boundary) · [Player journey](#2-deliver-one-playable-experience) · [HUD and menus](#shared-interface-foundation) · [Authoring](#3-let-another-author-rebuild-the-example) · [Multiplayer](#4-make-shared-worlds-and-updates-dependable) · [Release](#5-release-the-library-on-evidence) · [Longer term](#expansion-without-a-second-framework)

## Release path

The library preview can stand on its own. The [starter integration](docs/field-guide.md#what-the-tests-establish) has been exercised on Minecraft Java Edition through Marrow 0.3.7. A playable alpha needs **earned progress**, not just a quest hint. The author preview needs a second author to rebuild the example. The shared-world beta needs a dedicated server and two clients. A stable release needs the relevant compatibility proofs, not every advanced planner. See [design and responsibilities](ARCHITECTURE.md#where-the-boundaries-go).

## 0. Prove the integration boundary

- [x] **A. Link Blood code.** Use [one dependency](packages/echo/marrow.blood) from an outside package with no game, files, UI, permissions or tick hooks. Run [research](examples/research) without a book.
- [x] **B. Combine data.** Let an author target a public block or route, then let another author extend that contribution without changing the original mod or Echo.
- [x] Resolve the [Harbor step, bell and visual alternative](examples/content) in the inspector. Reorder them, remove and restore an add-on, add a new one and detect the wrong version. This proves links, not sound playback.
- [x] Define a [kiln alarm](tests/reader/core/extension_tests.blood) outside Echo. Bind the chosen data once and let the linked mod validate, evaluate and present it.
- [x] Keep [Wayfinder](tests/wayfinder/README.md) an opt-in internal stress test. It uses the public API, keeps the old marker on a bad edit and stays out of normal packs and public examples.
- [ ] **Marrow:** **C. Connect running mods.** Read a changing waypoint from a separately built provider selected only by the pack. No duplicate data, shared globals, provider import or rebuild. [Manifest exports alone are insufficient](README.md#native-provider-limit).
- [ ] **Marrow:** authenticate that provider, its permissions and its lifetime. Reject a different owner claiming the same name and discard late replies after unload or revocation.

## 1. Publish the smallest useful library

- [x] Give each public definition a publisher, stable name, kind and version. Link to named parts rather than row numbers or translated labels.
- [x] [Import bounded assets](packages/echo/src/assembly/pack.blood), reject wrong publishers and duplicates, and explain missing, circular or mismatched links with [source diagnostics](packages/echo/src/core/diagnostics.blood).
- [x] [Index links](packages/echo/src/core/snapshot.blood) in both directions. Keep every compatible annotation in a stable order; require a choice when exclusive offers compete.
- [x] [Prepare and swap a catalog](packages/echo/src/core/session.blood) with its consumer state. Keep the old one on failure and reject work requested against an older revision.
- [x] Switch between prepacked indexes [inside the inspector](examples/inspector/src/reload.blood). This is not a general file watcher or a live code reload.
- [ ] Let packs hide or replace permitted fields explicitly. Explain which layer won, reject competing edits and never grant new authority through an override.
- [ ] Extend matching beyond names and versions to declared units, side, scope, clock and allowed conversions. Never treat two numbers as interchangeable by default.
- [ ] Make an update retire subscriptions, playback resources and old permissions at a defined frame or tick boundary, including during an active lesson.

## 2. Deliver one playable experience

### Block information

- [x] Enable [Waila-style inspection](docs/field-guide.md#block-inspection) per pack. Read the actual crosshair and one loaded block, show its name and ID, and clear the card when the target disappears.
- [x] Combine tips and live state properties from several authors. Respect the pack’s detail limit and the player’s visibility, position and scale.
- [x] Open the matching article from the visible card, offer a choice when appropriate and omit the link when there is no article.
- [ ] Let other mods supply live machine, entity or item details through approved sources, with source, freshness and missing-data explanations. Never expose private inventory by default.

### Wiki and guided lessons

- [x] [Search translated articles](examples/fieldguide) by name, words and captions. Restore the previous search, highlight and paused frame with Back.
- [x] Reach the same named lesson from a block, translated search or hint. Keep a topic chooser distinct from a cleared search.
- [x] Play [captioned 2D diagrams](packages/echo/src/features/guide/playback.blood), pause, step, seek and replay without changing the world.
- [x] [Link articles, lessons and other authors’ pages](docs/library.md#link-pages). Show automatic backlinks, keep the paused step on return and flag missing pages in preview.
- [x] **Local:** [Write a page in named sections](docs/library.md#write-sections): headings, text, bullets, steps, notes and embeds. Translate them by name, fill in a mod’s own values and return to the section being read.
- [x] **Local:** [Draw an embedded build](examples/fieldguide/src/reader/sections.blood) inside a page. Keep the text and the link of a recipe or another subject the guide cannot draw.
- [ ] Draw embedded recipes and scenes, and pin a project to a section rather than only a diagram step.
- [ ] Open a page from an inventory slot. Keep browsing usable without EBI or a website.
- [ ] Translate controls and disclose fallback languages. Check accents, clipping, keyboard focus and readable scaling in actual frames, not just text labels.
- [x] Show [layered multiblock previews](docs/field-guide.md#inspect-a-build) in a guide frame using the public build API.
- [ ] Add isolated game models, annotations and camera tracks with reduced motion and a readable diagram fallback.
- [ ] Let a third party add an interactive checkpoint or scene track. Seek from a checkpoint and close the preview without changing the camera, world or progress.

### Personal projects

- [x] [Pin an article or named step](docs/field-guide.md#local-projects), add a note and manual materials, check rows, resume the exact step or confirm removal. No quest required.
- [x] Compare authored recipes and keep the selected version, quantities and marks. Flag missing or changed recipes rather than silently substituting another.
- [x] Keep the default notebook temporary. With opt-in local saves, restore the project and HUD after a clean restart in the same world and profile, without world-write access.
- [x] Protect the last accepted document on invalid input, rejected writes and profile changes. An unreadable document is not an empty one.
- [ ] Pin a physical location separately from a page. Distinguish a place, an individual machine and a production line when replacing or moving blocks.
- [ ] Add dependent tasks, assignees and shared projects with explicit sharing. Keep private notes local and resume unfinished work across sessions.

### Rules, quests and research

- [x] [Evaluate thresholds and durations](packages/echo/src/features/rules/rules.blood) without a screen. Use the author’s definition of identity and keep progress independent for each use.
- [x] [Distinguish zero, a missing tick and an unsupported source](tests/reader/rules/observation_tests.blood). Ignore duplicates and retire a lost source. These are controlled inputs, not server credit.
- [x] Show a quest hint as a link to a lesson. Opening it cannot complete a quest.
- [x] [Compare numbered station readings](docs/server-observations.md#marrow-037-baseline) with independent vanilla checks. Keep the markers on failure. The verifier catches a stale positive; it does not repair the source.
- [ ] **Marrow:** supply one trustworthy server tick, world, dimension, position and measurement or absence together. Do not load a chunk just to check it.
- [ ] Run the rule with all screens closed, record one durable milestone and derive the next article unlock from it. Show current state, earned history and unfinished plans separately after reconnecting.
- [ ] Build an optional questbook with chapters, branches, prerequisites, discovery, tracking and explanations. Support more than four prerequisites; reject circular requirements without banning wiki links.
- [ ] Prove a separate research or reputation system can reuse those conditions and milestones with its own UI, progression and reward policy.

### One exact rule to test

A pack, not Echo, asks for **positive power at the same station for 100 consecutive server ticks**. The station is a saved world, dimension and position. Repeat these controls with the server adapter before enabling credit.

| Test input | Required result |
| --- | --- |
| Qualifying ticks 1–99, including a repeat of tick 99 | Still 99; nothing earned |
| Tick 100 also qualifies | Exactly one milestone and one article unlock |
| Tick 100 is zero, absent or from another station | No completion; distinguish an observed failure from missing evidence |
| Tick 100 is missing; ticks 101–200 qualify | Complete at 200, not 101 |
| Provider changes after 99; its predecessor reports 100 | Discard the old report and start fresh unless continuity is independently proven |
| Client claims success or an author replays a preview | No change to server progress |
| Stop after saving the milestone but before displaying the unlock | Reconstruct access on restart |
| Reconnect, replay the last tick and break the circuit | No duplicate award; show inactive power without revoking earned history |

## Shared interface foundation

### HUD and live information

- [x] [Position panels](packages/echo/src/base/layout.blood) around reserved space, stack widgets and omit anything that cannot fit. Exercise tiny screens, odd sizes and resizes.
- [x] Share a [typed reading](packages/echo/src/features/ui/signal.blood) across displays in a frame. Show frame intervals, a timer, optional block details and a saved checklist tally in the example.
- [x] [Edit a HUD](docs/field-guide.md#player-hud) by mouse or keyboard. Show, hide, move, scale, reset, apply or cancel a widget. Keep overrides for temporarily absent publishers.
- [x] Keep passive widgets out of gameplay input and hide them behind vanilla screens or a hidden HUD. Leave focus and input ownership to the active editor.
- [x] [Compose information panels](docs/hud.md) from exact readings, custom captions, gauges and visibility conditions. Share a save with independent widgets.
- [ ] Add editable text expressions and item/effect rows, including an explicit missing-data policy and limits on expression work.
- [x] **Local:** [Choose In-Game Info or Block info](docs/hud.md#choose-a-layout), customize either draft and use both together without overwriting a saved panel.
- [x] Start a player panel from [a capability-aware preset](docs/hud.md#start-from-a-preset) and customize it using the same draft.
- [x] **Local:** [Share one panel](docs/hud.md#share-a-panel) as JSON. Publish presets from Blood or pack files, choose between publishers and keep the player’s copy independent.
- [ ] Let mods and packs supply reusable widgets, themes and multi-panel layouts. Test competing widgets and returning publishers without erasing player overrides.

### Settings and controls

- [x] [Search and edit a settings draft](docs/library.md#edit-settings) by stable key. Keep filtered edits, support read-only and restart notices and preserve the draft on rejection.
- [x] Change the [guide’s own settings](docs/field-guide.md#reader-settings) and return to the same search. Check session reset and opt-in world persistence after relaunch.
- [x] [Edit a number and a startup catalog](docs/library.md#settings-in-a-second-mod) in the independent inspector. Reject invalid batches, apply spacing live and load the chosen catalog on relaunch.
- [x] [Register the guide and HUD actions in Minecraft Key Binds](examples/fieldguide/src/client/controls.blood). Verify conflict, unbind, remap, reset and restart persistence without an Echo key file.
- [x] [Exercise desktop input](docs/field-guide.md#native-input-check) through the game. Keep camera movement, movement keys, attack and hotbar scrolling out of the world while the guide owns the screen.

### Menus and vanilla screens

- [ ] Compose reusable controls, navigation, dialogs and accessible focus order. Always leave a working route back to vanilla when a theme or plug-in fails.
- [ ] Let packs replace the title and pause menus and let a mod build a custom screen using the same controls as Echo.
- [x] **Local:** [List the mods and libraries in a verified pack](README.md#versions-and-upgrades) with their exact versions. This offline report does not identify active mods or grant settings access.
- [x] **Local:** [Browse the live mod list](docs/field-guide.md#browse-mods) and open Marrow’s built-in settings. The same `content.CfgSchema` supplies F8 overrides. Mod Menu owns the title and pause entries.
- [x] **Local:** Open a separately compiled Mod Menu from the guide, return to the same search and edit native defaults in Minecraft. The SDK simulator also checks denied requests, disabled providers and interrupted input.
- [ ] Verify a provider failure and recovery in Minecraft, including a server-owned setting on a remote connection.
- [ ] **Marrow:** customize the hotbar presentation while Minecraft retains inventory, selection and gameplay behavior.
- [ ] **Marrow:** support world selection and creation, server lists, connecting, joining, disconnects and errors. Test cancellation without losing the previous screen.
- [ ] **Marrow:** show genuine generation and loading phases, optional map visuals and reduced motion. Show an unknown duration rather than inventing progress.

## 3. Let another author rebuild the example

### Content and pack tools

- [x] Start with [one JSON card](examples/starter/woodshop/logs.json) for an article, a block detail or both. Infer the block when appropriate and keep its identity separate from the generated parts.
- [x] [Write a block card in game](docs/field-guide.md#write-a-card-in-game), preview it as you type, add materials and copy validated JSON. Reopen the recipe as a project.
- [x] [Start a standalone Blood project](README.md#use-the-library) from the tested workshop without the game or SDK.
- [x] [Preview a sample offline](tools/echo_index) and validate through the same reader and block rules used in game. Report errors in the author’s field names.
- [x] Build a card or publisher folder without the sample atlas or shortcuts. Add [Keeper](tests/addons/keeper) articles, tips and a recipe without editing the original guide.
- [x] [Preview several block states](https://github.com/MarrowMC/echo/pull/8) in argument order with one catalog load. Stop on bad input without losing earlier output.
- [ ] Author localized Markdown, link named steps, embed scenes or recipes and compose conditions from registered operations without writing Blood.
- [ ] Package a parameterized template. Use it twice with separate progress and let another author add a representation without copying the original.
- [ ] Have a new pack maker build and repair a second lesson and milestone from the published instructions alone. Validate before activation and preserve the last working revision.

### Echo Studio

- [ ] Build the in-game inspector, document preview, timeline editing, validation, undo, redo and export on the same public library. No additional required mod.
- [ ] Let a third party add a control with an accessible fallback. Preserve unknown data, references, locale keys and IDs when that control is missing.
- [ ] Verify equivalent behavior from text, visual editing and Blood builders. Reject stale drafts and prove a preview has its own clock and cannot earn rewards.
- [ ] Extend visual authoring to quest graphs, reusable logic, HUDs and menus. Let players publish or share only where permitted and handle conflicting edits.
- [ ] Evaluate desktop or web editing separately. Require a lossless round trip and an honest fallback where native renderers are unavailable.

## 4. Make shared worlds and updates dependable

- [ ] Check the same progress rules in an integrated world and on a dedicated server with two clients. Authenticate who asks, for which world and with what permissions.
- [ ] Support personal, team and world goals. Test joining, leaving and rejoining during completion; revoke old views and discard late team messages.
- [ ] Negotiate compatible definitions and sync only permitted changes. Recover from gaps, duplicates, reordering, disconnects and restarts without rolling progress back.
- [ ] Keep undisclosed content out of client assets, search, translations, diagnostics and messages. A hidden button is not access control.
- [ ] Upgrade a populated save with explicit renames, migrations and rollback. Reject alias cycles, preserve earned history and flag missing sources rather than guessing.
- [ ] Authorize reward claims on the server. Interrupt before reservation, after reservation and after delivery. Withhold payouts until recovery cannot pay twice or lose the claim.

## 5. Release the library on evidence

### Compatibility and verification

- [x] [Pin each instance](docs/library.md#instance-pins) to exact versions and sources. Default to stable, require explicit nightly selection and recheck older locks without moving a world to today’s defaults.
- [x] Keep new features on latest. Refuse the LTS track until a fixes-only release is designated; there is none in the current pins.
- [x] Build external consumers with the distributed SDK. Inspect grants and test a book-free consumer, an independent kind, an add-on to an add-on and a data-only card.
- [x] Verify the guide in Minecraft with and without extra authors, inspection and local saves. Distinguish [scripted checks](docs/field-guide.md#what-the-tests-establish) from physical controls and clean restart from crash recovery.
- [x] Run [verification in Blood](tools/echo_verify), package the exact source bytes that passed indexing, and [reuse compilation without skipping tests](docs/perf-ledger.md#verification-cost).
- [x] [Share verification work](tools/echo_verify/src/cli/verify.blood) across seven standard packs and optional Wayfinder, match all 40 staged files and allow compiler reuse only outside live checks.
- [ ] Test sample integrations from a clean release, including a custom editor and a guide-free pack. Fail on private imports, privileged registrations or hardcoded publisher exceptions.
- [ ] Publish a compatibility kit with example packs, migration tests and supported targets. Version the API, content contracts, formats and saves independently.
- [ ] Repeat the relevant game and upgrade checks on every supported platform after Blood, Marrow or Minecraft changes. Add one designated LTS for fixes only when available.

### Reliability and speed

- [x] [Separate source, tests and host hooks](ARCHITECTURE.md#repository-layout) without splitting the public library. Validate workspace membership and check for cycles across folders.
- [x] [Map every file](ARCHITECTURE.md#explore-the-code), check compiler dependencies against ownership layers and reject cycles in the atlas build.

- [x] Compare indexed lookups with independent walks, exercise delayed updates and enforce [allocation limits](docs/perf-ledger.md) on frequently repeated reads.
- [x] [Measure navigation, HUD lookups, typing and saving a changed row](docs/perf-ledger.md#interactive-paths-in-the-040-preview). Native timings are not a game frame-rate claim.
- [x] [Retry the Materials notebook](docs/field-guide.md#loading-and-controls) independently of the layout. Use bounded delays, leave invalid data alone and stop reading when the tally recovers.
- [x] Honor an early Settings request after loading the correct preferences. Discard it on Escape or a change of world or profile.
- [x] Limit tooltip measurements once the available width is filled. Test scale and simulated font changes without keeping widths across draws.
- [x] Narrow typed searches and compare with a fresh scan across long translations, paste, backspace, empty queries and topic choices.
- [x] Measure [inspection setup](packages/echo/src/features/ui/inspection.blood) with 1,000 unrelated groups. Check only relevant paths and borrow long labels and values without new allocations.
- [ ] Compare no Echo, idle and active in identical empty, typical and dense packs. Measure startup, slow frames, server tick time, network traffic, reloads and memory after unload. Set budgets from those runs without relying on Vessel.

## Expansion without a second framework

### Production planning

- [ ] Connect optional EBI item, use and recipe links to the project planner. EBI owns browsing; authored recipes and notes must keep working without it.
- [ ] Reserve available stock across competing projects without double counting. Distinguish inventory, reservations and player checkmarks.
- [ ] Solve a finite batch with alternatives, reusable tools, byproducts and units. Preserve the chosen recipe and flag changed inputs before recalculating.
- [ ] Model rates, machine counts, power and uncertain yields. Explain missing data and unresolved feedback loops rather than inventing an exact answer.

### Spatial planning

- [x] [Index sparse builds](packages/echo/src/base/spatial/blueprint.blood), rotate and page the visible layer, and derive optional recipe totals from the same model.
- [x] [Compare a visible page](packages/echo/src/base/spatial/placement.blood) with loaded blocks on request. Distinguish missing, different and unknown cells without loading chunks.
- [x] [Exercise Marrow’s decoded schematics](tests/wayfinder/tests/schematic_tests.blood). Offer builds by exact subject to any browser without a second registry.
- [ ] Prove a [setup document](ARCHITECTURE.md#responsibilities-inside-one-project) beyond blocks: two independent providers, stable part IDs, typed port connections and an editable missing-provider state. Check a move, reload and removal without requiring an editor or running machine.
- [ ] Connect the future EBI browser, add a file-selection workflow, and let machine authors supply orientation-aware state and alternative-part rules.
- [ ] Show optional ghost overlays only after proving the preview cannot place blocks, change the world or award progress.
