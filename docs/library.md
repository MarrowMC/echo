# Echo library reference

Run the examples from the repository root. [Game setup](../README.md#run-the-minecraft-proof) is only needed for the client and host probes.

## Upgrading to the 0.4.0 preview

New builds use [Marrow 0.3.26](../versions.json) on the same Minecraft version. Build a separate instance. Existing packs and worlds keep their original sources, compiler, mod versions and locks. The [package manifest](../packages/echo/package.blood) excludes the Marrow declaration via `unloaded`, not a custom source root. Keep the workspace path `packages/echo` or adjust that one workspace-relative exclusion when embedding elsewhere.

The library requires no new capabilities. The example guide now registers its two in-world actions in Minecraft. Optional [page references](#link-pages) and [sections](#write-sections) default to an empty list, so older articles and lessons remain valid. No notebook migration or client configuration rewrite is required.

## Upgrading from 0.2.x

Version 0.3.0 consolidates the catalog, guide and projects into one [Blood package](../packages/echo) and one Marrow library ID, `echo`. This is a source change, not a world migration.

- Remove `echo_guide` and `echo_plan` from new workspace and manifest dependencies. Keep only `echo`. Replace those namespace prefixes with `echo.`. The old guide `index_json` is now `echo.lesson_index_json`, distinct from the catalog’s `echo.index_json`. Use `echo.ProjectError` for the former project `Problem` type.
- Build a separate pack. Do not edit existing locks or install both versions into one instance. The [verifier](../tools/echo_verify/src/host/pins.blood) still accepts old packs with their original pins. The field guide keeps the same mod ID, world path and profile key. The first save of a recipe or a typed personal row requires project format 2. Keep backups for older clients.

## Use the library

The [standalone workshop](../examples/workshop/README.md) demonstrates publishing a page, an inspection tip, a recipe and a signal without loading the game. Generate an editable copy with the [starter command](../README.md#use-the-library).

With the [pinned toolchain](../README.md#versions-and-upgrades), run from the repository root:

```sh
blood check
blood test
blood lint
```

Copy [packages/echo](../packages/echo) into a Blood workspace, list its directory in the workspace members and add `Dep { name: "echo", caps: [] }` to the consuming package. See the [standalone consumer tests](../tests/reader/core/contracts_tests.blood) for a complete example. The library itself requires no game, UI or filesystem capability.

```blood
let lamp = echo.Ref { id: "minecraft:redstone_lamp", kind: "minecraft:block", version: 1 }
let guide = echo.Ref { id: "harbor:signal", kind: "guide:lesson", version: 1 }
let catalog = echo.Catalog.new()
assert catalog.add(lamp, .None).is_ok()
assert catalog.add(guide, .Some(lamp.clone())).is_ok()

// The consumer only needs the public subject, not a list of add-on IDs.
let .Ok(attached) = catalog.discover(lamp) else { assert false; return }
assert attached.len() == 1 && attached[0] == guide
```

A reference has a namespaced ID, a namespaced kind and a positive contract version. Public parts use a stable `#name`. Names are case-sensitive and limited to 256 UTF-8 bytes. Each contribution can stand alone or require one target, which may be registered later. Names are unique. Matching checks the full contract at every hop.

| Public operation | Behavior |
| --- | --- |
| `discover(subject)` | Direct compatible contributions, sorted by public ID. Multiple annotations coexist. |
| `descendants(subject)` | All reachable extensions, breadth-first, with depth and leaf status. Siblings use the same stable order. The subject itself is excluded. |
| `require_path(contribution)` | Verify the path without building a list. A published snapshot uses its reachability index on success. |
| `trace(contribution)` | Follow required links back to the root. Missing, cyclic and incompatible paths fail explicitly. |
| `select(subject, kind, version, choice)` | Request an exclusive direct match. With `.None`, two matches are a conflict. A named choice must still match; it never silently falls back. This selects a definition, not a live provider. |
| `diagnostics()` | Find disconnected edges and loops without knowing an add-on ID. A missing parent is reported at the broken edge, not once for every dependent. |

### Publish for repeated reads

Use a mutable catalog while assembling the pack. When it is ready, transfer it to one immutable snapshot. The same queries work through a borrowed reader. Changes go into a different draft, so a viewer cannot observe a half-applied update.

```blood
let snapshot = echo.Catalog.publish(move catalog)
let .Ok(links) = snapshot.discover_view(lamp) else { assert false; return }
assert links.len() == 1 && links[0] == guide
let reader = snapshot.read()
let choice = Option.Some(guide.id.clone())
let .Ok(selected) = reader.select_view(lamp, guide.kind, guide.version, choice) else { assert false; return }
assert selected.id == guide.id
```

This continues the example above. Publication sorts siblings once and records which entries connect to a valid root. A successful named selection looks up the ID directly, then checks the parent and contract. The borrowed form does not copy the result. To keep an answer beyond the snapshot lifetime, use the original owned operations. Automatic selection still inspects the matching sibling group to detect ambiguity. Broken paths retain their precise diagnostics.

### Visit links without building lists

Use a [snapshot visitor](../packages/echo/src/core/snapshot.blood) to find a nearby definition, count matches or stop when a view is full. Both operations validate the entire requested path **before** calling your code. A broken path returns the same issue as `trace` and calls nothing. Return `.Continue` to keep reading or `.Stop` to finish successfully.

- `visit_path(target, visit)` passes each key from the target through the root. Stop at the first match for the nearest definition.
- `visit_descendants(target, visit)` passes the key, depth and leaf flag in the same order as `descendants`. It excludes the target. Direct children have depth 1. A valid leaf makes no calls.

This continues the lamp example. The caller chooses what to keep, not Echo.

```blood
let leaves = 0u64
assert snapshot.visit_descendants(lamp, { _, _, leaf =>
    if leaf { leaves += 1 }
    .Continue
}).is_ok()
assert leaves == 1

let found = false
assert snapshot.visit_path(guide, { key =>
    found = key.kind == "minecraft:block"
    if found { .Stop } else { .Continue }
}).is_ok()
assert found
```

Successful walks borrow keys and need no heap storage of their own. Clone a key inside the callback if you need to keep it. Callbacks, diagnostics and owned results can still allocate. The [field guide](../packages/echo/src/features/guide/reader.blood) keeps page indices only. The [inspector](../examples/inspector/src/report.blood) stops on the first excess leaf, before formatting any paths. See the [downstream tests](../tests/reader/core/traversal_tests.blood) for mixed publishers and early exits.

## Replace a catalog safely

The [session API](../packages/echo/src/core/session.blood) keeps one published snapshot and its dependent state together. Use it for a live view, a set of watches or another consumer-defined value. Plain snapshots remain sufficient for static queries.

1. Load a draft with `Catalog.load` or assemble it programmatically. `Catalog.prepare` publishes it in isolation and calls your builder. The builder can require particular paths, tolerate optional diagnostics, and return its own error type. Build new **transient** state here, not permanent rewards or other side effects.
2. Create the first session with `Session.new`. Capture `session.revision()` when requesting a replacement or subscribing to observations. Carry that exact value with the work. Reading the current revision when a queued result arrives defeats the guard.
3. End borrowed reads, then call `replace` on the single owning thread at a tick or frame boundary. The first successful replacement for that revision wins. A failed read or rejected candidate leaves the working revision and progress untouched. Successful replacement installs a fresh revision even when restoring identical content.
4. Use `apply` to deliver queued observations. A retired revision returns `.Err(.Stale)` **without invoking the callback**. A current callback runs in place; validate before mutating because a callback returning its own error does not undo writes.

```blood
// The consumer owns the meaning of this state: a count of accepted events.
let first = echo.Catalog.new()
let .Ok(start) = echo.Catalog.prepare<u64, str>(move first, { _ => .Ok(0u64) }) else { assert false; return }
let session = echo.Session.new(move start)
let source = session.revision()
assert session.apply(source, { mut count => count += 1 }).is_ok()

let next = echo.Catalog.new()
let .Ok(candidate) = echo.Catalog.prepare<u64, str>(move next, { _ => .Ok(0u64) }) else { assert false; return }
let .Ok(current) = session.replace(source, move candidate) else { assert false; return }
assert current != source
assert session.apply(source, { mut count => count += 1 }) is .Err(.Stale)
assert session.state().to_owned() == 0
```

The [external reader](../tests/reader/core/session_tests.blood) demonstrates a required route, an optional cue and a timed rule. The [Minecraft adapter](../examples/inspector/src/reload.blood) uses the same API for a different state type. Revisions are local to one running Blood runtime, not save IDs, network credentials, or proof of a publisher’s authority. Keep durable progress outside the replaced state. This is not a multi-writer or cross-mod transport.

## Import a pack

```sh
blood run echo_index.main -- examples/subjects.json examples/content catalog.json
```

Choose distinct output files outside the content directory. Neither output can replace the subjects file.

The [Blood importer](../tools/echo_index) starts with the [external subjects](../examples/subjects.json) and discovers `<publisher>/<file>.json` under the selected content directory. By default it skips hidden entries, symlinks and nested subdirectories. Add [`--guide lessons.json`](field-guide.md#build-the-indexes) to also discover `<publisher>/guide/<file>.json` and validate it against the same catalog. A source is a [block card](#block-cards), a [HUD preset](#publish-a-panel-preset) or an [array of typed declarations](../examples/content) with a `key` and a `target` (or `null` for a root). In an array, write `"target": null` explicitly for a root. An omitted or misspelled target now fails the import rather than creating an unrelated root. A source may refer to another namespace but must only declare its own. This checks naming, not publisher authentication.

The format-1 index lists subject definitions and asset keys in canonical order. Bundle the referenced assets alongside it. The pack verifier stages the exact bytes used to build both indexes. It never reopens your drafts to copy them after a client check. Only deliberate test variants change the source list, and they must still fit the byte limit. `echo.Catalog.load(index, read)` uses the caller’s text reader. No runtime directory scan is needed. The preview accepts up to 64 source files, at most 64 KiB each and 64 KiB for the index.

Keep logical IDs such as `harbor:guide/signal.json` in the index. For a Marrow asset read, [`echo.marrow_asset_hash(name)`](../packages/echo/src/base/assets.blood) returns the key for [the packed path](https://github.com/MarrowMC/marrow/blob/fba2848a94b8a32784a39b9974ced362a9e5dcd9/cli/cmd_fuse_inspect.blood#L64-L80) (`assets/harbor/guide/signal.json`) or `.None` for an invalid name. The verifier rejects symlinks in indexed source paths before copying the batch.

A malformed or unreadable listed file prevents publication. A missing or incompatible relationship instead leaves unrelated content usable. The importer reports the publishing asset, zero-based entry, expected and observed contracts, and a possible repair. If a lesson depends on that broken path, both preview and guide builds report the same source information and reject the guide before writing either index. A preview reports warnings even if its first sample fails. For example, requesting an unsupported cue version yields:

```text
access:pulse.json[0] access:pulse: bells:ready expected sound:cue@2, found sound:cue@1; update the reference or install a compatible definition
```

## Block cards

For [data-only authoring](field-guide.md#make-a-block-card), use one JSON object per file. In Blood, the same [card](../packages/echo/src/assembly/cards.blood) can be published directly:

```blood
let catalog = echo.Catalog.new()
let card = echo.BlockCard {
    block: "minecraft:oak_log",
    page: .Some(echo.Article { title: "Roof beams", text: "Place a log against a side." }),
    detail: .Some(echo.BlockDetail { label: "Grain", property: .Some("axis") }),
    materials: [echo.CardItem { item: "minecraft:oak_log", quantity: 4 }]
}
assert catalog.add_block_card("workshop:logs", card).is_ok()
let .Ok(guide) = echo.Reader.new(echo.Catalog.publish(move catalog), [], "en_us") else { assert false; return }
let .Some(log) = echo.BlockState.parse("minecraft:oak_log[axis=x]") else { assert false; return }
assert guide.follow(log.subject()) is .Ok(.Opened)
assert guide.current() is .Some(page) && page.title == "Roof beams"
```

- `page` requires `title` and `text`. `locale` defaults to `en_us`; `keywords` and [optional `links`](#link-pages) default to empty lists. `detail` is an ordinary [inspection definition](#add-block-information). Supply at least one. Invalid data or a collision rejects the whole edit.
- Direct Blood articles and decoded JSON pages share one `ASSET_LIMIT` (64 KiB) budget for the UTF-8 bytes of title, text, locale, keywords and link IDs and kinds, plus one separator byte per keyword. Only `page.text` accepts line breaks (LF or CRLF). Other controls and Unicode line or paragraph separators are rejected. JSON source files must also fit the separate 64 KiB file limit.
- `workshop/logs.json` gives the page ID `workshop:logs#page` (`echo:article` v1) and the line ID `workshop:logs#detail` (`echo:block_detail` v1). The base name is free for the block itself. Adding the other part later does not rename either. Multiple authors on one subject remain separate choices.
- A nonempty `materials` list needs a page and publishes one normal `build:recipe` v1 at `workshop:logs#recipe`. The recipe takes the page title, or “Materials” when the title exceeds the checklist name limit. Use up to 32 distinct item IDs. `quantity` defaults to one. Supply `name` for custom labels or long IDs. This is a planning offer, not a crafting recipe or a check that the item is installed.
- For a non-block page, call `catalog.add_article(key, .Some(target), article)` or use `.None` for a root. Your exact key owns the page. Targets may arrive later but must resolve before `Reader.new`. Use `add_recipe(key, recipe)` to attach multiple alternatives. [Runnable example](../examples/workshop/tests/first_tests.blood).
- Check `reader.can_follow(block.subject())` before offering a link. This does not change the search, history or selection. A line without a matching page does not imply a guide link.
- The pack builder calls `echo.index_content(subjects, assets)` to produce the canonical index and validated catalog together. It records new external block names in the index, not in the author’s namespace. It refuses to repair an unrelated dangling reference implicitly; list that shared block explicitly in the subjects file. This describes a block, not evidence it is installed.
- `Catalog.load` accepts only blocks already approved by the index or an exact declaration. A changed asset cannot invent a root at runtime. `Reader.new` and `Reader.from_pack` combine the inline pages with regular lessons. Existing declaration arrays and guide sidecars keep their original meaning.

## Link pages

Use `links` alongside `frames` in a lesson, or inside `page` in a block card. List exact **page anchors**, not translated titles, raw block IDs or screen positions. For example, [Keeper](../tests/addons/keeper/guide/marker.json) adds a link to a public step owned by Harbor:

```json
{"links": [{"id":"harbor:signal#test", "kind":"guide:step", "version":1}]}
```

`Reader.new` resolves these links once. The destination gains a backlink without editing its file. Reciprocal links and duplicate references share one connection, ordered by public ID. Self-links are ignored. The catalog’s required parent links are separate: reading in a circle is allowed, circular dependencies are not.

- `reader.related_count()` returns the current page’s installed connections without allocating. `reader.open_related()` returns `.Opened` for one, `.Choices` for several, or `.NoMatch` without changing state. Use `enter` and `back` as for any other chooser. Even past the 32-stop limit, `back` keeps a route to the original search, not just the most recent pages.
- `page.links` preserves the outgoing references as written. The author tool warns about missing pages and incompatible versions, but keeps the source article usable. A malformed reference rejects the page. There is no fallback to a nearby page or to another version.

## Write sections

A lesson can carry its explanation in **named sections**. A section says what a piece of the page is and what it is about, never how it looks. Fonts, colors and spacing belong to the consumer. This is a complete `yard/guide/gate.json` for the [arch below](#publish-a-blueprint):

```json
{
  "anchor":{"id":"yard:gate","kind":"yard:build","version":1},
  "sections":[
    {"id":"raise","kind":"Heading"},
    {"id":"posts","kind":"Step"},
    {"id":"beam","kind":"Step"},
    {"id":"arch","kind":"Embed","subject":{"id":"yard:arch","kind":"yard:layout","version":1}}
  ],
  "editions":[{
    "locale":"en_us","title":"Garden gate","summary":"Build an arch to walk through.","keywords":["arch"],"captions":{},
    "section_texts":{
      "raise":"Raise the arch",
      "posts":"Place one stone brick on each side of a one-block gap.",
      "beam":"Lay {beam} stone bricks across the top.",
      "arch":"The finished arch is two blocks high."
    }
  }],
  "frames":[]
}
```

`sections` is shared by all translations and fixes the reading order. Each edition maps section IDs to nonblank text in `section_texts`. The order of those keys does not matter. Search includes the translated text. A lesson may have both frames and sections. The [signal lesson](../examples/content/harbor/guide/signal.json) uses all six kinds in two languages.

**Upgrading from the preview:** Rename `Edition.texts` to `Edition.section_texts` in Blood. Existing JSON files can still use `"texts"`. The decoder rejects an edition with both keys, and the encoder writes only `"section_texts"`. The reader still exposes `page.section_text(i)`.

| Kind | Meaning |
| --- | --- |
| `Heading` | Starts a part of the page. Its text is one line of at most 256 UTF-8 bytes. |
| `Text` | A paragraph. This is the default when `kind` is omitted. |
| `Bullet` | One entry of a list. |
| `Step` | One numbered instruction. Do not write the number: `page.step_number(i)` counts from one and starts again after each heading. |
| `Note` | A remark or warning set apart from the main text. |
| `Embed` | Something to show: a build, an item, a recipe or a kind of your own. It requires `subject`. |

- Any section may name a `subject`, an exact public reference. Echo does not draw it. Show it if you know the kind, otherwise use the text. For a link, check `reader.can_follow(subject)` before calling `follow`. A subject can also lead back to the page already open. The author tool warns about a subject missing from the catalog and keeps the page. A subject adds no backlink; use [`links`](#link-pages) for that.
- A page holds at most `SECTION_LIMIT` (256) sections. Section IDs follow the same rules as frame IDs: unique, nonblank, on one line and at most 256 UTF-8 bytes. A misspelled field, an unknown kind, an embed without a subject, a missing translation or a text for an unknown section rejects the page and names the section. The ordinary 64 KiB file limit still applies. Block cards do not have sections.
- In a view, read `page.sections[i]` with `page.section_text(i)`. Report the section at the top of the view with `reader.read_to(i)`, and `back` returns to it. `reader.section()` is zero at the first section and on a page without any. `reader.open_section(anchor, "beam")` opens the exact page at a named section, or returns false and leaves the view unchanged. A project pin still names a frame, not a section.

To keep numbers out of the text, load the lessons first, fill in the values and then build the reader:

```blood
let .Ok(lessons) = echo.load_lessons(index, read) else { assert false; return }
for i in 0..lessons.len() {
    assert lessons[i].fill({ name => if name == "beam" { .Some("3") } else { .None } }).is_ok()
}
let .Ok(reader) = echo.Reader.new(move snapshot, move lessons, "en_us") else { assert false; return }
assert reader.open_section(gate, "beam")
```

Here `index` is a [lesson index](field-guide.md#build-the-indexes), `read` supplies the listed assets, and `snapshot` publishes `yard:gate`. `fill` replaces `{name}` in the title, summary, section texts and captions of every edition, so search finds the values too. Write `{{` and `}}` for literal braces. A name without a value, an empty `{}` or a loose brace returns an error with its locale and place, and leaves that lesson as it was. So does filled text that passes 64 KiB in one language. `Reader.load` and `Reader.from_pack` do not fill anything and show braces as written.

## Publish a blueprint

A blueprint describes **what goes where**, not whether a machine is allowed to run. It works without a lesson, a renderer, EBI, a game world or a recipe. A mod can call `catalog.add_blueprint(key, target, move spec)` or supply the same definition in a normal declaration array. Here is a complete example for `yard/arch.json` inside your own pack:

```json
[
  {"key":{"id":"yard:gate","kind":"yard:build","version":1},"target":null},
  {
    "key":{"id":"yard:arch","kind":"yard:layout","version":1},
    "target":{"id":"yard:gate","kind":"yard:build","version":1},
    "blueprint":{
      "name":"Stone arch",
      "palette":[{"state":"minecraft:stone_bricks","name":"Brick"}],
      "runs":[
        {"x":0,"y":0,"z":0,"part":0},
        {"x":2,"y":0,"z":0,"part":0},
        {"x":0,"y":1,"z":0,"part":0,"length":3}
      ]
    }
  }
]
```

Each run starts at a signed local block position, uses a zero-based palette slot and extends along +X. Length defaults to one. The hole under the arch is **unspecified**, not a demand for air. Overlapping runs, empty runs, invalid state strings, bad slots and overflowing endpoints fail before registration. The [stand](../examples/content/harbor/lesson.json) also sets `as_recipe: true` and supplies an exact `item` reference and label for each used part. Equal item references count together, even across different states. No item is inferred from a block. A blueprint title and each optional part label can use up to 256 UTF-8 bytes on one line. A project offer needs nonblank names of at most 48 UTF-8 bytes and at most 32 distinct items. An oversized checklist fails rather than dropping rows. A declaration cannot also carry `recipe` or `payload`. New data for a custom contract goes inside `payload`, not in an unknown declaration field.

To show the arch, attach a lesson to `yard:gate`. Supply a caption named `build` in each edition and [use the exact build key in that frame](../examples/content/harbor/guide/signal.json):

```json
{"id":"build","duration_ms":3000,"blueprint":{"id":"yard:arch","kind":"yard:layout","version":1}}
```

A frame with a blueprint may also provide a renderer-specific `visual`. A frame accepts only `id`, `duration_ms`, `visual` and `blueprint`. An explicit blueprint is required to resolve against that exact page, kind and version. It cannot silently switch to another supplier. The public entry points all borrow from the same published snapshot:

- **Browser:** `snapshot.blueprints(anchor)` returns just the direct offers in ID order. Each has a `key` and a `model`. `snapshot.blueprint(anchor, key)` selects one without scanning siblings. `reader.blueprint()` follows the active frame. [Independent consumer tests](../tests/reader/content/blueprint_tests.blood) exercise all three.
- **Drawing:** `model.layers()` lists occupied heights bottom up. Use each layer’s `first` and `count` to page in Y, Z, X order. `model.visit(start, limit, emit)` returns the next ordinal even if the callback stops early. `visit_row(start, width, emit)` clips whole runs without expanding the off-screen prefix. `part_at(pos)` looks up a single change. Use `parts()` with `totals()` or a layer’s `totals` for counts by palette slot.
- **Checking:** `BlueprintPose` reflects local X if requested, rotates clockwise around local zero as seen from above, then translates to `origin`. `project` and `local` fail on coordinate overflow. Only positions move; property values such as `facing` are literal, not inferred transformations. `compare_window(pose, start, limit, read)` asks for at most the requested number of observations. Supply `.Empty` only for confirmed empty space, `.Loaded(state)` for an actual block, and `.Unknown` for missing evidence. Extra properties are ignored. An absent required property is unknown unless another required value already proves a difference. A gap in the plan never triggers a read.

## Use a Marrow schematic

Keep file parsing in [Marrow’s schematic package](https://github.com/MarrowMC/marrow/blob/fba2848a94b8a32784a39b9974ced362a9e5dcd9/packages/game/schematic/lib.blood). A consumer decodes the file with `schematic.decode_schematic_auto(bytes, max_voxels)`. Translate its palette once into optional `echo.BlockPart` values. Map ignored states to `.None` by identity, not by slot number. Build an `echo.BlockVolume` with its dimensions and offset, then call `echo.BlueprintSpec.from_volume(name, volume, palette.view_of(), source.blocks.view_of(), max_runs)`. The indices stay in Marrow’s YZX order, with X fastest. The [working adapter and codec round trips](../tests/wayfinder/tests/schematic_tests.blood) cover Sponge v2/v3, vanilla structure NBT and Litematica.

The voxel limit bounds decoding. The independent run budget bounds the resulting sparse model. The adapter takes only geometry and block states, not entities or inventory data. It does not install a file picker or bypass the [pack limits](#import-a-pack). Use `Blueprint.compile(move spec)` for a private preview or publish the spec as above.

## Define an extension

Use [`echo.Extension<Input, Decision, View>`](../packages/echo/src/core/extensions.blood) for behavior supplied by a Blood consumer. The record type owns validation, the decision and its presentation. Echo owns exact selection and the lifetime of the decoded data. No renderer, game service or global registration is required.

```blood
namespace guest

@derive(Copy, std.Json)
priv struct Level { minimum: u32 }

impl echo.Extension<u32, bool, str> for Level {
    fn contract() -> (str, u32) { ("mill:level", 1) }

    fn validate(level: Level, target: echo.Ref) -> Result<(), str> {
        if target.kind != "mill:tank" || target.version != 1 { return .Err("Expected a v1 tank") }
        if level.minimum > 100 { return .Err("Invalid percentage") }
        .Ok(())
    }

    fn evaluate(level: Level, percent: u32) -> bool { percent >= level.minimum }

    fn present(_level: Level, ready: bool) -> str {
        if ready { "Ready" } else { "Refill" }
    }
}

test "a linked extension needs no game or renderer" {
    let tank = echo.Ref { id: "plant:coolant", kind: "mill:tank", version: 1 }
    let key = echo.Ref { id: "yard:gauge", kind: "mill:level", version: 1 }
    let catalog = echo.Catalog.new()
    assert catalog.add(tank, .None).is_ok()
    assert catalog.add_payload(key, tank, Level { minimum: 35 }).is_ok()
    let snapshot = echo.Catalog.publish(move catalog)
    let .Ok(gauge) = snapshot.bind<Level, u32, bool, str>(tank, .None) else { assert false; return }
    assert gauge.present(gauge.evaluate(34)) == "Refill"
    assert gauge.present(gauge.evaluate(35)) == "Ready"
}
```

Instead of `add_payload`, a publisher can put the same contribution in `yard/gauge.json`. The target must already exist in the catalog or arrive from another source before binding.

```json
[
  {
    "key": {"id":"yard:gauge","kind":"mill:level","version":1},
    "target": {"id":"plant:coolant","kind":"mill:tank","version":1},
    "payload": {"minimum":35}
  }
]
```

- **Load:** The importer checks the publisher and link structure, not the rules of every downstream mod. A payload needs a parent and cannot share a declaration with `recipe`. A plain link can still be discovered. JSON cannot install code or grant access to another mod.
- **Bind:** The linked type supplies its own kind and version. `.None` requires exactly one compatible direct offer. Use `.Some("yard:gauge")` to choose by ID. Multiple matches return `Ambiguous`. A missing, malformed or rejected payload returns `InvalidExtension` with the selected ID, reason and source location when loaded from a pack. Echo never tries a different provider after rejection.
- **Run:** The binding owns its key, target and validated definition. Evaluation and presentation take no asset callbacks. The consumer supplies the sample, decides whether to use the result and renders the view. A decision is not proof of an authoritative event.
- **Reload:** Build a replacement before dropping the working binding. An owned binding does not automatically follow a changed catalog. For asynchronous work, use `Catalog.prepare` and [session revisions](#replace-a-catalog-safely) as in the [kiln alarm tests](../tests/reader/core/extension_tests.blood). A stored binding alone does not protect a queued task from stale delivery.

## Add block information

[Block info](field-guide.md#block-inspection) displays a registry identity even without an article. Use a [card](#block-cards) for a standalone line. For a full declaration, register the subject in your catalog and add a contribution in your publisher’s folder. Here is the complete [meter example](../tests/addons/meter/lamps.json):

```json
[
  {
    "key": {"id":"meter:light", "kind":"echo:block_detail", "version":1},
    "target": {"id":"minecraft:redstone_lamp", "kind":"minecraft:block", "version":1},
    "payload": {"label":"Light", "property":"lit", "values":{"false":"Off", "true":"On"}}
  }
]
```

The label belongs to the author. Choose exactly one of `property` (an observed state property) and `text` (a static note, as in [Keeper](../tests/addons/keeper/notes.json)). An optional `values` map on a property translates exact values. Unknown properties and unmapped values contribute nothing; `false` and `0` are real observations. Labels, notes and translated values must be nonblank, single-line text of at most 128 UTF-8 bytes. For your own fields, `echo.fits_line(text, max_bytes)` checks the UTF-8 size and rejects C0/C1 controls, DEL, U+2028 and U+2029. Check for blank text separately if your field requires a value. The indexer rejects invalid matching declarations before writing either output, with the publisher and entry number.

The same public operations work in a standalone Blood consumer:

```blood
let .Some(state) = echo.BlockState.parse("minecraft:redstone_lamp[lit=false]") else { assert false; return }
let catalog = echo.Catalog.new()
assert catalog.add(state.subject(), .None).is_ok()
let key = echo.Ref { id: "port:light", kind: "echo:block_detail", version: 1 }
let rule = echo.BlockDetail { label: "Lit", property: .Some("lit") }
assert catalog.add_payload(key, state.subject(), rule).is_ok()
let snapshot = echo.Catalog.publish(move catalog)
let .Ok(details) = snapshot.block_details() else { assert false; return }
let rows = 0u64
details.visit(state, { source, label, value =>
    assert source == key && label == "Lit" && value == "false"
    rows += 1
    .Continue
})
assert rows == 1
```

- **Load once:** [`Snapshot.block_details()`](../packages/echo/src/features/ui/inspection.blood) validates compatible providers and returns an owned index. Build a replacement before discarding a working index. Only directly attached contributions to the exact connected `minecraft:block` version 1 subject apply. No loose name matching.
- **For author tools:** `details.visit_rules({ target, source, rule => ... })` visits validated definitions in contribution ID order within each block. Return `.Stop` to end the scan. The [offline preview](../tools/echo_index/src/main.blood) can suggest sample inputs from these definitions without guessing world state.
- **On target change:** resolve the complete registry name with Marrow and parse it with `BlockState.parse`. Use `subject()` for the guide and `property(name)` for raw readings. A numeric state ID is a local cache key, never a bookmark. The [client](../examples/fieldguide/src/shared/inspection.blood) rechecks the aimed cell and drops the card on a miss or unknown state.
- **Other kinds of information:** `snapshot.inspectors<T, I, D, V>()` uses the same [extension contract](#define-an-extension) as `bind`. Instead of choosing one winner, `visit(subject, current_input, emit)` evaluates all exact providers in public-ID order, stopping at `.Stop`. See the [two independent kiln providers](../tests/reader/content/inspection_tests.blood). A machine display should pass a fresh sample when its readings change, even if the block stays the same. The sample guide reads block states only. Data does not install code, grant permissions or expose another mod’s private state.

For a sampled block, `details.explain(block, shown, missing)` visits just that subject’s rules in ID order. The missing callback gets the source and property name, so a preview can distinguish an absent property from an unmapped value without scanning unrelated rules. Either callback can stop the walk.

For authoring tools, `inspectors.visit_definitions(target, emit)` visits each validated provider’s key and borrowed definition in the same order without asking for a measurement. The [external kiln consumer](../tests/reader/content/inspection_tests.blood) exercises this path. For an owned block result use `snapshot.bind<echo.BlockDetail, echo.BlockState, Option<str>, Option<echo.BlockLine>>`, then evaluate and present it. For rendering, prefer `details.visit`: it borrows the label and value, including long strings and translations, only for the callback.

## Place a panel

Use [`Panel.place`](../packages/echo/src/base/layout.blood) with a logical viewport, not framebuffer pixels. For example, center a status panel above a reserved 48-pixel strip. The caller supplies the reservation; Echo does not assume a particular hotbar or GUI scale.

```blood
let status = echo.Panel {
    width: 122.0f32, height: 36.0f32, min_height: 36.0f32,
    horizontal: .Center, vertical: .End
}
let safe = echo.Insets { left: 8.0f32, right: 8.0f32, bottom: 48.0f32 }
let .Some(rect) = status.place(427.0f32, 240.0f32, safe) else { assert false; return }
assert rect.x == 152.0f32 && rect.y == 156.0f32
assert rect.y + rect.h == 192.0f32
```

Set `horizontal` and `vertical` independently to `.Start` (default), `.Center` or `.End`. Insets default to zero. Echo rounds the available space inward to whole pixels and fits the preferred dimensions, down to the minimums (one pixel by default). It returns `.None` for invalid dimensions, negative insets, non-finite values or too little space. The caller chooses whether to switch to a compact design or omit the panel.

Use the returned `x`, `y`, `w` and `h` for both clipping and interaction. Recompute on resize. This function has no renderer, persistent state or heap allocation. It does not detect other overlays or replace vanilla screens.

## Share a live value

A [signal](../packages/echo/src/features/ui/signal.blood) belongs to the caller. Sample it once per increasing frame number and borrow the result from the screen or overlay. A duplicate or older frame returns false without running the callback. A missing measurement is a real update: it clears the previous value. Reading any other frame returns `.None`. Use one frame clock per signal; recreate it when the clock resets. This is a linked API, not a global runtime registry.

```blood
let key = echo.Ref { id: "mill:power", kind: "mill:readout", version: 1 }
let .Some(power) = echo.Signal.new<u64>(key, "Output", "W") else { assert false; return }
assert power.sample(12, { => .Some(80) })
assert power.read(12) is .Some(watts) && watts == 80
assert power.sample(13, { => .None })
assert power.read(13).is_none()

let .Ok(profile) = echo.HudProfile.open("pilot", .None) else { assert false; return }
let draft = profile.clone()
let right = echo.Widget { visible: true, horizontal: .End, scale: 125 }
assert draft.set(power.key(), right).is_ok()
let bytes = ""
assert draft.save({ json => bytes = json.clone(); true }).is_ok()
let .Ok(restored) = echo.HudProfile.open("pilot", .Some(bytes)) else { assert false; return }
let widget = restored.get(power.key(), echo.Widget {})
let size = echo.Panel { width: 80.0f32, height: 24.0f32 }
assert widget.place(400.0f32, 240.0f32, size) is .Some(r) && r.x == 300.0f32
```

- **Publisher:** provide a valid reference, a nonblank label (96 UTF-8 bytes maximum) and a unit (32 bytes maximum, empty for unitless). A [noncopy reading](../tests/reader/interface/signal_tests.blood) can contain a name and quantity. The consumer decides how to format it.
- **Player:** a [HUD profile](../packages/echo/src/features/ui/hud.blood) holds up to 64 overrides and 64 KiB encoded. The lookup matches ID, kind and version. A missing key uses the current publisher default. `reset(key)` removes only that override. Do not rebuild the profile from available publishers: their absent peers may return.
- **Host:** pass `.None` only for a confirmed missing document. Keep the active profile while editing a clone. Adopt the draft only after the save callback accepts the complete replacement. The owner label detects a mismatch; it does not authenticate the user. Keep world and profile selection outside the library.
- **Placement:** widgets default to hidden, top left and 100%. Scale applies to the preferred size and readability floor, not insets. Supply earlier rectangles as the final argument to `Widget.place` to avoid overlap. A widget shifts vertically within its column, or returns `.None` if hidden, outside 75–200%, or unable to fit. The host scales the contents and chooses priority. See the [dashboard](../examples/fieldguide/src/hud/dashboard.blood) and [edge cases](../tests/reader/interface/hud_tests.blood).

## Compose a HUD

For a linked signal, call `panel.include(signal)` or `panel.include(signal, .Gauge, .BelowHalf, "Boiler")`. This copies the exact contract, not the measurement, and rejects invalid captions and full panels before editing. The [built-in presets](../examples/fieldguide/src/hud/starters.blood) and the player’s **+ Reading** button use this same method.

A [player panel](hud.md) belongs to the same profile as the individual widgets. The profile records intent, not screen pixels or sampled values. Any linked Blood consumer can publish its own units and select its own renderer. For example, a pressure warning does not have to know anything about Minecraft:

```blood
let power = echo.Ref { id: "mill:steam", kind: "mill:pressure", version: 1 }
let .Ok(profile) = echo.HudProfile.open("pilot", .None) else { assert false; return }
let line = echo.HudLine { source: power, caption: "Boiler", style: .Gauge, condition: .BelowHalf }
let panel = echo.HudPanel {
    widget: echo.Widget { horizontal: .End, visible: true },
    lines: [line.clone()]
}
assert profile.set_panel(move panel).is_ok()
assert line.matches(.Some(echo.HudLevel { value: 35, total: 100 }))
assert !line.matches(.Some(echo.HudLevel { value: 50, total: 100 }))
```

1. **Resolve on edit or catalog change.** Iterate `profile.panels()` and bind each visible line to a source matching its complete `Ref`. Keep unresolved lines in the profile. The [example binder](../examples/fieldguide/src/hud/panels.blood) prepares local indexes and widget IDs once. This is not automatic discovery of unlinked mods.
2. **Sample on demand.** Union the needs of standalone widgets and panels. Sample each [signal](#share-a-live-value) once. Skip a missing current-frame value before calling `line.matches(level)`. A present text reading can have no level. Only `.Always` matches without a positive capacity. [World readings](../examples/fieldguide/src/hud/world_readings.blood) are an optional adapter, not a permission of the library.
3. **Measure and paint.** Count only the matching rows. Give the resulting size and occupied bounds to `panel.widget.place`. Interpret `.Pair`, `.Value` and `.Gauge` in your presentation layer. A gauge should retain its numeric text. Do not infer a capacity from that text.
4. **Save once.** A panel holds 1–8 rows; a caption is at most 48 UTF-8 bytes on one line. One panel per anchor, nine total. `move_panel` takes two (horizontal, vertical) pairs and refuses an occupied destination. Removing a panel does not remove independent widget overrides. Widget-only profiles retain format 1; the first custom panel uses format 2 so an older writer cannot discard it. The same owner check and 64 KiB total limit apply. [Round-trip and boundary tests](../tests/reader/interface/panel_tests.blood) cover the public contract.

## Publish a panel preset

Pass a panel built from linked signals to `panel.preset("Boiler watch")`. The result contains its name, scale and rows. Encode it with `std.json.encode(preset)` to share [a publisher file](hud.md#share-a-panel), or register it directly:

```blood
let source = echo.Ref { id: "mill:steam", kind: "mill:pressure", version: 1 }
let row = echo.HudLine { source, style: .Gauge, condition: .BelowHalf }
let preset = echo.HudPreset { name: "Boiler watch", lines: [move row], scale: 125 }
let catalog = echo.Catalog.new()
assert catalog.add_hud_preset("mill:watch", move preset).is_ok()
let snapshot = echo.Catalog.publish(move catalog)
let offers = snapshot.hud_presets()
assert offers.len() == 1 && offers[0].key.id == "mill:watch#panel"
let .Ok(draft) = echo.HudProfile.open("pilot", .None) else { assert false; return }
assert draft.start_panel(offers[0].preset, .Start, .Center).is_ok()
assert draft.start_panel(offers[0].preset, .Start, .Center) is .Err(.Duplicate)
```

The [catalog](../packages/echo/src/assembly/presets.blood) publishes a root of kind `echo:hud_preset`, version 1. It does not register the referenced signals. The sorted slice borrows from the snapshot. Match each row against your own providers before offering the preset. The player chooses the anchor, even if another author used the same display name. Use `start_panel` for an empty position and `set_panel` for deliberate replacement. Save the edited profile as usual.

## List mods and open settings

[`echo.ModDirectory`](../packages/echo/src/features/ui/mods.blood) takes an ordered snapshot, not a loader dependency. Supply one `ModEntry` per real package with its stable ID, display name, version and status. Use an empty version when the host does not know it. An empty name falls back to the ID. Duplicate IDs and multiline display text are rejected before publication.

1. Set `settings_provider` to the ID of the mod offering the editor, including the target itself for its own editor. Leave it absent for read-only entries. Both the target and provider must be present and enabled. A library does not need a live hook slot to appear in the list.
2. Call `search`, then read `count()` and `result(i)`. The filter matches all words across names, IDs and versions. Keep the selected ID, not the filtered row number.
3. Offer a settings button only when `provider(id)` returns a row. Before dispatch, ask for a fresh snapshot and call `shown.same_settings(id, fresh)`. This checks both IDs, versions and availability, not runtime authorization. A matching name is never authority.

The [guide adapter](../examples/fieldguide/src/mods/catalog.blood) decodes [Marrow’s catalog](https://github.com/MarrowMC/marrow/blob/62cfe63cf2b5819fadf034c956edc7299b90c1a7/packages/core/manifest/catalog.blood#L698-L706) on demand. For every entry, including the guide itself, [the browser](../examples/fieldguide/src/mods/browser.blood) passes only the target ID to `marrow.Ui.open_mod_config`. The host chooses the provider, enforces permissions and returns control when the child closes. A menu row is not permission to read or write that mod’s files. See the [standalone tests](../tests/reader/interface/mods_tests.blood) and [SDK screen tests](../examples/fieldguide/tests/client/mods_tests.blood).

## Edit settings

For mod-wide options, declare `has_config_screen: true` in `marrow.blood` and export a pure `pub fn config_schema() -> content.CfgSchema`. Use `content.CfgSchema.for_mod` with the owning mod ID so enum labels are scoped correctly. [Marrow](https://github.com/MarrowMC/marrow/blob/62cfe63cf2b5819fadf034c956edc7299b90c1a7/site/content/docs/first-keybind-config.md#L255-L280) provides the editor, persistence, server-side access rules and reload dispatch. The guide reads normalized defaults with `marrow.cfg_read`; no `.Save` grant is needed to read them. A server-only schema can be offered in singleplayer, not on a remote server.

For a temporary view or a per-world override, use [`echo.Settings`](../packages/echo/src/features/ui/settings.blood) to edit options your mod already owns. No game services are required. Each field has a unique, nonblank key of up to 1,024 UTF-8 bytes, a label, the current value and a default. The mod chooses the value format and decides which fields are editable.

```blood
let field = echo.Setting {
    key: "map.tiles", label: "Tile size", value: "32", default_value: "16", mode: .Restart
}
let .Ok(draft) = echo.Settings.new([move field]) else { assert false; return }
draft.search("tile")
assert draft.count() == 1 && draft.reset("map.tiles").is_ok()
let size = "32"
let result = draft.apply({ changes =>
    if changes[0].previous != size { return .Err("Map settings changed") }
    size = changes[0].value.clone()
    .Ok(())
})
assert result is .Ok(.RestartNeeded) && size == "16"
```

- Search matches all words across the key, label and help text. Use `result(index)` for the current list and `set(key, value)` or `reset(key)` for edits. A hidden edit still counts. Dropping the draft cancels it.
- `.Live` is the default. `.ReadOnly` refuses both edits and resets. `needs_restart()` describes pending changes. After acceptance, `.RestartNeeded` tells the caller to show a notice, not to restart the game. Echo does not decide when an option takes effect.
- `apply` calls the writer once with changed keys in declaration order, including their previous and proposed values. No changes means no call. The writer must validate every value, recheck ownership and accept or reject the entire batch. An error preserves the draft; Echo cannot roll back external writes.

The [field guide](../examples/fieldguide/src/shared/preferences.blood) uses Marrow’s `content.CfgSchema` and `CfgStore` for booleans and choices. Its F8 editor projects that same schema into a draft. It accepts only `.Client` changes, then replaces one local preference document when world saves are enabled. It never writes the global defaults. It does not edit other mods’ files. The [standalone consumer](../tests/reader/interface/settings_tests.blood) also exercises read-only fields, rejected writes and restart reporting.

### Settings in a second mod

The [reference inspector](../examples/inspector/src/settings.blood) uses the same draft API as the guide, without loading the guide, opening a menu or binding a key. It is a separate example of **using a linked library**, not of calling another running mod.

1. Define stable keys and defaults in `display_draft`. Here `row_height` is live, and `startup` is a catalog name for the next launch. These policies belong to the mod, not Echo.
2. The [opt-in entry](../examples/inspector/src/hooks/settings_entry.blood) receives one JSON object of string values through the host’s `inspector.edit` configuration key. For example: `{"row_height":"17","startup":"tides"}`. The first edit works even before the first HUD draw. Unknown or duplicate keys reject the whole request. A form could submit the same edits. This example uses the configuration hook, not a player-facing settings browser.
3. Stage the submitted fields by key. In the writer, check the height (11–18 here) and prepare the proposed catalog and its queries before writing anything. A missing catalog rejects the height too. The caller discards a rejected request; a screen can instead keep its draft for correction.
4. Save both choices in one versioned `display` entry via Marrow’s [mod-scoped configuration](https://github.com/MarrowMC/marrow/blob/fba2848a94b8a32784a39b9974ced362a9e5dcd9/packages/sdk/services_v2.blood#L3969-L3995). Read it back before changing the live report. Spacing changes immediately; the running catalog remains unchanged. The next process selects the stored catalog when the inspector opens.

Only the settings variant requests `.Save`, not `.WorldWrite`. Unlike the guide’s world notebook, this preference belongs to the game installation. Readback tests acceptance in memory; it does **not** prove crash durability. Do not reuse the inspector’s ID for a published mod.

To try the [scenario](../tools/echo_verify/src/scenarios/harbor.blood), use the [pinned setup](../README.md#versions-and-upgrades) and a fresh output directory:

```sh
blood run echo_verify.main -- pack --case settings --prepare --out dist/inspector-demo
```

Use `dist/inspector-demo/settings/mods` as the buildable source example. Remove `--prepare` and choose a new output path to [run Minecraft](field-guide.md#live-prerequisites). The live check rejected an unknown catalog and an out-of-range height. The accepted edit kept six paths at height 17. On relaunch, without a new edit, the extra Tides path appeared and the height remained 17 (91/91 checks on Minecraft 26.4.1).

## Use rules without Minecraft

```sh
blood run research.main -- examples/research/voyage.json
```

The [research CLI](../examples/research) defines a voyage leg by route and stop. It checks wind against a typed threshold and requires three consecutive qualifying ticks. Stop 2 cannot inherit progress from stop 1. A missing sample resets the streak, which completes on tick 7 in this example.

Use a `Watch<Subject, Predicate, Sample>` for a configurable rule. Feed it measurements, not booleans calculated elsewhere. Echo owns the active definition and consecutive-tick state. An external mod can implement [its own predicate and identity](../tests/reader/rules/watch_tests.blood) without changing Echo.

```blood
let mild = echo.Threshold { comparison: .AtLeast, value: 7u32 }
let .Some(watch) = echo.Watch.new<str, echo.Threshold<u32>, u32>(mild, 3) else { assert false; return }
let _ = watch.observe("bay", 1, .Some(7u32))
let _ = watch.observe("bay", 2, .Some(7u32))
let strong = echo.Threshold { comparison: .AtLeast, value: 12u32 }
assert watch.configure(strong, 3) is .Reset
let .Some(progress) = watch.observe("bay", 3, .Some(12u32)) else { assert false; return }
assert progress.elapsed == 1 && !progress.met()
```

- Equal definitions keep the current run. Changing the predicate or required duration resets it without admitting old ticks. Configuring zero ticks leaves the prior definition and evidence untouched. A predicate’s equality must include everything that determines its meaning.
- One watch belongs to one project or owner on one monotonic clock. Choose a subject type whose equality captures continuity. Start a new watch for a new clock or provider activation. A missing sample breaks the run; duplicate and older ticks are ignored. `Progress.explain()` describes the current result, not a reward.
- `Threshold<T>` accepts ordered measurements, returning no evidence for unordered values. `Duration<S>` remains available as a low-level primitive for already computed evidence; it cannot detect a change in the predicate that produced a boolean.

## Distinguish an observation from a missing value

Use a [monitor](../packages/echo/src/features/rules/observation.blood) when an adapter can lose a measurement or its ability to observe at all. A monitor wraps a watch and owns the last accepted assessment. The measurement and fault types belong to the consuming mod, not a list maintained by Echo.

```blood
let dark = echo.Threshold { comparison: .Equal, value: 0u8 }
let .Some(meter) = echo.Monitor.new<str, echo.Threshold<u8>, u8, str>(dark, 1) else { assert false; return }
let gap = meter.record("pier", .Unavailable { tick: 9, reason: "not loaded" })
assert gap is .Some(.Unavailable("not loaded"))
let read = meter.record("pier", .Measured { tick: 10, value: 0 })
assert read is .Some(.Evaluated(p)) && p.met()
```

- `Measured` carries a source tick and a value. Zero is a value. The predicate may itself return no decision.
- `Unavailable` carries a source tick and explanation. It breaks continuity without inventing a value. Late and duplicate ticks leave the previous assessment intact.
- `Unsupported` retires the **whole source activation**. No tick is required because the clock itself may be unavailable. A fresh monitor is required for recovery. `record` returns `.None` when a report is ignored; `latest` borrows the last accepted result.

An observation is **not** a credential. Only the host adapter decides whether it has a real measurement and a trustworthy tick. Guard queued observations, including terminal faults, with the issuing [session revision](#replace-a-catalog-safely). The [external consumer](../tests/reader/rules/observation_tests.blood) shows how to restart a provider without inheriting its previous 99 ticks.

## Instance pins

[Echo’s verification tools](../tools/echo_verify/src/host/pins.blood) read [versions.json](../versions.json). The [Marrow policy](https://github.com/MarrowMC/marrow/blob/fba2848a94b8a32784a39b9974ced362a9e5dcd9/site/docs/specs/VERSIONING.md) separates stable and opt-in development builds from Minecraft support tracks. Echo does not poll for upgrades.

- **Compatibility is not selection.** The SDK range in each `marrow.blood` is checked by Marrow’s resolver. Minecraft targets are exact. The manifests identify the version of the library and client, independently from the save schema and content contract versions.
- **Build once per directory.** Set `MARROW_SDK` to the intended clean Git source checkout. The native verifier compiles a temporary CLI and records the exact Git revision. The compiler emits `marrow.lock` with each mod’s source digest. Echo adds a create-only `marrow.lock.json` with those exact IDs, versions and digests, the verified pack digest, channel and runtime pins. Empty `layers` describe a local build, not a registry download. Keep both files next to the `.clot`. Live runs rebuild the CLI, native library and Java host together from a temporary copy of the same Git revision. Ignored output from earlier checkouts is not part of the build.
- **Recheck without upgrading.** Use the original Marrow checkout, Blood compiler, channel and track. For old packs the saved Minecraft, runtime and mod versions take precedence over new release defaults. Even if `latest` advances, the old pack still means exactly the version it was built for. The [verifier](../tools/echo_verify/src/packs/artifacts.blood) checks the toolchain, compiled metadata and both locks. `versions` lists the exact `id@version` pairs in ID order only after these checks and any requested world check pass. It never fetches releases, installs software, converts a save or rewrites a mismatch. After updating the build default to 0.3.7, we rechecked a 0.3.6 guide with its original SDK. The pack and both lockfiles stayed byte-identical. Make a separate build if you intentionally change the target.
- **World check.** `--world` reads an existing `.marrow/pack.lock.json` under the supplied world directory. It compares schema, Minecraft version and code, world data version, Marrow version, host and mod ABI, and required pack hash. Missing metadata or differences fail the check in either direction. The host’s required pack hash does not cover every client-only change. This is a local compatibility check, not authenticity verification, backup creation or a launcher-wide policy.

## Save local projects

Use `echo.Projects` from the same dependency. A project can target any well-formed `echo.Ref`. It does not need a guide, a catalog or a running quest. One project belongs to each exact ID, kind and version in a notebook. A step is a stable name within the target, not a frame offset.

```blood
let .Ok(book) = echo.Projects.open("player", .None) else { assert false; return }
let dock = echo.Ref { id: "sailing:route#pier", kind: "sailing:stop", version: 1 }
let project = echo.Plan {
    anchor: dock.clone(), step: .Some("footing"), note: "Start at the north end",
    materials: [echo.Material { name: "Oak slab", quantity: 12 }]
}
let saved = ""
assert book.put(project, { bytes => saved = bytes.clone(); true }).is_ok()
let .Ok(restored) = echo.Projects.open("player", .Some(saved)) else { assert false; return }
assert restored.index(dock) == .Some(0) && restored.entries()[0] == project
```

- The host chooses one writer and a separate storage location for each world and owner. The owner label is checked on load, not authenticated. Pass `.None` **only** for a missing document. Never turn a read error into an empty notebook.
- The callback receives the complete versioned JSON document. Return true only if the host accepted the replacement. A refusal keeps the previous state. Repeating an unchanged `put` or removing an absent anchor skips the callback. Never store a position from `index` as identity.
- A document holds up to 32 projects and 64 KiB encoded. Each project holds one single-line note (192 UTF-8 bytes), up to 32 personal rows and an optional recipe with 1–32 ingredients. Material and recipe names have a 48-byte limit. Quantities are positive and checkmarks belong to the player. `Plan.ready_count()` counts checked rows across both sections, not quantities. The total byte limit applies even below the row limits.
- Format 1 still loads and an unchanged save writes nothing. The writer omits empty optional fields and can omit `ready: false` near the limit, so removing a pin from a full legacy notebook does not add fields to every remaining row. Read omitted checkmarks as unchecked. An explicit save that includes recipe or item identities advances to format 2. Removing a recipe never downgrades the document. Old clients reject format 2 rather than losing fields on a later edit.

### Use a recipe from a guide

The [reader](../packages/echo/src/features/guide/reader.blood) owns the same snapshot that supplied its pages. `reader.draft(book)` creates an editable copy at the current frame or returns `.None` outside a page. The copy preserves any previous project for that exact anchor. Commit it with `book.put`. Use `reader.resume(plan)` to return to the named step. A missing page or frame leaves navigation unchanged.

A mod can call `catalog.add_recipe(anchor, recipe)` directly or supply a [JSON declaration](field-guide.md#add-a-recipe). Choose by the complete reference, not display text or array position. Here is the selection operation for a host that already has a draft and a selected reference:

```blood
priv fn select_build(mut draft: echo.Plan, reader: echo.Reader, selected: echo.Ref) -> Result<(), echo.ProjectError> {
    draft.choose(reader.snapshot(), selected)
}
```

- `snapshot.recipes(anchor)` borrows only direct recipes in public ID order. It returns an empty slice for a valid subject without offers, or an issue for a broken reference. `snapshot.has_path(anchor)` checks availability without allocating a diagnostic. You can use either operation without a guide.
- `plan.recipe_status(snapshot)` returns `Manual`, `Available`, `Unavailable` or `Changed`. The plan owns a copy of the original choice. Different wording or order does not move checkmarks. A changed item contract or quantity requires explicit reselection. A different recipe version, kind or parent never silently replaces the original.
- `plan.row_count()`, `row(i)` and `toggle(i)` cover recipe ingredients followed by personal rows. `recipe_rows()` gives the boundary. `remove_manual(i)` rejects ingredient rows, and `clear_recipe()` drops only the chosen recipe. None of these operations writes to a save until the host commits the draft.

See the [standalone reader](../tests/reader/content/project_tests.blood) and [recipe cases](../tests/reader/content/recipe_tests.blood) for full examples without Marrow, a GUI or a world.
