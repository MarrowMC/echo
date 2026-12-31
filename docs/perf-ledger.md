# Echo measurements

## Multiblock preview cost

Linux ARM64, Blood 0.0.22, one CPU shared with a host build. The [scale probe](../benchmarks/src/blueprint_scale.blood) registers one million unrelated offers **on the same subject** plus one blueprint. Its 1,000 × 1,000 checkerboard has a million distinct one-cell runs. The probe publishes the catalog, finds the one build, then verifies 10,000 scattered windows of 32 cells against arithmetic coordinates and part identities. The lookup and traversal loop made **zero heap allocations**. Three runs of the release executable took 0.79, 0.80 and 0.82 s wall time (median 0.40 CPU s); peak resident memory was about 260 MiB. This includes building and dropping the model, not compilation or game startup.

The [window benchmark](../benchmarks/src/blueprint.blood) isolates the last 32 cells after compilation. Over 15 samples, median time was **100 ns** for a 32-cell run, **99 ns** for a million-cell run and **161 ns** for a million cells in 1,000 runs. All three reported zero allocations and zero copied buffers. These are local CPU measurements, not frame times.

```sh
blood run benchmarks.blueprint_scale --release
blood --json bench benchmarks -k blueprint_ --samples 15 --min-ms 80 --warmup-ms 50
blood test -k "sparse windows" --seeds 64
```

The [guide](../examples/fieldguide/src/reader/blueprint.blood) projects at most 32 cells and eight distinct colors per page. Changing angle or layer does not rebuild the model. [Simulator checks](../examples/fieldguide/tests/reader/blueprint_tests.blood) count allocations for geometry separately from text, UI submission and reading the world. A million contributions is **not** a million installed mods, a million independently drawn widgets or a guarantee of any particular frame rate. The format-1 asset limits still apply.

## Verification cost

The [hosted workflow](../.github/workflows/verify.yml) runs the Blood workspace tests, including the checkout audit. It verifies the compiler archive by SHA-256, reuses native objects for the same compiler, and restores the test compilation plan only for identical Blood sources. It never restores test results. Every run sets `BLOOD_NO_VERDICT_CACHE=1`.

### Native verification

Linux ARM64, one CPU, Blood 0.0.22. These are local command timings, **not** GitHub job timings. They exclude runner startup, downloads, cache transfer and extraction.

| Work | Baseline | With reuse | Median speedup |
| --- | ---: | ---: | ---: |
| Release, manifest and documentation audit | 76.58 ms, former Python checks | 1.42 ms, built Blood verifier | 54.1× |
| Full Blood test command, all 270 tests executed | 17.02 s, cold | 2.60 s, identical Blood sources | 6.5× |

- **Audit:** 21 alternating samples per command after one warmup, fresh process each time. The baseline ran the five pre-port checks for release policy, manifest pins, command examples, introductory versions and local links. The native command was `./echo-verify audit` after a separate release build. It calls the argument parser directly, borrows document lines and resolves links relative to the checkout. This comparison includes interpreter startup and test harness overhead, not compilation.
- **Tests:** three alternating pairs of `blood --db DIR test`, each with a fresh home and database. Cold: 17.50, 16.97, 17.02 s. Restoring just `k2-objects` and `k2-tests/bundle`: 2.56, 2.60, 2.67 s. Median CPU fell from 16.33 to 1.98 s. Objects alone took 6.04 s in a separate run. A disabled save flag and a broken README link each failed two tests even with both caches supplied. Restoring the inputs passed all 270.

The full native command runs the library, consumers in the workspace, indexer and verifier. It takes longer than the old offline-only Python suite below. The 6.5× compares the **same native suite** cold versus cached. Separate Marrow SDK checks and Minecraft are not part of this CI job.

### Hosted workflow history

