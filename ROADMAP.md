# Echo implementation roadmap

**Preview:** the unified library and field guide build for the [pinned Minecraft target](README.md#versions-and-upgrades). [Live controls](docs/field-guide.md#what-the-tests-establish) still require host fixes. Server-verified progress and independent native providers remain open.

[Architecture and agreed principles](ARCHITECTURE.md) · [What Marrow already exposes](ARCHITECTURE.md#marrow-evidence)

**Design goal:** an independently authored add-on can extend another add-on’s public contribution without anyone editing Echo or the target mod. See [current results](#current-results-and-next-work).

The order below follows technical dependencies, not calendar promises. A prototype can establish one capability without establishing all the others. In particular, loading authored data, linking a Blood library and communicating between independently loaded mods are three different results.

## Release path

| Milestone | What someone can actually do | What it unlocks |
| --- | --- | --- |
| [0. Integration proof](#0-prove-the-integration-boundary) | Load a contribution, extend it and distinguish linked from independent behavior | An evidence-based packaging and binding choice |
| [1. Library preview](#1-publish-the-smallest-useful-library) | Create and consume a new kind without a book or an Echo source edit | Stable enough contracts for a first pack |
| [2. Playable alpha](#2-deliver-one-playable-experience) | Learn a task, try it in the world, get credit and resume later | A complete experience that tests the design |
| [3. Pack-author preview](#3-let-another-author-rebuild-the-example) | Create, localize, debug, edit and share a variation with no new Blood | Reusable content and a minimal Studio |
| [4. Authoritative beta](#4-make-shared-worlds-and-updates-dependable) | Collaborate on a server and update a pack without losing history | A candidate for external SDK stabilization |
| [5. Public library release](#5-release-the-library-on-evidence) | Build and distribute a third-party integration from the published surface | A versioned compatibility commitment |
| [Expansion](#expansion-without-a-second-framework) | Add advanced learning, production, spatial and authoring experiences | Independently releasable feature families |

## 0. Prove the integration boundary

**Target policy:** [versions.json](versions.json) defines the active release. Use stable by default, nightly by explicit opt-in. New features land on the latest Minecraft track. One designated LTS may receive fixes. Do not infer LTS status from older test results.

Use the [harbor signal example](ARCHITECTURE.md#one-example-from-end-to-end). The minimum output is a query result in a small independent consumer. Do not start by building a book screen.

| Trial | Positive observation | Control that must fail or change the result |
| --- | --- | --- |
| A. Blood dependency | An external consumer imports the shared definitions and resolves the named step with no rendering, client or world dependency. | Remove the required package or request an incompatible contract version. The failure identifies that requirement. |
| B. Static composition | Assemble a guide, a bell cue targeting its step and a separately supplied visual alternative. Boot the real pack and resolve all three from an explicit catalog. | Reverse input order and reorder the guide steps: same targets. Remove the bell: only its dependents lose the binding. Restore it: no hand repair. |
| C. Native interoperability | A separately built mod publishes a live value. A third-party catalog rule binds to it through Echo’s public path and a second mod sees the result change during play. | Substitute a different owner claiming the same offer ID. Reject it. Disable the real provider: late responses cannot restore credit. |

**How to tell whether C really worked.** Use a value unavailable from ordinary block reads, such as a route’s next waypoint selected by the provider. Only the pack binding identifies the provider. Give the consumer no duplicate route data, package-specific import or privileged path. Change the selected waypoint without rebuilding the pack. A direct service call bypassing Echo’s catalog, a compiled constant or two libraries inside one executable cannot pass this trial.

A and B establish public data composition, not a native interface. C is still open. Until it passes, restrict integrations to linked libraries, authored data and supported host calls.

## 1. Publish the smallest useful library

**Prerequisites:** A for the embedded library, B for pack discovery, C for live independent providers. Keep these claims separate.

1. Start with a consumer outside the library. Describe one typed contribution, resolve a relationship, explain a missing target and render the answer as plain text. Add a failing test for each behavior before adding its implementation.
2. Build ownership, stable names and fragments, kind and schema versions, explicit dependencies, reverse lookup and diagnostics. Keep runtime handles out of saved references.
3. Add a small set of composable operations: a typed comparison, an observed duration and an explanation of the current result. Separate reusable definitions from per-use state. Avoid building a universal programming language.
4. Publish one custom kind and one custom identity **outside** Echo. A second independently authored extension targets it. The authors must not add entries to a central list of supported concepts.
5. Supply a minimal importer and reproducible pack assembly step. Include a source location, publisher, expected contract, observed mismatch and recovery suggestion in an invalid binding report.

**Pass when:** an external consumer built cleanly against the proposed distribution can query a vanilla block and a contributor-defined route. Add a new cue without modifying the route package, guide or Echo. A standalone research tool uses the rule evaluator without importing a book, quest screen, editor or renderer. The same public inputs produce the same catalog regardless of discovery order. Two competing exclusive providers require an explicit binding; two annotations both survive.

**Do not freeze yet:** public naming syntax, editor format, binary encoding or cross-version promises. A first consumer demonstrates usability; a second unrelated one reveals accidental assumptions.

## 2. Deliver one playable experience

**Prerequisites:** the library preview for reading and planning, plus verified server observations for live credit. A built-in world adapter would not prove trial C.

Build one short journey in a real world. Reuse public reading, timeline, condition and project operations rather than creating bespoke tutorial logic.

1. **Find.** Inspect a vanilla lamp, search by a translated term or open a quest hint. All three lead to the same named lesson step. Back returns to the previous context. No forced tutorial or always-on overlay.
2. **Understand.** Show a short demonstration with pause, step, replay and captions. Begin with a layer diagram if necessary. Prove a true isolated 3D preview separately before advertising it. No demonstration writes to the world.
3. **Plan.** Pin a station, attach a note and keep a list of materials. If the player chooses a different recipe, preserve that choice rather than silently substituting an alternative. The project still works with quests disabled.
4. **Do.** A server verifies a signal at the selected station for a declared interval. Close every Echo screen; gameplay still advances the rule. Record a durable milestone and unlock a second article. No item rewards yet.
5. **Return.** Reconnect. The player can see a completed milestone, the current station status and the unfinished project independently. Removing the signal must not revoke a one-time achievement.

### One exact rule to test

The example pack requires a redstone reading **greater than zero at the same station for 100 consecutive server ticks**. The station is the saved world, dimension and position; a different identity policy is a different rule. A tick counts once. A gap breaks this example’s streak. The test uses game ticks, not wall-clock seconds.

| Input | Expected result |
| --- | --- |
| Ticks 1 through 99 qualify, including a duplicate report for tick 99 | No unlock; progress remains 99 |
| Tick 100 also qualifies | Exactly one earned milestone and one article unlock |
| Tick 100 is zero, unavailable, or belongs to another station | No completion for the original station; the reason distinguishes a low reading from no evidence |
| Ticks 1 through 99 qualify, tick 100 is missing, ticks 101 through 200 qualify | New streak completes at tick 200, not tick 101 |
| Restart or replace the provider after tick 99; deliver the retired provider’s tick 100 | No completion. Discard the retired report and start a fresh streak unless continuity is independently verified |
| Replay the interval in an isolated preview or send a completion request from a client | No authoritative change |
| Stop after storing the milestone but before showing the unlock | Access to the article is reconstructed from the saved milestone on restart |
| Restart after the unlock, resend the final report, then break the circuit | Earned once; current state can be inactive |

Run the rule first with controlled inputs, then with the actual server adapter. Confirm that chunk availability, the sampled position and the host’s redstone semantics match the definition. An unavailable reading must not be treated as an observed zero. If the adapter cannot distinguish them, mark that condition unsupported until it can.

## 3. Let another author rebuild the example

**Prerequisite:** the playable alpha and an author-facing way to explain errors.

Give a pack maker only the published content documentation and templates. Have them create a second lesson and milestone without writing Blood. The purpose is to expose hidden developer knowledge, not to polish a single bundled example.

- **Text first:** edit localized Markdown, link a named step, embed a scene or recipe reference and compose a condition from registered operations. Show untranslated content through a disclosed fallback language.
- **Studio first slice:** add a field inspector, document preview, timeline step editing, validation, undo and export. Repeat the no-credit test through the actual editor. A third-party control uses the bundled controls’ entry point. An editor without that control preserves the original data. Reject a stale draft without overwriting a newer edit.
- **Publish safely:** preview on synthetic input, then validate before activation. Changing a label must not change identity. An invalid replacement leaves the last valid revision active. Cross-pack reference failures should name the owning package and affected content.
- **Reusable creations:** publish a parameterized template and consume it twice, with separate progress. A third author adds an alternative representation without copying the template.

**Pass when:** a text edit, Studio edit and programmatic build agree on publicly meaningful definitions and behavior. A round trip preserves unknown fields, links, locale keys and stable IDs, not necessarily whitespace. An author can repair an invalid reference from the diagnostic alone. A missing native renderer cannot delete the author’s work.

## 4. Make shared worlds and updates dependable

**Prerequisites:** authoritative progress, draft editing and versioned content. Test on a dedicated server with at least two clients, as well as integrated play.

| Risk | Required demonstration |
| --- | --- |
| Team membership | Join, leave and rejoin while a milestone completes. Deliver a delayed team update after departure. The old view is cleared, the late update is discarded and private notes stay local. |
| Stale data | Deliver duplicate, late and out-of-order changes. Restore from a permitted snapshot. No progress rolls back or crosses worlds. |
| Pack changes | Upgrade a populated save, reorder definitions, rename one with a declared migration and remove an optional provider. Preserve earned history and show unresolved references. Restore the previous version from the retained copy. |
| Hidden content | Examine installed client assets, search indexes, translations and network messages as a non-member or pre-unlock player. No confidential entries, private locations or revealing diagnostics are present. |
| Reward failure | Interrupt before reservation, after reservation and after side effect but before acknowledgement. Reconcile each case. Withhold external payouts where atomic or idempotent delivery cannot be shown. |
| Runtime failure | Remove a live provider during an evaluation and reload the catalog during playback. No stale credit, leaked subscription, orphaned camera state or loss of unaffected features. |
| Scale | Measure empty, idle, typical and deliberately dense packs. Exercise concurrent projects, large link sets and frequent reloads. Include memory after unload, worst visible pauses and server tick costs, not just averages. |

**Pass when:** verified server state and each client’s allowed view agree after recovery. Demonstrate that the checks can detect an intentionally duplicated effect or stale update in an isolated test. A green in-memory suite does not replace the dedicated-server result.

## 5. Release the library on evidence

**Release by capability.** The embedded library can ship as a preview after A and the clean consumer checks in milestone 1. Catalog support also requires B. Neither preview requires a dedicated server. Stable multiplayer requires milestone 4. Stable independent live extensions require C; a linked adapter cannot qualify. The full release requires all of these, not every advanced planner. Version the library, catalog format, contribution schemas and experiences separately.

- Build external samples against the distributable SDK in a clean environment. Include a book-free consumer, a new kind supplied by a different mod, an extension of that kind, a data-only pack and a minimal custom editor.
- Compile bundled features against the public surface. Fail the check if they need internal imports, special package IDs or private registrations. Repeat the demonstration with the bundled guide absent.
- Publish tested versions and known limits, dependency directions, minimal examples, authoring and upgrade guides, authority and failure behavior, and a compatibility test kit. Keep unsupported combinations explicit.
- Freeze representative workload sizes and acceptance budgets from prior measurements. Compare equivalent outputs under the same game settings and pack. Require measured overhead to fit those budgets; never depend on Vessel masking extra work.
- Re-run the relevant canaries after a Blood, SDK or Minecraft upgrade. A compatibility claim names the targets actually exercised; it is not inferred from a shared source tree.

## Shared interface foundation

One Blood API serves the guide, mod interfaces and HUDs. Each step needs an independent consumer and a failure case before the next one depends on it.

1. **Panel placement (implemented).** Share viewport, alignment and reserved-edge rules. Test odd resolutions, exact fits, tiny screens and resizing. An internal stress fixture changes placement at runtime. It is not a player-facing mod.
2. **Information and player layouts (implemented for linked consumers).** [Signals and profiles](docs/library.md#share-a-live-value) support frame-local measurements and scoped overrides. Players [edit the HUD](docs/field-guide.md#player-hud) by mouse or keyboard. The restart check covers saved placement and checklist progress; missing publishers and invalid data are tested separately. This does not discover running code in unrelated mods.
3. **Settings and pack menus.** Build searchable settings from Marrow’s types and scopes, with validation, defaults and explicit restart requirements. Compose title, pause, mod list and custom mod screens through the same controls. Preserve a safe route back to the default interface.
4. **Vanilla integration.** Use supported host hooks for hotbar presentation, world creation, multiplayer, loading and joining. Test cancellation, errors, UI scale and reduced motion. Marrow retains inventory, network, world and permission decisions.

## Expansion without a second framework

Start each track once its dependencies are ready. These are intended directions, not prerequisites for the first release.

| Track | Build on | Proof of value |
| --- | --- | --- |
| Interactive lessons | Catalog, timeline and isolated preview | A third party adds a new scene track, camera behavior or interactive checkpoint. Seeking and reduced-motion playback preserve the explanation. |
| Questbooks and research | Rule state, team scopes and trusted effects | A branching research system or reputation progression uses its own UI. A condition with more than four prerequisites works without exposing an artificial four-parent limit. |
| Personal and team projects | Pins, stable subjects, scoped sharing | First show dependent tasks, assignments and work resumed across sessions. Then reserve stock across two competing projects without counting any item twice. |
| Production planning | Project reservations, verified recipe contracts, optional EBI adapter, unit-aware quantities | Start with a finite batch including reusable tools and byproducts. Then add machine rates, power and uncertain yields. Explain unsolved feedback loops. Flag changed recipes before revising a chosen plan. |
| Spatial planning | Structure data, transforms, world reads and preview isolation | First rotate a blueprint and derive build order and per-layer materials. Then compare against loaded blocks. Add ghost overlays only after unloaded areas stay unknown and preview cannot place blocks. |
| Studio and player publishing | Reusable forms, safe preview, permissions and source round trips | Prove visual scene editing before composing reusable logic and diagrams. Add player publishing after permission and conflict checks. Reopen the result externally without dropping unfamiliar contributions. Desktop and web apps need separate feasibility trials. |

## Current results and next work

- **Library and data composition (A and B):** the [external reader](examples/reader) exercises typed contracts, discovery, stable choices, catalog replacement and observation lifetimes. The [Minecraft inspector](scripts/verify_pack.py) covers order, absence, restoration, add-ons, mismatched versions and six in-place reload attempts (three accepted and three rejected). The [research example](examples/research) uses the rules without a guide.
- **Typed behavior (linked):** An external [kiln alarm](examples/reader/extension_tests.blood) and an internal stress fixture each define a payload, validation, evaluation and presentation. Echo resolves their public contracts. This does not establish native provider interoperability (C).
- **Find and understand:** [translated search](docs/field-guide.md), a lamp shortcut and a hint open the same lesson. [Keeper](tests/addons/keeper) adds two articles with JSON. With [block inspection](docs/field-guide.md#block-inspection) enabled, a real crosshair hit also leads to related pages. The lessons themselves use authored diagrams, not an isolated 3D simulation.
- **First contribution:** a [single author file](docs/field-guide.md#make-a-block-card) can supply a page and a block detail. The native preview runs without a game and the same file can be built without any sample content.
- **Plan and return:** [local projects](docs/field-guide.md#local-projects) store the named frame, note, personal rows, exact recipe, ingredient counts and marks. Recipes are authored choices, not inventory scans or automatic production plans. Location pins and team access remain open.
- **Still open:** the [server probe](docs/server-observations.md) cannot distinguish powered, unpowered and unloaded positions on the tested loader. The [native provider experiment](README.md#native-provider-limit) does not establish C. Neither result supports quest credit.

**Next:** use the [interface foundation](#shared-interface-foundation) for a settings screen backed by real Marrow option types and scopes. Check reset, rejected writes and restart requirements before attempting menu replacement. Verify remapping and unbinding through Minecraft’s Key Binds screen before relying on configurable shortcuts. Revalidate server observations before enabling quest credit.
