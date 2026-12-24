# Echo field guide

A guide page is a presentation of a typed catalog entry. The entry supplies identity and links. The page supplies text and, optionally, a timeline. The [example client](../examples/fieldguide) draws the page, but it is not part of either library.

## Controls

Load one of the [test packs](../README.md#try-the-field-guide) using the [pinned Minecraft and Marrow versions](../README.md#versions-and-upgrades). Release other keys and mouse buttons, then press **G** while no other screen is open. Escape closes the guide. It does not pause the game.

- **Library:** Tab focuses search. Up and Down select a result. Enter opens it. Delete clears the filter. F7 changes language. Search checks every word against the public ID, translated title, summary, keywords and captions.
- **Quick links:** Page Up follows the redstone lamp. Page Down follows the quest hint. The targets are [book settings](../examples/fieldguide/assets/fieldguide/book.json), not special cases in the reader. With more than one related page, use the arrows and Enter to choose one.
- **Lesson:** Left and Right step and pause. Space plays or pauses. R restarts playback. Backspace returns from a page or related list. The reader remembers up to 32 transitions including the highlighted result and paused frame. A changed search starts a new history.

## Local projects

Build the [planner profile](../examples/planner) with `python3 scripts/verify_guide.py --planner --prepare --out dist/guide-planner`. This is a variant of the field guide, not a second mod to install beside it. The default guide remains read-only. The pinned Marrow SDK [bundles the Save service with WorldWrite](https://github.com/MarrowMC/marrow/blob/cd43f16a0472d06d40f598b1420362775ab160c2/packages/core/manifest/caps.blood#L727-L729). Only opt into this build if you accept that grant. Echo uses it for project saves, not for changing blocks or inventory.

1. Open a page or step, then press **F6**. Write a note. Enter a material and quantity, then choose **+ Add**. Mark rows as ready yourself. The numbers count checklist rows, not inventory items.
2. Choose **Save** or press **F8**. This also adds a pending material. The host queues the edit for the next world save. Back, closing and Escape discard unsaved edits. A rejected save leaves the draft open and the last accepted version intact.
3. From the result list, press **F6** for saved projects. Use the header arrows to switch pins. **F9** opens the saved page at the exact named frame, paused. If an author removes the step, the note and list remain editable. **Unpin** requires confirmation and deletes the project, including its note.

Each exact page contract has one pin. Saving a different frame on that page updates its bookmark. Reordering frames does not change the bookmark. See [library limits and persistence](library.md#save-local-projects).

**Scope:** integrated, local worlds only. Marrow stores the mod’s data in `data/marrow/fieldguide.msav` inside the world. The optional `fieldguide.profile` setting separates local notebooks (default `local`); it is **not** an authenticated player identity. Anyone with the save can read the notes. Do not put secrets in them. Loading malformed or unsupported data does not write a replacement. No cloud sync, multiplayer permissions, recipe solving or quest credit.

## Add a page

The smallest independent add-on is a folder under [examples/content](../examples/content). Use a new publisher name. For example, the [keeper](../tests/addons/keeper) adds two articles to existing subjects without editing either original publisher or the guide.

1. Declare your own public name in `<publisher>/<file>.json`. Give the entry a `key` and the exact typed `target` it describes. To create an independent root use `null`. See [notes.json](../tests/addons/keeper/notes.json).
2. Put a lesson in `<publisher>/guide/<file>.json`. Set `anchor` to **your key**, not the target. One page may bind to each anchor. This checks names, not publisher authenticity. See [circuit.json](../tests/addons/keeper/guide/circuit.json).
3. Supply one or more editions. Each needs a distinct locale, title, summary, keywords and captions. For an article use `frames: []` and `captions: {}`. Locale selection prefers an exact match, then `en_us`, then the first edition. The page names the fallback locale.
4. For a demonstration add frames with distinct IDs, positive `duration_ms` and a visual key. Every edition needs exactly one nonblank caption per frame ID, not per array position. Reorder the frames without renaming the captions. The [signal lesson](../examples/content/harbor/guide/signal.json) uses the example renderer’s [diagram atlas](../examples/fieldguide/assets/fieldguide/diagrams.json). A missing visual shows “Diagram unavailable” without hiding the caption.

Follow a direct anchor or a link to it, such as `coast:hint`, and the first page on that path opens. Otherwise the reader checks the subject’s descendants. It opens a single match, offers multiple matches, or reports no match. A broken typed link is an error, not a fuzzy search.

## Build the indexes

From the repository root, with the [pinned Blood compiler](../README.md#versions-and-upgrades), no game required:

```sh
out=$(mktemp -d)
cp -R examples/content "$out/content"
cp -R tests/addons/keeper "$out/content/keeper"
blood run echo_index.main -- examples/subjects.json "$out/content" \
  "$out/catalog.json" --guide "$out/lessons.json"
```

The importer validates all four pages against the catalog before writing either file. The two outputs are individually atomic, not a transaction. Use a fresh staging directory. Publish them and their listed assets together only after a successful build. The example [pack driver](../scripts/verify_guide.py) does this in a private directory with `--extended`. For your own documents, put the publisher folder under `examples/content` and build with `--pack-only`. The live scenario assertions target the fixtures, not arbitrary books.

The default catalog-only command skips the guide folder. Guide mode only reads directly contained JSON files there. It skips hidden entries, symlinks and deeper directories. Guide asset names are lowercase `publisher:guide/file.json`, at most 256 bytes. Use letters, digits, dots, underscores and hyphens in each name, with no leading dot. Each index lists at most 64 sources. Each source and each index is limited to 64 KiB. Failures such as a duplicate anchor, wrong publisher, missing file or incomplete translation reject the candidate guide. The core catalog does not depend on that candidate.

## Embed without a game

Add [echo](../packages/echo) and [echo_guide](../packages/guide) as Blood workspace members and declare both with empty capabilities. Use `Reader.new` with authored values or [`Reader.load`](../packages/guide/src/pack.blood) with a published catalog, the lesson index text, a bounded asset reader and a locale. Only the importer and client need access to files or game assets.

```blood
namespace guest

test "a route author adds a text lesson without rendering or a game" {
    let pier = echo.Ref { id: "sailing:estuary#north", kind: "sailing:stop", version: 1 }
    let c = echo.Catalog.new()
    assert c.add(pier, .None).is_ok()
    let edition = echo_guide.Edition {
        locale: "en_us", title: "North pier", summary: "Look for the green buoy.",
        keywords: ["harbor"], captions: Map.new<str, str>()
    }
    let entry = echo_guide.Lesson { anchor: pier.clone(), editions: [move edition], frames: [] }
    let snapshot = echo.Catalog.publish(move c)
    let .Ok(reader) = echo_guide.Reader.new(move snapshot, [move entry], "en_us") else {
        assert false
        return
    }
    reader.search("HARBOR buoy")
    assert reader.count() == 1
    assert reader.follow(pier) is .Ok(.Opened)
    assert reader.current() is .Some(page) && page.title == "North pier"
    assert reader.back() && reader.query() == "HARBOR buoy"
}
```

Save public references, never result positions. Pages and captions are borrowed from the reader. Supply elapsed milliseconds to `advance` while the UI is open. That clock is for display only, not evidence of server ticks or permission to grant a quest.

## Live prerequisites

For a live test only, set `MARROW_SDK` to [the tested Marrow commit](https://github.com/MarrowMC/marrow/commit/7a1e8ba35bc98f80e6fbe950fff0c9be04d7d865) from [PR #140](https://github.com/MarrowMC/marrow/pull/140). Start with the [nightly setup](../README.md#versions-and-upgrades). In addition to Git, Bash and Blood, supply:

- `MARROW_JDK25_HOME` pointing to JDK 25, and `MARROW_PRISM_DIR` pointing to a Prism root provisioned for the selected game.
- `MARROW_MC264_JAR` pointing to the matching vanilla client JAR. Set `MARROW_MC264_CP` to the Java classpath containing that JAR and the game’s libraries. Use absolute paths: the host build runs in a temporary checkout.
- A display or `xvfb-run` on headless Linux. The driver uses a disposable world, not the player’s saves.

```sh
python3 scripts/verify_guide.py --channel nightly --planner --out dist/live-planner
```

## What the tests establish

Use the [verified target and environment](../README.md#run-the-minecraft-proof). The stable source tag compiled and inspected the packs and validated the scenarios. Its `mc-driver` rejects the selected Minecraft release before launching it. The driver fix landed [after the release](https://github.com/MarrowMC/marrow/pull/133). Live tests on Linux ARM64 used development builds with input and lifecycle fixes, not the stable launcher. The default and planner builds verify their requested permissions against the compiled pack.

- The [base run](../scripts/verify_guide.py) passed 138 checks, including language fallback, translated search, direct links, playback, closing and reopening. The extended run passed 88 checks, including pagination, competing pages, Back and the direct quest hint. The native agent captured the frames. Both runs checked for zero traps and quarantines.
- The [planner scenario](../scripts/verify_guide.py) passed 116 checks across two launches on that development commit. It started in a fresh world, saved a note and two materials with one checked, exited Minecraft and verified the world save file. A second game process recovered the exact note, both quantities, the ready count and the paused step. It also tested confirmed removal. This is a clean restart test, not a crash-durability guarantee.
- To check a missing publisher manually, build two packs with `--pack-only --planner` in separate directories. Add `--extended` to just one. In a disposable local world, use the extended pack to pin **Lamp wiring** and save a material. Load the same world with the other pack. The pin remains editable but cannot open the missing article. Check off the row, save and restore the extended pack. Verify the checkmark in Projects and open the article. The automatic planner scenario does not swap packs.
- The [SDK tests](../examples/fieldguide/input_tests.blood) cover simultaneous text and Enter, screen ownership, held inputs and narrow text. A separate desktop-input run checked G, Tab, typing `tide`, Enter and Escape. Unlike injected widget clicks, this exercise requires the host to translate SDL input and start native text entry on focus.
- **Host limits:** pointer motion could still turn the camera behind the guide. The UI tree and search retained `Lámpara` and `señal`, but the captured glyphs for `á` and `ñ` showed as `?`. A passing text-node assertion does not verify rendered glyphs. The controls are in English; editions translate page content.
- The shortcut is not a crosshair inspection. The demonstration draws authored 2D states, not a running circuit or isolated 3D world. It awards no progress. See [server observations](server-observations.md).