In the 23 runs observed before this change, all eight non-main branch pushes had a PR run with the same head commit. The new triggers keep the PR run, main pushes and tags, add merge queues and manual dispatch, and isolate deliberate reruns. This is an event comparison, not a measured GitHub speedup. The old median was 14 seconds including queueing; the Python step in [one representative run](https://github.com/MarrowMC/echo/actions/runs/51731152651) started and finished in the same timestamp second.

### Historical offline baseline before the Blood port

Linux ARM64, Python 3.12.3, one pinned core. Before migrating the verifier, we alternated fresh processes running the old unittest suite and the hardened suite, warming both once. These are historical timings, not measurements of the current native workflow. These medians include interpreter startup and child processes. The larger cases add identical small `.blood` files under `packages/echo/src` in disposable copies; they measure staging growth, not in-game player capacity.

| Added sources | Pairs | Before, 61 tests | After, 98 tests | Wall speedup |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 13 | 328.0 ms | 248.1 ms | 1.32× |
| 128 | 7 | 545.5 ms | 252.0 ms | 2.16× |
| 512 | 7 | 1260.1 ms | 280.2 ms | 4.50× |
| 1,024 | 5 | 2231.7 ms | 341.5 ms | 6.54× |

At repository size the suite copied 450 files instead of 2,598 (Python `shutil.copyfile` audit events). The real full-source copy remains a control; the other tests stage small fixtures or check the admission decisions directly. Copying alone took about 39% of the original profiled run. Even removing that cost entirely would not make this checkout five times faster.

### Headless development

The [headless command](../README.md#test-a-mod-without-minecraft) installs the distributed SDK once, runs the selected clients together and lints those same paths. Each invocation starts with a fresh source tree. `--incremental` retains independent CLI and client compiler databases, not an SDK installation, executable or test result. A competing writer falls back to private storage.

Before the native verifier migration, on one Linux ARM64 core, Blood 0.0.22 and Marrow 0.3.7: with the same 134 client tests and three lint targets at measurement time, the former three separate SDK checks took 32.62 s with an already warm CLI. The combined command took 8.15 s median over three warm runs (CPU 32.18 to 8.01 s; largest child about 808 to 697 MiB). The first combined run from empty compiler data took 37.72 s and peaked at about 1,011 MiB. These are local measurements, not an Actions or game startup claim. A deliberately wrong negative chunk calculation failed after a warm pass; restoring the source passed without clearing the store.

## Interactive paths in the 0.4.0 preview

Baseline `8dd6595` versus the linked reader at `f1ce50b`. Identical [workloads](../benchmarks) on both sides, Linux ARM64, Blood 0.0.22, pinned to one CPU. Median of three run medians in alternating order, 17 samples per run. This measures native operations, not Minecraft FPS.

| Work per iteration | Before | After | Scope |
| --- | ---: | ---: | --- |
| Four typed prefixes, 1,000 pages, one result | 286.6 µs | 12.6 µs | 22.8× faster for this narrow search |
| Same edits, one page | 391 ns | 387 ns | Small-input control |
| Four edits, 64 settings | 4.13 µs | 1.49 µs | Replacing instead of extending: 4.23 vs 4.16 µs |
| Prepare one inspection rule and 1,000 unrelated groups | 29.9 µs | 2.36 µs | 12.7× faster, no additional index |
| Prepare that rule alone | 254 ns | 253 ns | Small-input control |
| Read a long detail | 43 ns | 22 ns | Three heap allocations became zero |
| Publish 1,000 children of a dynamically named parent | 321 µs | 286 µs | 10,044 allocations became 8,046 |

[Search](../packages/echo/src/base/search.blood) compacts earlier matches only when both the original and lowercase queries extend the earlier prefix. An unchanged query keeps selection. Replacements, deletion and topic changes can recover previously excluded rows. [Translated edits](../tests/reader/content/search_tests.blood) are checked against fresh full searches. Broad queries can still require a full scan.

[Inspection](../packages/echo/src/features/ui/inspection.blood) checks connectivity only after a contract matches. It still validates every matching provider on connected subjects. [Long notes, translations and properties](../tests/reader/content/inspection_tests.blood) went from 576 allocations to none across 192 emitted rows. Formatting for display is separate. The dense reader’s build traffic rose from 2,571,908 to 2,643,548 cumulative bytes with optional page links. This is not resident memory.

[Text wrapping](../examples/fieldguide/src/shared/ui.blood) reuses advances within a single wrap. For 64 KiB of repeated `the quick brown ` prose, simulator instrumentation counted 73,720 width calls before and 14 after. Across 100 draws of a three-row [tooltip](../examples/fieldguide/src/shared/inspection.blood), the count stayed at 500 on a wide viewport and fell to 300 at 240 logical pixels. Simulated font changes and different scales exercised the saturation check. There is no reliable font revision for retaining widths across draws. The [hidden-client test](../examples/fieldguide/tests/client/client_tests.blood) measured 128 heap allocations over 128 inactive world HUD draws before the fix and none afterward.

Run `blood --json bench --samples 17 --warmup-ms 80 --min-ms 110 benchmarks` on each revision with identical fixtures. The simulator counts above are not part of that command. Full frame-time, network and post-unload budgets on representative packs remain open.

### Compact notebook writes

Compared with `9c16512`, the [32-pin checkmark benchmark](../benchmarks/src/edits.blood) allocated **2,688 fewer bytes** per changed or rejected save (about 34,615 to 31,927 cumulative bytes; 68 allocations in both versions). A one-pin edit used 84 fewer bytes. This measures encoding and staging four rows per pin, not disk I/O. Blood 0.0.22 on one Linux ARM64 core, `blood --json bench --samples 7 --warmup-ms 40 --min-ms 60 -k save_checkmark benchmarks`.

Only an encoding over 64 KiB needs the second pass to omit unchecked marks. [Legacy fixtures](../packages/echo/tests/features/project_tests.blood) and [mixed recipe saves](../packages/echo/tests/features/recipe_tests.blood) exercise this separate path, including rejection and readback. The small-edit benchmark does not measure it.

## Player actions in the 0.3.0 preview

Measured 25 December 2026, Blood 0.0.22, Linux ARM64, one core. Synthetic native workloads, 20 samples each. Times are medians per operation. Setup is outside the loop except in the build row. Allocation counts are per operation, not retained memory.

| Operation | Small input | Larger input | Allocations on larger input |
| --- | ---: | ---: | ---: |
| [Follow one matching page and go back](../benchmarks/src/guide.blood) | 1 sibling: 116 ns | 1,000 siblings: 116 ns | 0 |
| [Look up a present and absent HUD override](../benchmarks/src/hud.blood) | 3 entries: 18 ns | 64 entries: 27 ns | 0 |
| [Type four successive queries](../benchmarks/src/edits.blood) | 64 pages: 18.1 µs | 1,000 pages: 286 µs | 4 |
| Save a changed checkmark, four rows per pin | 1 pin: 0.37 µs | 32 pins: 7.40 µs | 68 |
| Reject the same change and restore the draft | - | 32 pins: 7.53 µs | 68 |
| Build a catalog and reader with 1,000 targets | 1 page: 0.219 ms | 1,000 pages: 0.490 ms | 10,065 |

- The 0.3.0 [search](../packages/echo/src/features/guide/reader.blood) checked every page on each changed query. Only the last page matches each of `z`, `zi`, `zin` and `zinc`. Four edits cost about 16 times as much with 1,000 pages as with 64. The input uses repeated short paragraphs, not real pack assets. The [0.4.0 comparison](#interactive-paths-in-the-040-preview) supersedes this search measurement.
- [Saving](../packages/echo/src/features/planning/projects.blood) copies and encodes a bounded notebook so a failed write cannot replace the accepted one. Changing one row at 32 pins allocated about 34 KiB cumulatively. This is an explicit edit, not work on every frame. The callback counts bytes without making a host call.
- A single matching page is not a list of matches. Opening a 1,000-result chooser, checking the final hit and going back took 2.12 µs and nine allocations. The game still has to measure and draw visible text.

Repeat with `taskset -c 16 blood --json bench --samples 20 --warmup-ms 100 --min-ms 150 benchmarks` on this Linux host. Choose an available core elsewhere. This run does not measure frame times, save I/O, peak game memory or server lag.

## Reader and verification costs

Baseline: `d16aa6e`. Linux ARM64, Blood 0.0.22, stable Marrow 0.3.6. The host was busy enough that the idle-only wall-time check refused to run. These are local observations, not portable latency guarantees. CPU seconds include work across cores. Do not add savings from overlapping stages.

### COMPUTE WINS

Ranked by practical impact here, then risk of a wrong result. Size is relative to the measured operation, not the entire game.

- **1. Rechecking an existing pack** (high impact, medium risk, `8d4fd61`): five alternating pairs of the original recheck and [incremental verification](../README.md#versions-and-upgrades) on CPUs 15–19. Median CPU time fell from 15.59 to 1.43 seconds, median wall time from 10.82 to 1.35 seconds, and median maximum resident size of the largest process from 1,008 to 318 MiB. The initial fill took 13.92 seconds and the store used about 273 MiB of disk. The pack and both locks matched byte for byte on a separate incremental rebuild. Two simultaneous rechecks used different compiler databases and produced identical CLI bytes. These numbers are not for a full game launch.
- **2. Reader binding** (medium impact, low risk, `d15dbef`): in the [1,000-page test](../packages/echo/tests/features/guide_tests.blood), cumulative allocations between publication and a ready reader fell from 1,479,228 bytes at `cd28216` to 559,392 at `d15dbef`. This excludes inputs, the snapshot and subsequent navigation. It is not peak RAM. Single-locale pages still reject blank locales and multilingual pages still reject duplicates.
- **3. Related pages** (low absolute impact, medium risk, `cd28216`): a profile of the old wide lookup spent about 89% of samples seeking, hashing and indexing strings. The reader now searches only page groups in each [breadth-first range](../packages/echo/src/core/snapshot.blood). It stores two 64-bit indexes per linked page plus vector capacity. Direct links and the nearest page on the parent path still take precedence. Building the dense guide, including its fixture and publication, used 2,571,908 cumulative bytes after both changes versus 3,458,968 before. No lower peak RSS was established for that workload.

The table shows median CPU time per checked [Follow and Back](../benchmarks/src/guide.blood) pair. A fixed-work release consumer checked the exact page and result checksum, with no allocations in the warmed loop. Each row used 20 alternating process pairs on CPU 16. Process CPU includes setup divided across all repetitions.

| Siblings | Repeats per process | Before | After |
| ---: | ---: | ---: | ---: |
| 1 | 350,000 | 128 ns | 102 ns |
| 64 | 80,000 | 748 ns | 106 ns |
| 1,000 | 40,000 | 10,176 ns | 119 ns |

At 1,000 siblings the median retired instruction count fell from 228,392 to 2,347 per pair. The same binary against itself differed by less than 1% in median CPU time. The linked-page index added 72 bytes of setup traffic in the single-hit fixture before the separate allocation change. The gain is **about 10 microseconds** for this sparse lookup, not a frame or tick multiplier. The [seeded oracle](../tests/reader/core/traversal_tests.blood) compares links with an independent full walk; it detected a deliberately dropped choice.

To repeat with Blood’s adaptive benchmark rather than fixed process counts, use the same benchmark files on both revisions. Compare direct links, the 1/64/1,000-child cases, missing links, dense choices and setup separately.

```sh
blood --json bench --samples 20 --warmup-ms 80 --min-ms 150 -k follow_ benchmarks
blood --json bench --samples 20 --warmup-ms 80 --min-ms 150 -k guide_ benchmarks
blood test --release -k "guide links agree" --seeds 64
```

### TOOL CALL WINS

- **1. One verification matrix** (high impact when running both, low risk, `a8bf4cc`): [include Wayfinder explicitly](../tests/wayfinder/README.md) instead of starting a second verifier. In one cold preparation comparison, wall time was 65.83 versus 50.09 seconds and CPU time was 119.32 versus 86.53 seconds. This removes one CLI and one indexer build. Both consumers ran their tests and lint. All eight packs, both locks per pack, indexes and generated scenarios matched in that comparison. This did not launch Minecraft.
- **2. Documented CLI examples** (medium impact, low risk, `5b5f51d`): 17 fresh Python launches became in-process runs of the same allowed entry points. Across ten alternating pairs, the test body took a median 1.040 versus 0.043 seconds. Including interpreter startup the focused test command took 1.163 versus 0.133 seconds. Peak process memory rose by about 0.5 MiB. This checks argument handling and diagnostics, not fresh-process import isolation.
- **3. One command for several samples** (low absolute impact, low risk, `6532c01`): [preview several states](field-guide.md#make-a-block-card) with the same loaded catalog. For one redstone wire card with a `power` property, sixteen separate warm `blood run` calls took a median 134.55 ms versus 13.20 ms for a single call. The prebuilt native tool took 5.38 versus 0.44 ms. Each comparison used 20 alternating pairs and checked all 1,916 output bytes. Three log orientations saved less: 1.13 versus 0.40 ms with the native tool.

### Server tick limits

The [library](../packages/echo/marrow.blood) registers no tick hook. The [field guide](../examples/fieldguide/marrow.blood) is client-side. In separate disposable Minecraft 26.4.1 worlds, an identical 39-step scenario aimed at an oak log, switched its axis, opened its article and returned to play. Four non-overlapping 100-tick queries per build reported 2.2–2.7 ms per tick before and 1.9–2.7 ms after (range of window averages). The target was 20 ticks/s, or 50 ms per tick. These overlapping results do not show a server speedup. They do not measure a loaded multiplayer server, frame rates or network lag.

## HUD preferences and sampling

The [lookup workload](../benchmarks/src/hud.blood) reads the last inserted widget and one absent contract per iteration. First implementation: linear scan of saved entries. Current implementation: exact-key map, scanning its dense keys for four or fewer entries. The [round-trip test](../tests/reader/interface/hud_tests.blood) checks every remaining value after deleting an early key and inserting a replacement.

| Overrides | Linear scan | Indexed profile | Heap allocations per pair |
| ---: | ---: | ---: | ---: |
| 3 | 16.93 ns | 18.58 ns | 0 in both |
| 64 | 342.37 ns | 26.84 ns | 0 in both |

Blood 0.0.22, Linux ARM64, one performance core. Median of five run medians per version, alternating order. Command: `taskset -c 15 blood --json bench --samples 25 --warmup-ms 200 --min-ms 300 -k hud benchmarks`. The full profile is about 12.8 times faster for this pair. The three-entry case costs about 1.65 ns **more**. This excludes profile load, edits, save, host calls and rendering.

The [field guide](../examples/fieldguide/src/hud/dashboard.blood) resolves preferences on load and successful Apply, not every draw. A [simulator test](../examples/fieldguide/tests/hud/dashboard_tests.blood) holds measurements steady for 128 sampling passes and checks for zero additional heap allocations or notebook reads. This is not a claim about drawing, changing text, or game FPS.

[Preset browsing, placement and export](../examples/fieldguide/tests/hud/panel_tests.blood) use panel definitions, not live measurements. A simulator regression alternates these pages with the reading picker and row editor. It supplies player vitals and forces a due notebook read on every pass. Static pages now see neither the player nor a notebook read, and the next live page receives a fresh sample. This is a data-access check, not a timing result.

### Field guide drawing work

[The populated-screen test](../examples/fieldguide/tests/client/client_tests.blood) exercises a two-page library with a shortcut, three reader preferences, a paged mod directory and a three-widget HUD editor. It checks the expected controls before enforcing a ceiling of 40 Marrow surface submissions per screen. Illustrations and blueprint geometry are outside that budget.

| One draw at 720 × 405 logical pixels | Surfaces at `beab4e1` | Single-paper layout | Glyph runs, both | UI nodes, both |
| --- | ---: | ---: | ---: | ---: |
| Library | 68 | 18 | 21 | 33 |
| Settings | 113 | 32 | 21 | 32 |
| Mods | 86 | 25 | 28 | 36 |
| HUD editor | 137 | 36 | 25 | 44 |

Blood 0.0.26, Marrow 0.3.26, Linux ARM64. Compare `SimState.surfaces`, `glyphs` and `tree` before advancing each frame. The same four surface counts held at 390 × 360. A [passive meter or inspection card](../examples/fieldguide/tests/hud/dashboard_tests.blood) needs one backing instead of two at every tested scale. These are calls to the UI API, not GPU draws, wall times or FPS.

## Block inspection

On Blood 0.0.22 with the Marrow 0.3.6 simulator, [256 observations of the same aimed state](../examples/fieldguide/tests/reader/inspection_tests.blood) added no heap allocations after resolving the first card. The adapter still checks the current hit and reads one cell each pass. Missing, unloaded or changed states invalidate that reuse. A [separate consumer test](../tests/reader/content/inspection_tests.blood) visits two linked numeric providers and an unrelated contract 128 times without heap allocation.

These checks exclude catalog preparation, new-state parsing, arbitrary provider code, live host transport, text measurement and drawing. They are not whole-frame timings.

### Author preview

The [offline preview](../tools/echo_index_lib/src/lib.blood) visits the selected block’s rules once, including the reasons a reading is missing. It no longer clones successful IDs into a set and walks the entire definition index for each sample. The [downstream test](../tests/reader/content/inspection_tests.blood) checks early stop and no heap allocations in the diagnostic walk, not the formatting of the report.

Linux ARM64, Blood 0.0.26 release builds on one core. With 64 cards on different blocks and 4,096 samples alternating a known and missing property on one block, median end-to-end time fell from **10.83 ms to 7.74 ms**. Both printed identical 274,432 bytes. Seven ABBA rounds after warm-up, including process startup and output capture. The same-binary control was 10.98 vs 10.89 ms. For one sample the times were 1.19 vs 1.16 ms, too close to distinguish from noise. This is not a Minecraft frame-rate measurement.

## Guide loading and extension dispatch

[Guide loading](../examples/fieldguide/src/reader/book.blood) now reuses one local 64 KiB buffer for the entire open or language change. Every read still checks its own length and UTF-8 validity. The [regression](../examples/fieldguide/tests/reader/asset_tests.blood) alternates full, short, invalid, empty, missing and oversized assets. An earlier returned string must survive later reads.

Blood 0.0.22, Linux ARM64, Marrow SDK simulator at `7a1e8ba3`. Each measurement uses 15 samples of the same `open_desk` call and the same fixture bytes. Asset setup happens outside the measured loop. Values are allocations / cumulative heap bytes per open, including the SDK simulator.

| Pack | Before (`cd0e742`) | With buffer reuse and typed payload support |
| --- | ---: | ---: |
| Base, 12 assets | 195 / 843,392 | 184 / 124,456 |
| Keeper, 15 assets | 252 / 1,059,920 | 238 / 144,608 |

These counters do not measure peak memory, elapsed time or FPS. The [standalone kiln alarm](../tests/reader/core/extension_tests.blood) binds once and performs 1,000 evaluation and presentation pairs with zero measured allocations. Other extensions control their own costs. The [panel placement test](../tests/reader/interface/layout_tests.blood) also checks that repeated layout across all nine alignment pairs performs no heap allocations. This does not include text measurement or drawing.

## Guide navigation and borrowed walks

Blood 0.0.22 (8172ba85), native release, Linux ARM64, CPUs 15–19. The [same workloads](../benchmarks/src/guide.blood) ran against `c3fc25d` and the traversal change. Each iteration follows a link, checks the exact page and returns. Setup and the first history allocation happen before measurement.

Each cell reports heap allocations / cumulative bytes per operation. The wide fixture has one matching page among the listed children. The hint points to a page at the end of a 1,000-link chain.

| Operation | Before | With visitors |
| --- | ---: | ---: |
| Subject, 1 child | 12 / 1,120 | 0 / 0 |
| Subject, 64 children | 80 / 28,432 | 0 / 0 |
| Subject, 1,000 children | 1,019 / 269,288 | 0 / 0 |
| Hint, deep page | 1,035 / 153,764 | 0 / 0 |
| Exact page, 1,000 children | 0 / 0 | 0 / 0 |
| Build and publish 1,000 children | 4,049 / 711,861 | 4,041 / 710,436 |

The reader used to clone every path ID and build a list of every descendant. It now stops on the nearest page or walks the subject’s descendants, creating a chooser list only on the second match. **At this revision, wide lookups still inspected the branch.** The [reader index above](#reader-and-verification-costs) supersedes that scan. The [index](../ARCHITECTURE.md#publication-and-reload) stores one 64-bit child offset per declaration. When at least one root exists it also reserves one 64-bit queue slot per declaration. A [rootless catalog](../packages/echo/tests/core/publication_tests.blood) retains no queue. The old implementation retained a reachability flag and discarded its queue. Reserving the queue once reduced cumulative build traffic, not necessarily resident memory.

Run `blood --json bench --samples 15 --warmup-ms 100 --min-ms 100 benchmarks` with the same benchmark files on both revisions. The [seeded oracle](../tests/reader/core/traversal_tests.blood) compares order, depth and leaf status to owned results. A deliberately truncated walk failed on seed 0. The [guide test](../packages/echo/tests/features/guide_tests.blood) covers warmed opens, misses and Back. The paired timing control refused a busy machine, so these results support allocation claims only. Recheck latency on an idle machine before quoting a speedup.

## Recipe selection

With Blood 0.0.22, the [external consumer](../tests/reader/content/recipe_tests.blood) publishes 1,000 recipes on one subject, then checks an exact selection, an absent publisher, a disconnected branch and a borrowed material row. Over 128 repetitions these reads and identical reselections allocate nothing. Previously, requesting a detailed error for the disconnected branch allocated 768 times in this test. The status query now reads the connectivity index directly. Explicit choices still copy the selected requirements, so they survive removal of the publisher.

## Binding and project edits

Blood 0.0.19 (834b4810), native release mode, Linux ARM64. Measured heap allocations, not elapsed time or retained bytes.

- Binding one guide page used to construct and discard its entire ancestry. With 1,000 intermediate links the reader setup used 1,055 allocations, versus 27 directly attached. Checking the published reachability index instead took **21 in both cases**. The [test](../packages/echo/tests/features/guide_tests.blood) compares the two costs, not a compiler-specific constant. Broken paths still report the failed reference.
- Following that page directly used to rebuild the same ancestry. The first open measured 1,035 allocations in the deep case and seven in the shallow one. Resolving an exact, already validated page first took **one allocation in each case**. Indirect hints still follow the catalog. The same depth test checks both binding and opening.
- Repeating the same edit on a 32-pin notebook with four rows per pin copied the document before checking equality. The provisional implementation allocated 330,000 times over 10,000 retries. Checking the stored value first measured **zero** in two runs with the order reversed. New or changed drafts still stage and encode a bounded copy. The [regression tests](../packages/echo/tests/features/project_tests.blood) also check rejected writes. A timing control refused the busy host. These measurements do not imply an FPS improvement.

```sh
blood test --release -k "binding a page"
blood test --release -k "no-op edit"
```

## Select by identity and publish read-only indexes

**Target:** [Catalog.select_view](../packages/echo/src/core/discovery.blood) and [Snapshot.discover_view](../packages/echo/src/core/snapshot.blood). A named lookup previously built the ancestry trace, cloned all sibling references and sorted them, even though it returned only one. The design goal was to make successful named reads independent of sibling count, without weakening contract or parent checks.

**Measured:** Blood 0.0.19 (834b4810), optimized native build, Linux ARM64, pinned to CPUs 15–19 on this host. Counters are per operation, not bytes retained. The inputs are synthetic: one public subject, long names registered in descending order, and a pre-existing choice naming one of them. Inputs, setup and publication are outside the timed lookup loop. Results were checked by value on every iteration.

| Direct children | Previous preview: allocations / bytes | Current owned result: allocations / bytes |
| ---: | ---: | ---: |
| 1 | 9 / 856 | 1 / 64 |
| 64 | 72 / 8,928 | 1 / 64 |
| 1,000 | 1,008 / 120,736 | 1 / 64 |

The comparison used the same consumer with the old and new packages in both run orders. With 1,000 short IDs the old result was 8 allocations / 64,680 bytes and the new result was zero. Output length matters: the owned API may copy both ID and kind. The [regression test](../tests/reader/core/lookup_tests.blood) deliberately uses two long strings.

**Trade-off:** the borrowed named selection and the borrowed 1,000-element sibling list both measured zero allocations after publication. Building the 1,000-entry example, publishing it and reading its first list allocated 711,861 bytes cumulatively. A caller requesting an *owned* list of the 1,000 long names still allocated 120,008 bytes. Implicit provider selection must still inspect candidates, and reporting conflicts, invalid paths and full traces can allocate.

**Reproduce on this revision:**

```sh
blood --json bench --samples 15 --warmup-ms 100 --min-ms 100 benchmarks
blood test --release -k "published edges agree" --seeds 64
```

Read `allocs_per_iter` and `heap_bytes_per_iter`. The [workloads](../benchmarks/src/catalog.blood) include the one-time build separately. See the [snapshot checks](../tests/reader/core/snapshot_tests.blood) for the read contract after a deep chain and after republishing. A separate run selected 10,000 permuted IDs and checked each returned reference.

**Named selection timing still open.** The paired timing tool declined the original-against-itself control because of other work on the machine. No speedup, tail-latency, resident-memory or FPS claim follows from these numbers. Retry elapsed-time comparisons on a quiet machine with matched workloads, including pack load and the actual consuming game path.
