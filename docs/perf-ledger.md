# Echo measurements

## HUD preferences and sampling

The [lookup workload](../benchmarks/hud.blood) reads the last inserted widget and one absent contract per iteration. First implementation: linear scan of saved entries. Current implementation: exact-key map, scanning its dense keys for four or fewer entries. The [round-trip test](../examples/reader/hud_tests.blood) checks every remaining value after deleting an early key and inserting a replacement.

| Overrides | Linear scan | Indexed profile | Heap allocations per pair |
| ---: | ---: | ---: | ---: |
| 3 | 16.93 ns | 18.58 ns | 0 in both |
| 64 | 342.37 ns | 26.84 ns | 0 in both |

Blood 0.0.22, Linux ARM64, one performance core. Median of five run medians per version, alternating order. Command: `taskset -c 15 blood --json bench --samples 25 --warmup-ms 200 --min-ms 300 -k hud benchmarks`. The full profile is about 12.8 times faster for this pair. The three-entry case costs about 1.65 ns **more**. This excludes profile load, edits, save, host calls and rendering.

The [field guide](../examples/fieldguide/dashboard.blood) resolves preferences on load and successful Apply, not every draw. A [simulator test](../examples/fieldguide/dashboard_tests.blood) holds measurements steady for 128 sampling passes and checks for zero additional heap allocations or notebook reads. This is not a claim about drawing, changing text, or game FPS.

## Block inspection

On Blood 0.0.22 with the Marrow 0.3.6 simulator, [256 observations of the same aimed state](../examples/fieldguide/inspection_tests.blood) added no heap allocations after resolving the first card. The adapter still checks the current hit and reads one cell each pass. Missing, unloaded or changed states invalidate that reuse. A [separate consumer test](../examples/reader/inspection_tests.blood) visits two linked numeric providers and an unrelated contract 128 times without heap allocation.

These checks exclude catalog preparation, new-state parsing, arbitrary provider code, live host transport, text measurement and drawing. They are not whole-frame timings.

## Guide loading and extension dispatch

[Guide loading](../examples/fieldguide/book.blood) now reuses one local 64 KiB buffer for the entire open or language change. Every read still checks its own length and UTF-8 validity. The [regression](../examples/fieldguide/asset_tests.blood) alternates full, short, invalid, empty, missing and oversized assets. An earlier returned string must survive later reads.

Blood 0.0.22, Linux ARM64, Marrow SDK simulator at `7a1e8ba3`. Each measurement uses 15 samples of the same `open_desk` call and the same fixture bytes. Asset setup happens outside the measured loop. Values are allocations / cumulative heap bytes per open, including the SDK simulator.

| Pack | Before (`cd0e742`) | With buffer reuse and typed payload support |
| --- | ---: | ---: |
| Base, 12 assets | 195 / 843,392 | 184 / 124,456 |
| Keeper, 15 assets | 252 / 1,059,920 | 238 / 144,608 |

These counters do not measure peak memory, elapsed time or FPS. The [standalone kiln alarm](../examples/reader/extension_tests.blood) binds once and performs 1,000 evaluation and presentation pairs with zero measured allocations. Other extensions control their own costs. The [panel placement test](../examples/reader/layout_tests.blood) also checks that repeated layout across all nine alignment pairs performs no heap allocations. This does not include text measurement or drawing.

## Guide navigation and borrowed walks

Blood 0.0.22 (8172ba85), native release, Linux ARM64, CPUs 15–19. The [same workloads](../benchmarks/guide.blood) ran against `c3fc25d` and the traversal change. Each iteration follows a link, checks the exact page and returns. Setup and the first history allocation happen before measurement.

Each cell reports heap allocations / cumulative bytes per operation. The wide fixture has one matching page among the listed children. The hint points to a page at the end of a 1,000-link chain.

| Operation | Before | With visitors |
| --- | ---: | ---: |
| Subject, 1 child | 12 / 1,120 | 0 / 0 |
| Subject, 64 children | 80 / 28,432 | 0 / 0 |
| Subject, 1,000 children | 1,019 / 269,288 | 0 / 0 |
| Hint, deep page | 1,035 / 153,764 | 0 / 0 |
| Exact page, 1,000 children | 0 / 0 | 0 / 0 |
| Build and publish 1,000 children | 4,049 / 711,861 | 4,041 / 710,436 |

