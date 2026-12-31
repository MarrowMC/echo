# Echo architecture

**Architecture and design direction · [Implemented features and build instructions](README.md)**

[Implementation roadmap](ROADMAP.md) · [First proof](ROADMAP.md#0-prove-the-integration-boundary) · [Marrow evidence](#marrow-evidence)

Echo is one Blood library for Marrow. A mod can use its catalog, rules, reading and planning APIs independently or together. The field guide is a consumer of that same public package. It owns rendering, key bindings and the choice of storage, not a private version of the data model.

**The architectural bet:** give people a way to publish something *about* another creation without having to edit it. Give that contribution its own identity so someone else can build on it in turn. Keep the description, the source of live facts and the way those facts are presented independent.

## Repository layout

Choose a package by **who consumes it**, then a folder by **what changes together**. A source folder is not a new Blood package or a new permission. Keep each package’s namespace, manifest and public names stable when moving code.

```text
packages/echo/              One capability-free library
  src/base/                 Contracts, assets, block states, materials, lessons, layout, search
    spatial/                Sparse geometry, volume conversion, transforms and comparisons
  src/core/                 Catalog, diagnostics, discovery, snapshots, sessions, extensions
  src/features/             guide/  planning/  rules/  ui/
  src/assembly/             Decode cards, declarations, blueprints and lesson documents
  tests/                    Internal tests by core, feature and assembly boundary
examples/                   Playable clients and standalone Blood consumers
  fieldguide/src/           client/  hooks/  hud/  mods/  projects/  reader/  shared/
  inspector/src/            Inspector logic and selectable hooks/
  station/src/              Host events, observations and reports
  research/src/             Standalone rules consumer
  workshop/                 Exportable developer starter, built and tested in this workspace
  content/  starter/        Authored assets, not library code
tests/                     Independent consumers and integration inputs
  reader/                   Contract tests by domain; imports public Echo only
  wayfinder/  waypoint/     Internal fixture mods, never shipped by default
  addons/                   Optional content fixtures
tools/                     Development commands, not runtime dependencies
  echo_index/src/           Author preview and indexing CLI entry
  echo_index_lib/src/       Shared author preview and indexing library
  echo_verify/src/          atlas/  cli/  host/  packs/  scenarios/
benchmarks/src/            Opt-in measurements
docs/                      Guides, evidence and file ownership
```

- **Package roots** hold `package.blood` and, for mods, `marrow.blood`. Put implementation in `src/` and tests in the package’s `tests/`. Small packages need no extra folders. Split larger ones by responsibility, not into catch-all helpers. Keep the `*_tests.blood` suffix: Marrow excludes tests by filename, not just by folder.
- **Public contract tests** live in [tests/reader](tests/reader), a test-only workspace member. Use `blood test tests/reader` to exercise that boundary without the SDK. Keep simulator tests beside the specific mod, and authored assets at their existing publisher paths.
- **Client hooks** belong in `src/hooks/` when there are alternate entry points. [Bindings](tools/echo_verify/src/packs/bindings.blood) select one. Use package-relative `unloaded` paths for standalone Marrow clients; only the [temporary SDK installer](tools/echo_verify/src/packs/consumers.blood) qualifies them with the member path. Echo is a checkout member under `packages/echo`. The SDK reserves `packages/` for Marrow’s own code, so the installer stages Echo under `mods/echo`, rebases its exclusion there and checks the complete workspace with `marrow check . --strict-wiring`. The atlas maps SDK references back to checkout paths.

## Explore the code

Run from the checkout root with the [pinned Marrow source](README.md#versions-and-upgrades). This command uses the compiler and a private SDK copy. It does not start Minecraft or change installed mods. Choose a fresh output directory.

```sh
blood run echo_verify.main -- atlas --out dist/echo-architecture --incremental
```

Open the resulting `index.html` offline. Search a filename, function or test; select any neighbor to follow the dependency. `graph.json` contains the same data for tools. The [ownership index](docs/architecture.json) supplies the purpose of each area and labeled links that a compiler cannot infer from a file read. The compiler supplies the code edges, including the separate entry variants. Refresh after changing sources.

**Reading the atlas.** Use **Folders** for the disk layout or **Layers** for ownership. The graph shows dependencies; the workflows follow examples of data moving through the system. On **Library graph**, select a file to isolate its immediate neighbors. On **File detail**, the left column names its users and the right column names its dependencies. Select a neighbor for the calling definition, its start line and the referenced symbol. Use **Focus** to follow it. Press **/** to search. The raw data includes new non-ignored files alongside tracked files; HEAD identifies the base revision, not a claim that the checkout was clean.

**When adding code:** put a file in the area that owns its decision. Update the ownership index once. Keep a new host binding in a client. Put a test in an outside consumer if the API should work for anyone. Run `blood test` for file coverage and regenerate the atlas to check directions and cycles. Moving logic should remove a reason to coordinate edits, not add a forwarding function.

The [compiler scan](tools/echo_verify/src/atlas/source_graph.blood) queries Blood’s resolved direct references in both workspaces and every alternate guide and inspector entry. It includes type references and test callers, not runtime event order, implementation dispatch, standard library internals or text matches. The [graph check](tools/echo_verify/src/atlas/atlas.blood) rejects unknown files, duplicate ownership, missing definitions, upward references and dependency cycles between either files or folders. Authored asset and documentation links are labeled separately and never count as code cycles.

## What is settled

- **Judge boundaries by what callers no longer have to get right.** Prefer an operation that owns ordering, validation or state transitions over making each mod repeat those decisions. Neither fewer lines nor more layers is a design goal. Check the contract from outside the library and measure the cost where it is paid.
- **One public path.** Echo’s own features must succeed through the same public operations available to outside developers. No private registration shortcut for bundled features.
- **An open set of concepts.** Contributors can introduce kinds of content, relationships, identity, conditions, interactions, presentations and editor controls. They need not ask Echo to add an enum case for their mod.
- **No permission from the target’s codebase required.** An add-on can reference public vanilla content, another mod’s public identifiers or a published contribution even if the target’s author never used Echo. A reference grants no access to private state or power to change a world.
- **Explicit continuity.** Authors choose whether a rule tracks an individual, a place, a team, a route or another identity supplied by an extension. Echo never silently substitutes one for another.
- **Authoring matters.** Developers, pack makers and players should be able to contribute at different levels of trust and technical depth. An editor is not required to consume the library.

The boundaries, names, formats, defaults and release order below are recommendations. They are not claims about existing Echo APIs or commitments by other Marrow projects.

## One example from end to end

A pack teaches players to maintain a harbor signal. The target is a vanilla redstone lamp. The following names are illustrative public identifiers, not a prescribed file syntax.

| Author | Publishes | Depends on |
| --- | --- | --- |
| Guide writer | `harbor:signal` with a public step `#test` | The lamp’s public block identity |
| Builder | `harbor:direct`, one preview with a derived checklist | The exact `harbor:signal#test` step and the author’s block-to-item mapping |
| Sound add-on | `bells:ready`, a cue at that step | The step and a published cue contract |
| Accessibility add-on | `access:pulse`, a visual alternative | The cue, not the guide’s layout or source |
| Pack author | `coast:night_watch`, a team milestone and a hint linking to `#test` | A verified signal at the chosen station; the hint is optional |
| Player | A jetty lighting project, materials and a private note | The chosen build location and references to the lesson |

Reorder the steps and the cue still follows `#test`. Remove the sound add-on and the visual alternative reports a missing target; the lesson, project and milestone still work. A player can finish the milestone with the guide closed. Playing the lesson in Studio cannot earn it.

Now remove the lamp from the design entirely. A sailing developer publishes a route with named waypoints. A composer attaches a cue to a waypoint and the same accessibility add-on can use it. **The shared agreement is what a cue means**, not a shared understanding of sailing. A new kind of cue still needs an implementation or an explicit adapter. Echo cannot infer compatibility from matching labels.

## Where the boundaries go

| Project | Owns | Echo’s relationship |
| --- | --- | --- |
| Marrow | Loading, capabilities, game and platform access, pack assembly | Consume supported services. Send any missing general host capability upstream as a separate proposal. |
| Vessel | Performance and rendering optimizations | No dependency for correctness. Echo still owns its own work and memory costs. |
| EBI (Enough Bloody Items) | Item, recipe and usage discovery and recipe UI | Optional integration for deep links and recipe selection. Do not build a competing browser or require EBI to read a guide. |
| Echo | In-game information and interface composition, authoring and optional experiences | Keep game access in Marrow and expose reusable operations, not a closed collection of screens. |

### Shared interface direction

Echo owns how players arrange, read and interact with information. Marrow owns game state, input and rendering primitives, authorized actions, configuration storage and lifecycle signals. A mod can expose a value once; a HUD, a screen and a guide should use the same identity. Pack authors should supply defaults, and players should be able to change presentation without gaining permission to change gameplay.

**Implemented:** [panels](docs/library.md#place-a-panel), [typed signals and HUD profiles](docs/library.md#share-a-live-value) are pure Blood. The inspector and field guide share placement rules. In the guide, the editor and overlay share one dashboard; the overlay never owns input. Only the world-save entry point reads the saved checklist. A widget resolves against its exact publisher contract, not its position in the editor.

**Player panels:** [The profile](packages/echo/src/features/ui/hud.blood) owns the nine positions, ordered rows and atomic document. [Row conditions](packages/echo/src/base/readout.blood) depend only on a provider's level, not its text. The [editor](examples/fieldguide/src/hud/panel_editor.blood) works on the same draft as the standalone widgets. The [binder](examples/fieldguide/src/hud/panels.blood) resolves exact references into meter indexes only when a catalog or profile changes. It never serializes those indexes. Missing sources remain in the document, not in the draw list.

**Quick layouts:** [The HUD editor](examples/fieldguide/src/hud/hud_editor.blood) opens the same draft from either starting point. In-Game Info uses the normal panel builder and finds a free anchor or a matching row list. Block info selects the existing inspector, preserving its placement. Neither creates a second overlay, save format or permission path.

**Portable presets:** [Publisher documents](packages/echo/src/assembly/presets.blood) are catalog roots. The filename supplies identity. A [preset](packages/echo/src/base/readout.blood) contains a name, rows and scale, never layout ownership or live data. The [picker](examples/fieldguide/src/hud/starters.blood) filters against this client's actual signal contracts before offering a preset. Built-ins and imports use the same empty-position operation. After that, only the player owns the copy.

**Sampling:** [The dashboard](examples/fieldguide/src/hud/dashboard.blood) takes no live samples while browsing presets, positioning panels or sharing. The source picker and row editor still show live values. A [world snapshot](examples/fieldguide/src/hud/world_readings.blood) belongs to one pass, and only the inspection bindings may request it. After sampling, every panel consumes the same current-frame [readings](examples/fieldguide/src/hud/readings.blood). A missing value removes its row before placement. Only the field guide chooses the palette, text, gauges and hotbar reservation.

**Block inspection:** The [optional client adapter](examples/fieldguide/src/shared/inspection.blood) reads Marrow’s crosshair and one loaded state. Echo turns the registry name into the same public subject used by the reader. [Inspection providers](packages/echo/src/features/ui/inspection.blood) are additive: they reuse the validation behind a single typed binding, but deliver every compatible direct offer in ID order. The field guide owns the text and layout; it never treats what a client sees as proof for a quest. No second mod or input binding is required.

**Card authoring:** The in-game [writer](examples/fieldguide/src/client/card_editor.blood) compiles edited bytes through [the same card importer](packages/echo/src/assembly/cards.blood) as the offline preview. Its draft belongs to the active screen, never the world or published catalog. The publisher path determines the final identity. A page, tip and checklist commit together as distinct declarations; a typo or collision rejects all three. The [developer starter](tools/echo_verify/src/packs/starter.blood) copies the tested workshop and library, not a second implementation.

**Input:** The [field guide](examples/fieldguide/src/client/controls.blood) declares the two opening actions. Marrow and Minecraft own key assignment, persistence and conflict display. The guide checks action edges, not raw G or H. The guide, settings, notebook and layout editor share one host screen across nested returns. The background HUD never opens a screen. The client checks its ownership before releasing that screen, never closing an unrelated menu. Ordinary input must reach focused widgets; the native screen isolates gameplay.

### Settings and menu ownership

Echo’s decision for [issue #15](https://github.com/MarrowMC/echo/issues/15) is to **extend Marrow, not replace its settings system**.

- **Mod defaults:** [one schema](examples/fieldguide/src/shared/preferences.blood) defines keys, types, choices, labels and defaults. Marrow discovers it via [the manifest](examples/fieldguide/marrow.blood). [Marrow’s built-in screen](https://github.com/MarrowMC/marrow/blob/62cfe63cf2b5819fadf034c956edc7299b90c1a7/packages/runtime/mod_config_ui.blood#L780-L899) (`0xFF03`) uses `kit_vanilla.config_screen`, scopes writes to the owning mod and enforces remote locks. Echo neither replaces that screen nor writes another mod’s configuration.
- **Reader overrides:** F8 uses the same fields in the current guide. The [draft](packages/echo/src/features/ui/settings.blood) handles filtering, reset and pending changes, not types or persistence. The guide accepts only client fields and saves per world and profile only with `--world-save`. A saved profile overrides the mod defaults.
- **Entry points:** [Mod Menu](https://github.com/MarrowMC/modmenu/blob/17eee629b71057957736bdd5381355ba314c09f0/lib.blood#L310-L342) owns the player-facing title and pause buttons when installed. [Workbench](https://github.com/MarrowMC/marrow/blob/62cfe63cf2b5819fadf034c956edc7299b90c1a7/packages/runtime/workbench_button.blood#L3-L8) (`0xFF01`) belongs to Marrow and requires `-Dmarrow.dev=true`. Echo registers neither. Its in-guide [directory](examples/fieldguide/src/mods/browser.blood) passes an advertised target ID to [Marrow](https://github.com/MarrowMC/marrow/blob/62cfe63cf2b5819fadf034c956edc7299b90c1a7/packages/sdk/services_v2.blood#L2613-L2622) and yields input until the child closes. Mod Menu is optional, not a dependency.

**Other host features:** the [0.3.26 SDK](https://github.com/MarrowMC/marrow/blob/62cfe63cf2b5819fadf034c956edc7299b90c1a7/packages/sdk/services_v2.blood) provides entity previews, contextual HUD bars, tooltips, screen backdrops, toasts, local number symbols and advancement checks. These are host operations for clients to opt into, not new dependencies or behavior in the Echo library. Checking an advancement does not prove a machine ran continuously.

**Planned:** replaceable menus must keep keyboard navigation, readable scaling and a recovery path. Loading screens must use the actual host phase, never fake progress. See the [interface sequence](ROADMAP.md#shared-interface-foundation).

### Responsibilities inside one project

The [single library](packages/echo/package.blood) has no game capabilities. **A layer is a direction for code dependencies, not another mod, registration step or package.** A feature can use a base type without touching the catalog. Pack loading composes features; none of them need to know which app displays the result.

```mermaid
flowchart LR
    subgraph Library["Echo · one Blood package"]
        Assembly["Assembly · import and validate"] --> Features["Features · read, plan, inspect, observe"]
        Assembly --> Core["Core · register, publish, bind, replace"]
        Features --> Core
        Features --> Base["Base · values and algorithms"]
        Core --> Base
    end
    Apps["Client mods · controls and presentation"] --> Assembly
    Apps --> Features
    Apps --> Host["Marrow · game services and permissions"]
    Authoring["Developer tools"] --> Assembly
    Tests["Tests and benchmarks"] --> Features
```
*Arrows point to dependencies. This is a summary of the permitted directions, not a list of mandatory components.*

| If the decision is about… | Change here first | Keep out |
| --- | --- | --- |
| **Base:** what a thing means or how to calculate it | [Public identity and errors](packages/echo/src/base/contracts.blood), [asset grammar](packages/echo/src/base/assets.blood), [block states](packages/echo/src/base/blocks.blood), [geometry](packages/echo/src/base/spatial/blueprint.blood), [material records](packages/echo/src/base/materials.blood), [lesson data](packages/echo/src/base/lesson.blood), [page sections](packages/echo/src/base/section.blood), [filtering](packages/echo/src/base/search.blood) and [layout math](packages/echo/src/base/layout.blood) | Catalog registration, game reads, files and screens |
| **Core:** how independent publishers meet | [Draft catalog](packages/echo/src/core/catalog.blood), [published indexes](packages/echo/src/core/snapshot.blood), [discovery](packages/echo/src/core/discovery.blood), [diagnostics](packages/echo/src/core/diagnostics.blood), [binding](packages/echo/src/core/extensions.blood) and [revision changes](packages/echo/src/core/session.blood) | Which UI wins, gameplay policy and automatic actions |
| **Features:** what a consumer can do | [Read](packages/echo/src/features/guide/reader.blood), [play](packages/echo/src/features/guide/playback.blood), [offer a build](packages/echo/src/features/planning/builds.blood), [choose a recipe](packages/echo/src/features/planning/recipes.blood), [save a plan](packages/echo/src/features/planning/projects.blood), [inspect](packages/echo/src/features/ui/inspection.blood), [observe](packages/echo/src/features/rules/observation.blood), [arrange widgets](packages/echo/src/features/ui/hud.blood) or [edit settings](packages/echo/src/features/ui/settings.blood) | Requiring a screen or game to use a feature |
| **Assembly:** how content enters a snapshot | [Declarations](packages/echo/src/assembly/pack.blood), [cards](packages/echo/src/assembly/cards.blood), [blueprint documents](packages/echo/src/assembly/blueprint_pack.blood) and [guide files](packages/echo/src/assembly/lesson_pack.blood) | A second set of runtime semantics |
| **Clients:** how players see it and which host operations run | [Screen state](examples/fieldguide/src/client/screens.blood), [client lifecycle](examples/fieldguide/src/client/lifecycle.blood), [reading](examples/fieldguide/src/client/reading.blood), [drawing](examples/fieldguide/src/reader/blueprint.blood), [storage](examples/fieldguide/src/shared/storage.blood) and [SDK hooks](examples/fieldguide/src/hooks/session_entry.blood) | Reimplementing identity, placement or the project model |

**Example change: a setup editor.** A separate Blood mod can own a 3D canvas, its editing tools, undo and camera. It could start with a blank model or consume a schematic decoded by Marrow. It need not launch a guide, duplicate a format or register every block with EBI. A machine mod must still supply any private behavior, alternative parts or assembly rules. A shared library cannot infer those from arbitrary mod code.

```mermaid
flowchart TD
    Editor["Proposed setup editor"] -.-> Spec["BlueprintSpec · palette and sparse runs"]
    Marrow["Marrow schematic codecs"] --> Volume["BlueprintSpec.from_volume"]
    Volume --> Spec
    Spec --> Model["Blueprint.compile · private preview"]
    Spec --> Offer["Catalog.add_blueprint · publish once"]
    Offer --> Builds["Snapshot.blueprints · exact subject"]
    Offer --> Recipe["Optional recipe · explicit item identities"]
    Recipe --> Notebook["Project checklist"]
    Builds --> Guide["Guide frame · visible cells and counts"]
    Builds -.-> Browser["Proposed EBI build tab"]
    Model -.-> Overlay["Proposed world overlay"]
    Builds -.-> Overlay
    Guide --> Compare["Optional read-only comparison"]
    Loaded["Marrow loaded block samples"] --> Compare
```
*Data flow, not imports. Solid branches exist. Dashed branches are possible consumers, not implemented integrations. No branch grants world-write or quest authority.*

**What the model cannot say yet.** A blueprint knows that a block goes here. It does not know that a pump’s output connects to a tank’s input, that a fluid is compatible, or that a particular machine will run. Those claims belong to the supplying mods. A future setup document could name each part with a stable local ID, reference its exact provider and record links between named ports. Use local IDs rather than palette slots or coordinates so moving a machine does not change what it connects to.

An editor would own selection, undo and camera state. A guide could explain the same document. EBI could find ingredients. A permitted overlay could show placement. None of them should need another editor’s state. If a provider disappears, preserve its references and show the unknown part instead of substituting another machine. Prove the contract with two independent providers and a headless consumer before making it part of the shared API. The existing single-parent catalog describes ownership and discovery, not a network of physical connections.

**Keep the cost local.** A model can be private. Once published, a new browser borrows only the chosen subject’s offers. A renderer asks for a [bounded window or clipped row](packages/echo/src/base/spatial/blueprint.blood); it does not allocate a widget per position. The [scale probe](benchmarks/src/blueprint_scale.blood) measures data access, not a million live mods or simultaneous draw calls.

### Decisions that stay outside the library

The table below includes future host and authoring responsibilities as well as current behavior.

| Boundary | Decisions it hides | What callers supply or receive |
| --- | --- | --- |
| Shared Blood library | Stable names, typed references, compatibility, composition and pure rule evaluation | Definitions and explicit inputs in; values, decisions and explanations out. No world, files, rendering or global registry. |
| Content tools | Source formats, validation, localization, migrations, dependency ordering, indexes | Authored sources and declared packages in; reproducible catalog and source-located diagnostics out. |
| Catalog | Lookup, reverse links, optional dependencies, overrides and visibility | Ask what applies to a target in a given context. Get matching contributions, their origins and any unresolved requirements. |
| Runtime mod | Marrow hooks, active world, clocks, subscriptions, persistence, network authority | Supply approved observations, inspect state or request an action. Callers never have to coordinate ticks, retries or save order. |
| Public operations | Domain-specific concepts such as a timeline, a quest definition or a materials list | Reusable parts, not mandatory screens. A mod may use just one. |
| Player experiences | Navigation, playback, layouts, input and accessibility | Render public results; send explicit intents. No direct access to another feature’s private records. |
| Studio | Editing operations, inspection, undo, preview and export | Edit the same definitions that the runtime consumes. No editor-only gameplay semantics. |

A Blood program can embed the pure library with its own inputs. A content pack uses the runtime for discovery and shared state. A native add-on can also supply code through a supported binding. Embedding the same package twice **does not** create shared memory between independently loaded mods.

## Public composition model

### The smallest useful contract

| Part | Meaning | Example |
| --- | --- | --- |
| Identity | A namespaced, durable name for a published definition, or a typed key for a particular subject | `harbor:signal#test`; a station in a specific saved world |
| Contribution | An independently owned definition with an ID, kind, schema version, payload and references | A bell cue attached to a public step |
| Relationship | A named connection with source and target kinds, multiplicity and dependency strength | Explains, demonstrates, requires, offers an alternative to |
| Authority | Who may assert a fact, grant a result or modify state in this context | A server-approved observation provider, not a preview widget |

A **kind definition** describes fields, outgoing references, units, defaults, version and validation rules. The author may also provide a viewer, editor, evaluator or action handler. An article needs none of the live behaviors. A custom definition can be stored and referenced even when the current editor cannot render it.

The **publisher of a relationship** declares which public targets it can refer to. Validate the source, the target’s public identity and the declared constraints, without requiring a reciprocal slot on the target. Adding a cue to an existing route must not require a new version of the route. Making the route perform an action would require a separately authorized operation.

A **binding** connects a need to an offer. A rule can request a signal strength for a station; a provider offers that specific measurement at a particular scope and clock. Match the declared contract, version, subject, units, side and authority. Converting compatible units requires a declared conversion. Two numbers are not automatically interchangeable.

A **composition** can itself be published. A pack author combines a measurement, comparison and duration into a named requirement, exposes the threshold and subject as parameters, and reuses it in multiple chapters. Its definition is shared; each use gets distinct progress unless sharing is explicitly declared. New native behavior still needs Blood. No-code composition means connecting exposed operations, not executing arbitrary code from content.

### Typed extensions in this preview

[Echo’s extension contract](packages/echo/src/core/extensions.blood) separates selection from execution. A publisher attaches a JSON payload to one normal typed edge. A consuming Blood type declares the kind and version it understands. Echo validates ownership at load, selects the exact direct offer at binding, and only then decodes and validates the chosen payload. Other types remain discoverable without needing their code. Neither a key nor JSON registers executable behavior.

The binding owns its validated definition and identity. Repeated samples and presentations never look up assets. A caller can prepare a new binding before replacing the old one. Queued work should use [session revisions](docs/library.md#replace-a-catalog-safely); an owned binding is not itself a revocable capability. The [kiln consumer](tests/reader/core/extension_tests.blood) defines its own validation, decision and presentation types without a domain branch in Echo. This proves linked composition only.

### Who can extend what

- **Discover:** resolve a public subject or named part; find incoming and outgoing relationships filtered for the viewer. Merely knowing an ID does not bypass a visibility rule.
- **Publish:** own a namespace, define a contribution or a new kind, and expose only stable parts that others may target. A contribution may refer to another contribution. Text offsets, array positions, translated titles and runtime handles are not public IDs.
- **Observe:** request a typed, read-only result for a subject and context. A view can show a value, its source, freshness and a reason when unavailable, without knowing the provider’s implementation.
- **Compose:** connect compatible pieces and parameterize them. Validate the connection before play when possible. Dependencies used to evaluate a rule are distinct from navigational links.
- **Present or edit:** provide an optional representation for a kind or contract. Several can coexist. A display may ask for an action; it never certifies its success.
- **Act:** request a named operation. Its registered owner checks permissions, preconditions, current revision and duplicate requests before committing an effect.

These are caller responsibilities, not six mandatory interfaces. A mod contributing one paragraph should only have to provide the paragraph, a public name and its target. A developer shipping an entirely custom research screen should not need a document tree.

### Identity, resolution and change

1. Distinguish **definition** (the lamp type), **subject** (this station), **use** (this rule in this quest) and **owner of progress** (this team in this save). Store all that the selected rule needs. Never carry transient numeric indexes or a live handle across sessions as proof of identity.
2. An identity provider specifies equality, scope, lifetime and whether it can re-establish continuity after unload, movement or restart. A position can survive replacing a lamp; an individual lamp need not. If the provider cannot establish identity, report that limitation.
3. Many annotations, scenes and plans can apply at once. Collect them in explicit order with stable ID as the tie-breaker. For an exclusive fact or handler, accept one compatible choice, an explicit binding, or a conflict diagnostic. Never choose a winner by load order.
4. A pack can add an alternative, hide an entry in a particular view, or explicitly replace an allowed field against a named revision. Preserve origin and explain which layer won. Reject incompatible or competing replacements without a declared resolution. An overlay never elevates permissions or silently changes the owner of earned credit.
5. Allow cycles in explanatory links; bound traversal and track visited IDs. Reject recursive template expansion and circular hard prerequisites with the full path. A feedback loop in a factory plan is a different domain with its own solver, not a quest cycle.
6. On removal, preserve unresolved references, author data and saved history. A missing optional link affects that link. A missing required evaluator disables the dependent rule and names what is missing. A malformed required pack blocks publication. Never silently retarget by display name.

## Getting content and behavior into Marrow

**Start with an explicit pack-time catalog.** Offline tools check namespace ownership and structural rules and emit an index of bounded assets. The runtime reads the listed files on load. Domain validation belongs to the selected consumer at binding time. The pack contains data, not executable plug-ins.

Split public content from restricted server material **before** packaging, including search terms, translations, previews and reverse links. A concealed entry already in the client pack is a spoiler preference, not a secret. If server-only distribution is unavailable, do not promise confidential content.

Use the same logical definitions from Markdown with structured embeds, visual editors and typed Blood builders. A first reference importer/exporter is sufficient. Do not freeze a universal on-disk syntax before testing lossless round trips. Keep editable sources separate from compiled output. Pack identity, public contract versions, individual kind schemas and save versions evolve independently.

**Treat data delivery and native calls as different problems.** A catalog can describe a typed observation but cannot cause a separately loaded mod to answer it. Prefer a supported, capability-checked Marrow binding for native providers. Verify discovery, caller ownership, permitted data, reload and disposal in a real pack. Do not exchange raw pointers, assume shared globals, or repurpose client network channels as local mod calls.

A live offer names a versioned contract, a stable offer ID and its expected owner. At activation, compare the owner to a trusted package binding supplied by the host or pack assembly, not to a name asserted in the payload. Check the actual provider’s side and grants, bind it to the catalog rule, and scope the binding to this activation. If provenance cannot be established, leave the offer unavailable for authoritative use.

If that binding is unavailable, keep pure composition and authored data usable. For a limited pilot, a pack may explicitly build a trusted provider into a consumer with an ordinary Blood dependency and declared capabilities. Label that result **linked only**. It does not prove separate-mod interoperability. Document the smallest generic missing Marrow operation; keep the independent-mod milestone open. No Echo-specific loader patch is part of this proposal.

### Publication and reload

**Implemented in the library:** publication consumes a draft and produces a read-only snapshot. Reverse links are keyed by the entire reference, including the contract version. Iterative traversal from declared roots marks exactly the connected entries. The one-required-parent constraint means a cycle cannot be reached from a root. A published reader can therefore validate a connected subject without retracing its ancestry. On failure, it follows the original links to explain the problem. The index uses local slots only within the owning catalog; published names stay portable.

**Borrowed traversal:** [publication](packages/echo/src/core/snapshot.blood) retains its breadth-first queue and records the queue length just before appending each entry’s children. Roots go first, so zero identifies an unreachable entry. Consecutive parents append consecutive child ranges, including empty ones. This lets a [visitor](docs/library.md#visit-links-without-building-lists) advance one level using two bounds instead of allocating another queue. A new draft invalidates the index on its first successful addition. No slot escapes through the API.

**Implemented for local replacement:** [a session](packages/echo/src/core/session.blood) owns one immutable snapshot and the consumer state prepared from it. This lets a report, a rule window or a custom representation change with the catalog, without exposing a partial update. Preparation can fail without writing the active session. A successful replacement creates a new local revision. Ownership is single-writer, not a cross-thread lock. Blood rejects a borrowed view kept across a replacement. The inspector uses this path to switch prepacked indexes between frames.

| Arrival at the owning boundary | Result |
| --- | --- |
| Import or consumer validation fails | Keep the current revision, state and observations. Show the candidate error separately. |
| Replacement with current base revision | Swap both parts and retire the previous revision, even on identical input. |
| Late replacement or observation from another revision | Reject before updating state. |
| Observation from the active revision | Invoke the consumer callback. The consumer still owns tick ordering and evidence policy, for example through a watch. |

Revisions use Blood’s per-runtime unique ID counter. They do not coordinate across restarts or runtime roots, and must not be used for authorization. The library guards the commit boundary, not I/O side effects in user code. Prepare new transient state apart from durable progress. A failed content update does not override a separate revocation of authority.

**Still proposed for the runtime:**

- Validate input sizes, field types, references, versions, execution side, declared permissions and bounded work before activation. Declarative content cannot spawn arbitrary callbacks, perform filesystem access or grant itself server powers.
- Construct a candidate catalog off the active path. Resolve aliases, check migrations, build reverse indexes and compare to the current revision. Reject an invalid update without partially replacing the working catalog.
- Swap at a defined tick or frame boundary. Detach subscriptions to retired providers, invalidate derived values and drop late replies from the old generation. Retain the last working definitions only where still safe; revoked authority takes effect immediately.
- Preserve IDs across reordering and translation. Renames need explicit aliases with cycle detection. Incompatible state needs a versioned migration, a recoverable previous copy, or a visible unresolved state. Never reinterpret old progress solely because a label matches.

## Live behavior, saves and multiplayer

Keep four kinds of information separate: **authored definitions**, **current observations**, **recorded achievements** and **player intent**. A broken build today does not erase yesterday’s milestone. Checking a personal task does not manufacture a server achievement.

An observation identifies its provider and activation, subject, contract, clock, source tick or validity interval, revision, and value or reason for absence. A stored event records something that happened; a sample describes what is known at a time. Only an explicit provider guarantee can extend a sample across unobserved time. A saved counter alone cannot prove continuity across restart, provider replacement or a reset clock.

**Implemented boundary:** an [observation monitor](packages/echo/src/features/rules/observation.blood) models a single provider activation. A typed measurement enters the predicate, an unavailable tick breaks a consecutive run, and loss of the source retires the activation. A new activation gets new state. A monitor never authenticates a caller, assigns a world identity or derives the server clock. Those belong to an approved adapter. The [station probe](docs/server-observations.md) demonstrates why a value-returning host function alone is insufficient.

**Policy for other experiences, not a settled universal law:** distinguish a met condition, an unmet condition, missing evidence and an unavailable capability. Keep the latter two out of boolean negation. A rule needing continuous evidence may restart or suspend according to its declared semantics; a planner may show a labeled estimate. Unknown time never becomes verified time. Denied information must not reveal hidden targets through diagnostics.

```mermaid
sequenceDiagram
    participant Provider as Approved provider
    participant Server as Server runtime
    participant Rule as Public rule evaluator
    participant Store as Progress store
    participant Client as Player interface
    Provider->>Server: Observation with subject and tick
    Server->>Rule: Bound inputs and prior rule state
    Rule-->>Server: Next state and explanation
    Server->>Store: Record verified progress and revision
    Store-->>Server: Confirm durable revision
    Server-->>Client: Authorized change only
    Client->>Server: Request a reward claim
    Server->>Store: Check eligibility and reserve claim identity
    Store-->>Server: Existing outcome or new reservation
```

Proposed ownership of a milestone and the start of a claim. The interface can be closed during evaluation. A reservation alone is not a delivered reward.

- **Offline and single-player:** static guides and local plans work without a remote service. Use the same authority rules on an integrated server as on a dedicated server. With no compatible server, label local-only state and disable authoritative actions.
- **Multiplayer:** bind actions to the authenticated sender, world and current membership, not client-supplied identities. Server-owned scopes include individual, team and world. A team milestone belongs to the team, not to whoever happens to be online. Joining, leaving and reward eligibility need an explicit pack policy.
- **Synchronization:** negotiate contract and catalog versions. Send permitted state and revisioned changes only. A gap requests a fresh authorized snapshot. On membership change retire old subscriptions, discard late messages from their authorization period and replace the cached view. Revocation prevents future access; it cannot recall information already disclosed.
- **Persistence:** keep public catalog data separate from private notes, shared projects, transient observations, and durable progress. Scope saves by world, owner and stable use ID. Bound and version records; distinguish missing data from read failure. A failed read never initiates a blank overwrite.
- **Unlocks:** derive access to Echo-owned articles from durable milestones. After restart, rebuild the view from those records rather than trying to replay a second unlock write.
- **External effects:** key a claim by world, eligible recipient, milestone, reward and earning cycle. Persist the pending intent before delivery. Retry only against an idempotent receiver or a proven atomic transaction. If a crash leaves delivery uncertain, reconcile rather than pay again. Defer inventory payouts until recovery is demonstrated.

## Experiences built on the library

**Implemented example:** [`echo.Reader`](packages/echo/src/features/guide/reader.blood) owns one published snapshot, the selected translations, search results, Back history and playback clock. It knows a frame’s visual key, not its pixels. For related pages, each reader stores the start of each non-root page’s sibling group and its page number. A descendant level contains whole sibling groups. This lets the reader skip unrelated entries while preserving breadth-first order, then public ID order within each group. Exact links and the nearest page on the path still take precedence. The [field guide](examples/fieldguide) supplies asset reads, input, elapsed time and a renderer. A different consumer can supply its own renderer or use text alone.

A [block card](docs/library.md#block-cards) is an authoring shorthand, not a new reader or renderer. At build time Echo resolves explicit declarations before inferring any new block subjects. At runtime the approved index bounds that decision. One validated card supplies an ordinary article and/or an inspection contribution. The offline preview uses the same reader and inspection index as the field guide.

[Optional wiki links](docs/library.md#link-pages) are not parent edges. A reader resolves exact installed pages after sorting them, adds both directions and removes duplicates. Only connected pages need a neighbor list. A missing optional page is an author warning, not a reason to lose the source page. Link choices reuse the existing result list and Back stack.

[Page sections](docs/library.md#write-sections) describe the role of each piece and name its subject. They hold no layout, colors or pictures. A consumer draws the subjects it understands and falls back to the text for the rest, so a new kind of embed needs no change in Echo. The reader remembers a section, not a scroll offset, because each consumer wraps the same page differently.

The [importer](tools/echo_index) can produce a separate lesson index. Pages are anchored in the author’s namespace. Their declarations can target other publishers. The same reader validates the assembled pack offline and in the game. If a subject has several related pages and no direct match, the reader offers a choice rather than picking the first one loaded.

| Experience | What it adds | What must remain optional |
| --- | --- | --- |
| Guide and in-game wiki | Searchable localized articles, named sections, typed embeds, contextual entry from the world or inventory, history and backlinks | A book item, a forced tutorial path, a remote website or EBI |
| Demonstrations | Timed and interactive steps, models, layers, camera tracks, annotations, pause, seek, captions and reduced motion | A live world or permission to manipulate it |
| Quests and progression | Reusable conditions, branches, research, team goals, discovery and explicit rewards | A fixed tree, a particular screen or obligatory rewards |
| Project planner | Personal or shared goals, notes, dependencies, locations, pins, task ownership and materials | A quest or an automated solver |
| Production planner | Chosen recipes, alternatives, rates, machine counts, power and byproducts where supplied | Treating chance outputs as guaranteed or inventing missing machine statistics |
| Spatial planner | Blueprints, transforms, build order, layer views, material differences and optional ghost overlays | Automatic placement, forced chunk loads or world writes |
| Echo Studio | Authoring, preview, validation, reusable templates and publishing | A fifth suite mod or a mandatory editor |

**Multiblocks (implemented locally).** [StructureLib](https://github.com/GTNewHorizons/StructureLib) is a reference for separating shape, hints and construction. Echo provides the first two as read-only data and presentation; it does not run the construction logic. The [catalog](packages/echo/src/features/planning/builds.blood) owns each validated blueprint under its exact subject and key. Publication sorts that subject’s builds once. The guide, a future EBI tab and an independent renderer borrow the same model, not copies in separate registries. The [project recipe](packages/echo/src/features/planning/recipes.blood) is optional and derived from explicit item mappings; a save stores the accepted materials, not a runtime block ID or a duplicate model. Geometry is not a machine’s rules for assembly or operation.

Marrow owns schematic codecs, coordinate and state reads and rendering services. Echo stores [sparse rows and occupied layers](packages/echo/src/base/spatial/blueprint.blood), handles [placement and comparison](packages/echo/src/base/spatial/placement.blood) and exposes bounded windows. Only the inspection entry points supply a world reader. A visible slice can be sampled on request, never as authoritative progress. The [guide renderer](examples/fieldguide/src/reader/blueprint.blood) owns projection, palette, controls and drawing budget. It has no reason to enumerate unrelated publishers or allocate a node for every cell.

**Scenes.** Represent a lesson as a bounded scene description and named steps. Start with schematic or authored states, local transforms and a seekable timeline. Replay from checkpoints; separate preview signals from authoritative events. A static capture does not simulate machine logic. Interactive simulation needs an explicit preview provider. Fall back to a labeled diagram and readable steps if isolated rendering is unavailable.

**Local projects (implemented).** [`Reader.draft`](packages/echo/src/features/guide/reader.blood) uses the displayed page and frame to edit a project. [`Projects`](packages/echo/src/features/planning/projects.blood) owns the document and validates edits before passing bytes to a storage callback. One [app](examples/fieldguide/src/client/app.blood) uses the same editor, checklist and save contract for the guide session and an opt-in local world. Only the world HUD entry point asks Marrow for save access. A failed store never replaces the accepted plan. See [controls and privacy](docs/field-guide.md#local-projects).

**Recipe selection (implemented).** A recipe is a catalog contribution about a specific typed subject. [Recipe selection](packages/echo/src/features/planning/recipes.blood) saves the exact reference and a copy of the items and quantities alongside personal rows. Removing or changing a publisher cannot replace the player’s choice or erase checkmarks.

**Production planning (proposed).** Distinguish reusable tools from consumed inputs, totals from rates, inventory from reserved stock, and expected from guaranteed results. A missing machine model should yield a partial plan. Echo does not solve production chains or read inventory.

**Studio.** Begin with editing a document and inspecting a typed contribution. Generate simple controls from field descriptions. Native extensions can add specialized controls, preview data, validation and accessible alternatives through the public path. Preserve unknown fields and kinds when saving unrelated edits. Use explicit versions for undo and concurrent edits; reject or reconcile a stale draft. Preview uses isolated data and a separate clock, with no live rewards. A player may share a private draft only through a permitted publishing action. External editors can share definitions; native-only components need a portable fallback or an honest unavailable state.

## Cost and compatibility

- Index content once per catalog revision. Resolve text for the selected locale, not as identity. Load heavy scenes, search data and preview assets lazily. Never scan all contributed definitions on every tick or draw.
- Subscribe by contract, subject and interested scope. Use change notifications or scheduled deadlines where possible. Poll only explicitly active, bounded sources with semantics that permit sampling. No background world survey. Release handles, listeners and preview resources on unload.
- Give each workload a finite limit: expanded references, asset bytes, update queue, active instances and preview work. Report overruns. A dropped observation invalidates continuity; dropping cosmetic work must not change server truth.
- Compare matched runs without Echo, with Echo idle, and with the feature active. Record pack load, resident memory, per-tick work, frame times, network bytes and visible correctness. Choose regression budgets from measurements before optimization. No target hardware or speed claim is implied here.
- **Version ownership:** Marrow resolves SDK compatibility. Echo pins the build inputs and checks the resulting instance before launch. [Instance locks](docs/library.md#instance-pins) are separate from the loader’s world metadata. Stable is the default. Nightly never advances an existing world. Latest gets features and fixes. A designated LTS gets fixes only.

## Marrow evidence

The [current new-build target](versions.json) is Marrow 0.3.26. See [native screen and key input](docs/field-guide.md#native-input-check), [independent exports](README.md#native-provider-limit) and [server readings](docs/server-observations.md#marrow-037-baseline) for the versions actually tested. Public declarations can be shared; the manifest export test still does not establish a callable native provider.

Source review at [Marrow `9fd808e`](https://github.com/MarrowMC/marrow/tree/9fd808efbe30e696f2ccc84730a8eae8a2171616). These links are evidence for design choices, **not** an Echo build, test run or guarantee that every internal package is distributed through the external SDK.

| Inspected source | Design consequence |
| --- | --- |
| [Package kinds and manifests](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/core/manifest/lib.blood#L24-L71) and [resolver examples](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/core/manifest/v2_tests.blood#L204-L240) | Library, kit and mod roles exist. A requested alias with competing providers can be ambiguous. Do not use dependency resolution as a registry of every annotation. |
| [Module boundary](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/core/abi_vtable/lib.blood#L3-L26), [SDK service slots](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/core/abi_vtable/lib.blood#L59-L98) and [network service](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/sdk/services_v2.blood#L473-L485) | Host dispatch and client/server messaging are described. These sources do not establish arbitrary native calls between independently loaded mods. |
| [Read-only assets](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/sdk/services_v2.blood#L458-L471) and [persistence and data](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/sdk/services_v2.blood#L846-L886) | Known-key reads, size limits, save errors and canonical definition lookup inform the catalog and save design. A blob API alone is not a transactional reward system. |
| [Positions and handles](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/game/world_pool/lib.blood#L40-L83), [replacement test source](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/game/world_pool/tests.blood#L201-L223) and [world reads](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/sdk/services_v2.blood#L646-L663) | A live handle and a position have different lifetimes. A loaded check matters before interpreting a numeric block or redstone reading. |
| [Progress node](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/game/progress/dag.blood#L15-L37) and [claim operation](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/game/progress/state.blood#L327-L340) | The node has four parent slots and up to 64 criteria. Reuse suitable operations without imposing that layout on all Echo definitions. A claim flag cannot prove external delivery. |
| [Recipe semantics](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/game/craft/recipe.blood#L143-L226) and [schematic model](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/game/schematic/lib.blood#L1-L12) | The [SDK consumer](tests/wayfinder/tests/schematic_tests.blood) uses Marrow’s schematic decoders. Item browsing, machine simulation and automatic placement are separate capabilities. |
| [UI controls](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/sdk/services_v2.blood#L505-L556), [GPU operations](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/sdk/services_v2.blood#L595-L615), [studio UI kit](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/kits/studio/lib.blood#L1-L10) and [simulated host examples](https://github.com/MarrowMC/marrow/blob/9fd808efbe30e696f2ccc84730a8eae8a2171616/packages/sdk/v2_tests.blood#L38-L77) | Reuse platform primitives where available. Marrow’s `kit_studio` is a visual toolkit, not the Echo editor. Test isolated rendering and actual gameplay separately from simulated-host checks. |
