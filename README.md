# Echo

Echo is a Blood library for Marrow. The library preview supports **automatic discovery of typed contributions**: one author can attach a contribution to a named part of another author’s content without changing the target. The target need not depend on Echo.

The core library handles catalogs, typed observations and local rules. The optional [field guide](docs/field-guide.md) adds searchable articles and captioned demonstrations. A pack author can add a lesson with JSON, without editing the guide or compiling their own mod. These are preview APIs, not a stable SDK or a live quest system.

[Architecture](ARCHITECTURE.md) · [Roadmap](ROADMAP.md) · [Write a page](docs/field-guide.md#add-a-page) · [Run the Minecraft proof](#run-the-minecraft-proof)

## Try the field guide

With the [Marrow test environment](#run-the-minecraft-proof), run either scenario in a fresh directory:

```sh
python3 scripts/verify_guide.py --out dist/guide-test
python3 scripts/verify_guide.py --extended --out dist/guide-extended
```

Each run builds a `guide.clot` for Minecraft 26.1.2. Add `--pack-only` to skip the game. In a world with the pack loaded, press **G** by itself. Choose **Redstone lamp** to open the three-step lesson. With the [keeper add-on](tests/addons/keeper) installed, the same link offers two pages instead. **Quest hint** still opens the original step. Try **Tab**, type `tide`, then **Enter** to read the route article. **Esc** closes the guide.

The lamp is an authored diagram, not a world read. Use the [keyboard controls](docs/field-guide.md#controls) on this host: pointer movement can still turn the camera, and some accented letters render as question marks.

## Use the library

With Blood 0.0.19, run from the repository root:

```sh
blood check
blood test
blood lint
```

Copy [packages/echo](packages/echo) into a Blood workspace, list its directory in the workspace members and add `Dep { name: "echo", caps: [] }` to the consuming package. See the [standalone reader](examples/reader) for a complete example. The library itself requires no game, UI or filesystem capability.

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

## Replace a catalog safely

The [session API](packages/echo/src/session.blood) keeps one published snapshot and its dependent state together. Use it for a live view, a set of watches or another consumer-defined value. Plain snapshots remain sufficient for static queries.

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

The [external reader](examples/reader/session_tests.blood) demonstrates a required route, an optional cue and a timed rule. The [Minecraft adapter](examples/inspector/reload.blood) uses the same API for a different state type. Revisions are local to one running Blood runtime, not save IDs, network credentials, or proof of a publisher’s authority. Keep durable progress outside the replaced state. This is not a multi-writer or cross-mod transport.

## Import a pack

```sh
blood run echo_index.main -- examples/subjects.json examples/content catalog.json
```

The [Blood importer](tools/echo_index) starts with the [external subjects](examples/subjects.json) and discovers `<publisher>/<file>.json` under the selected content directory. By default it skips hidden entries, symlinks and nested subdirectories. Add [`--guide lessons.json`](docs/field-guide.md#build-the-indexes) to also discover `<publisher>/guide/<file>.json` and validate it against the same catalog. Each [source](examples/content) is an array of typed declarations with a `key` and a `target` (or `null` for a root). A source may refer to another namespace but must only declare its own. This checks naming, not publisher authentication.

The format-1 index lists subject definitions and asset keys in canonical order. Bundle the referenced assets alongside it. `echo.Catalog.load(index, read)` uses the caller’s text reader. No runtime directory scan is needed. The preview accepts up to 64 source files, at most 64 KiB each and 64 KiB for the index.

A malformed or unreadable listed file prevents publication. A missing or incompatible relationship instead leaves unrelated content usable. The importer reports the publishing asset, zero-based entry, expected and observed contracts, and a possible repair. For example, requesting an unsupported cue version yields:

```text
access:pulse.json[0] access:pulse: bells:ready expected sound:cue@2, found sound:cue@1; update the reference or install a compatible definition
```

## Use rules without Minecraft

```sh
blood run research.main -- examples/research/voyage.json
```

The [research CLI](examples/research) defines a voyage leg by route and stop. It checks wind against a typed threshold and requires three consecutive qualifying ticks. Stop 2 cannot inherit progress from stop 1. A missing sample resets the streak, which completes on tick 7 in this example.

Use a `Watch<Subject, Predicate, Sample>` for a configurable rule. Feed it measurements, not booleans calculated elsewhere. Echo owns the active definition and consecutive-tick state. An external mod can implement [its own predicate and identity](examples/reader/watch_tests.blood) without changing Echo.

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

Use a [monitor](packages/echo/src/observation.blood) when an adapter can lose a measurement or its ability to observe at all. A monitor wraps a watch and owns the last accepted assessment. The measurement and fault types belong to the consuming mod, not a list maintained by Echo.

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

An observation is **not** a credential. Only the host adapter decides whether it has a real measurement and a trustworthy tick. Guard queued observations, including terminal faults, with the issuing [session revision](#replace-a-catalog-safely). The [external consumer](examples/reader/observation_tests.blood) shows how to restart a provider without inheriting its previous 99 ticks.

## Check scaling

Run `blood --json bench benchmarks` for [the public workloads](benchmarks/catalog.blood). Compare `allocs_per_iter` and `heap_bytes_per_iter` for 1, 64 and 1,000 siblings. The named lookup returns a single owned reference. The borrowed variants use a prebuilt snapshot; the publication case includes construction and sorting. These are synthetic inputs, not a frame-rate test. [Measurement conditions](docs/perf-ledger.md).

## Run the Minecraft proof

The original catalog proof used [Marrow 63d0096](https://github.com/MarrowMC/marrow/tree/63d009622fa0832c53bb634bf18d8c620ac2dc68). The guide and catalog regression runs used [Marrow 8785430](https://github.com/MarrowMC/marrow/tree/878543009f75bec9fffcde638245b9ca04215293). Both used Blood 0.0.19 (834b4810), JDK 25 and a provisioned Minecraft 26.1.2 Prism installation on Linux ARM64. No other Minecraft versions or architectures are claimed. Python 3.10+ only stages and verifies fixtures; the library and HUD are Blood.

Set `MARROW_SDK` to an absolute path to a built Marrow checkout containing `dist/marrow`, the runtime shared library and host JARs. Set `MARROW_PRISM_DIR` to the Prism data root and `MARROW_JDK25_HOME` to the JDK. A headless run uses `xvfb-run`. The tested ARM installation used the compatible system OpenAL override via `-Dorg.lwjgl.openal.libname`; this is a local JVM setting, not an Echo dependency.

```sh
# Compile and inspect only; does not boot the game.
python3 scripts/verify_pack.py --case baseline --pack-only

# Exercise six catalog switches in one client, including rejected updates.
python3 scripts/verify_pack.py --case reload --out dist/reload-test

# Run all seven scenarios. Use a new output path for each run.
python3 scripts/verify_pack.py --out dist/harbor
```

The [inspector](examples/inspector/lib.blood) starts with just [two subjects](examples/inspector/assets/inspector/queries.json): a vanilla lamp and a contributor-defined route. It displays the discovered leaf paths and unresolved links, up to 12 HUD rows. Adding the [tides extension](tests/addons/tides) changes neither the subject list nor the target or consumer source. The [game scenario](tests/harbor.json) checks that the world loaded, the actual text nodes have nonzero bounds and the runtime reports zero traps and quarantined mods. Each case retains its pack, scenario and screenshot below the output directory. Omit `--out` to run in disposable directories.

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