The reader used to clone every path ID and build a list of every descendant. It now stops on the nearest page or walks the subject’s descendants, creating a chooser list only on the second match. **Wide lookups still inspect the branch.** The [index](../ARCHITECTURE.md#publication-and-reload) stores one 64-bit child offset per declaration. When at least one root exists it also reserves one 64-bit queue slot per declaration. A [rootless catalog](../packages/echo/src/publication_tests.blood) retains no queue. The old implementation retained a reachability flag and discarded its queue. Reserving the queue once reduced cumulative build traffic, not necessarily resident memory.

Run `blood --json bench --samples 15 --warmup-ms 100 --min-ms 100 benchmarks` with the same benchmark files on both revisions. The [seeded oracle](../examples/reader/traversal_tests.blood) compares order, depth and leaf status to owned results. A deliberately truncated walk failed on seed 0. The [guide test](../packages/echo/src/guide_tests.blood) covers warmed opens, misses and Back. The paired timing control refused a busy machine, so these results support allocation claims only. Recheck latency on an idle machine before quoting a speedup.

## Recipe selection

With Blood 0.0.22, the [external consumer](../examples/reader/recipe_tests.blood) publishes 1,000 recipes on one subject, then checks an exact selection, an absent publisher, a disconnected branch and a borrowed material row. Over 128 repetitions these reads and identical reselections allocate nothing. Previously, requesting a detailed error for the disconnected branch allocated 768 times in this test. The status query now reads the connectivity index directly. Explicit choices still copy the selected requirements, so they survive removal of the publisher.

## Binding and project edits

Blood 0.0.19 (834b4810), native release mode, Linux ARM64. Measured heap allocations, not elapsed time or retained bytes.

- Binding one guide page used to construct and discard its entire ancestry. With 1,000 intermediate links the reader setup used 1,055 allocations, versus 27 directly attached. Checking the published reachability index instead took **21 in both cases**. The [test](../packages/echo/src/guide_tests.blood) compares the two costs, not a compiler-specific constant. Broken paths still report the failed reference.
- Following that page directly used to rebuild the same ancestry. The first open measured 1,035 allocations in the deep case and seven in the shallow one. Resolving an exact, already validated page first took **one allocation in each case**. Indirect hints still follow the catalog. The same depth test checks both binding and opening.
- Repeating the same edit on a 32-pin notebook with four rows per pin copied the document before checking equality. The provisional implementation allocated 330,000 times over 10,000 retries. Checking the stored value first measured **zero** in two runs with the order reversed. New or changed drafts still stage and encode a bounded copy. The [regression tests](../packages/echo/src/project_tests.blood) also check rejected writes. A timing control refused the busy host. These measurements do not imply an FPS improvement.

```sh
blood test --release -k "binding a page"
blood test --release -k "no-op edit"
```

## Select by identity and publish read-only indexes

**Target:** [Catalog.select_view](../packages/echo/src/discovery.blood) and [Snapshot.discover_view](../packages/echo/src/snapshot.blood). A named lookup previously built the ancestry trace, cloned all sibling references and sorted them, even though it returned only one. The design goal was to make successful named reads independent of sibling count, without weakening contract or parent checks.

**Measured:** Blood 0.0.19 (834b4810), optimized native build, Linux ARM64, pinned to CPUs 15–19 on this host. Counters are per operation, not bytes retained. The inputs are synthetic: one public subject, long names registered in descending order, and a pre-existing choice naming one of them. Inputs, setup and publication are outside the timed lookup loop. Results were checked by value on every iteration.

| Direct children | Previous preview: allocations / bytes | Current owned result: allocations / bytes |
| ---: | ---: | ---: |
| 1 | 9 / 856 | 1 / 64 |
| 64 | 72 / 8,928 | 1 / 64 |
| 1,000 | 1,008 / 120,736 | 1 / 64 |

The comparison used the same consumer with the old and new packages in both run orders. With 1,000 short IDs the old result was 8 allocations / 64,680 bytes and the new result was zero. Output length matters: the owned API may copy both ID and kind. The [regression test](../examples/reader/lookup_tests.blood) deliberately uses two long strings.

**Trade-off:** the borrowed named selection and the borrowed 1,000-element sibling list both measured zero allocations after publication. Building the 1,000-entry example, publishing it and reading its first list allocated 711,861 bytes cumulatively. A caller requesting an *owned* list of the 1,000 long names still allocated 120,008 bytes. Implicit provider selection must still inspect candidates, and reporting conflicts, invalid paths and full traces can allocate.

**Reproduce on this revision:**

```sh
blood --json bench --samples 15 --warmup-ms 100 --min-ms 100 benchmarks
blood test --release -k "published edges agree" --seeds 64
```

Read `allocs_per_iter` and `heap_bytes_per_iter`. The [workloads](../benchmarks/catalog.blood) include the one-time build separately. See the [snapshot checks](../examples/reader/snapshot_tests.blood) for the read contract after a deep chain and after republishing. A separate run selected 10,000 permuted IDs and checked each returned reference.

**Timing still open.** The paired timing tool declined the original-against-itself control because of other work on the machine. No speedup, tail-latency, resident-memory or FPS claim follows from these numbers. Retry elapsed-time comparisons on a quiet machine with matched workloads, including pack load and the actual consuming game path.
