# Echo field guide

The [field guide](../examples/fieldguide) is one Marrow client of [Echo](../packages/echo). A catalog entry supplies identity and links. A lesson supplies text and an optional timeline. A recipe offers a material list for the same entry. The reader and the notebook share those exact references.

## Controls

Load one of the [test packs](../README.md#try-the-field-guide) using the [pinned Minecraft and Marrow versions](../README.md#versions-and-upgrades). The example registers **Open field guide** (default **G**) and **Edit HUD layout** (default **H**) in Minecraft’s **Controls → Key Binds**. Use your assigned keys in place of G and H below. No screen opens if both actions fire together or a gameplay action is held. The guide and layout editor share one non-pausing native screen. Escape returns from a nested editor or closes the guide. Navigation keys inside that screen are contextual controls, not additional registered bindings.

- **Library:** Tab focuses search. Up and Down select a result. Enter opens it. Delete clears the filter. F7 changes language when the book offers more than one. From a related list it restores your original search in the new language. Search checks every word against the public ID, translated title, summary, keywords, captions and section texts.
- **Quick links:** Page Up follows the redstone lamp. Page Down follows the quest hint. The targets are [book settings](../examples/fieldguide/assets/fieldguide/book.json), not special cases in the reader. With more than one related page, use the arrows and Enter to choose one.
- **Lesson:** Left and Right step and pause. Space plays or pauses. R restarts playback. Backspace returns from a page or related list. Back always reaches your original search and highlighted result, even after following links in a loop. The reader keeps that starting point and up to 31 more recent stops, including paused frames. Changing the search starts a new history.
- **Sections:** When a page has [named sections](library.md#write-sections), they follow the diagram or summary in one scrolling column. Use the wheel, Up and Down, or Page Up and Page Down. A build appears beside its caption, with a fixed view and no layer controls. If the build is unavailable, the caption takes the full width. Click the page title under a section to go there. Back returns to the section you were reading.
- **Links:** From an open article or lesson, choose **Links**. One connection opens directly. Several open a list of related pages. Back restores the paused step, including when another publisher supplied the link. The button disappears when no destination is installed. See [how to add links](library.md#link-pages).

## Inspect a build

![Harbor signal: power options and a stand beside the materials description](screenshots/sections.png)

Open **Harbor signal** and choose **Next**. Step 2 shows a 15-block stand. **Rotate** turns it a quarter turn around the lamp. **Layer** cycles through the occupied heights: nine stone bricks, then four, then the lamp and power source, then the whole build. The count shows how many blocks are drawn out of the selected set. Each color’s count covers only those drawn blocks. **>** advances a large or widely spaced model by one visible page; **+** cycles extra legend entries. Interacting pauses playback. **F6**, then **Recipes**, offers **Direct power** using those same 13 bricks, one lamp and one redstone block.

With [inspection enabled](#block-inspection), aim at the lamp until its card is visible, then open the guide. **Check** appears on a matching model when its origin represents the block you looked at. It compares just the displayed page at that position and angle. **OK** means the block and required properties match. **Missing** means observed empty space, **wrong** means different, and **?** means unavailable or insufficient evidence. These are counts from one click, not a running monitor. Check again after a change. An unknown block is never counted as missing.

If you pinned **Direct power** before it included the stand, the old checklist remains yours. Review and reselect the changed recipe to take the new quantities.

The preview is a colored diagram drawn inside the guide, not a hologram in the world. It does not force chunks to load, edit the world, check off a shopping list or confirm that a machine works. [Author your own build](library.md#publish-a-blueprint).

## Browse mods

Open the library with **G** and choose **Mods** (or **F9**). The list comes from Marrow, not the example book or an offline pack lock. It includes libraries, shows the version when known and distinguishes disabled or quarantined entries. A quarantined mod was stopped by the host. It cannot open a settings screen here.

- **Tab** focuses the search box. Type any combination of name, ID and version. Use **Up/Down** to select, **Enter** for settings, or the page arrows to browse longer lists.
- **Refresh** or **F5** reads the list again. Before opening settings, Echo checks the selected mod and its settings provider again. If either changed, choose again. If Marrow cannot supply a valid list, you can retry or return to the guide.
- Try **Echo field guide → Settings**. Marrow opens its own screen. **Done** saves the defaults for the next guide you open. **Cancel** leaves those defaults alone. Both return to the filtered mod list. **Esc** goes back to the original guide search. In a project, F9 still resumes the pinned step.

[Mod Menu](https://github.com/MarrowMC/modmenu) provides the title and pause menu entry when installed. The field guide never adds a second button there.

A missing **Settings** button means there is no available editor for that row. For another mod, Marrow opens its own or its declared provider’s screen. The guide gives up input while that screen is active. Echo never opens someone else’s settings file.

## Reader settings

Press **G**, then choose **Settings** or press **F8** in the main library. This changes the current reader, not the mod defaults or the server. In the project editor F8 still saves the project.

- **Page IDs** shows or hides the source name above an open lesson or article.
- **Result details** cycles the subtitle below each search result: page type, source ID or hidden.
- **Key hints** toggles the shortcut line below the guide. The shortcuts still work when the line is hidden.

Use **Tab** to search settings. Use Up and Down to select a row, Enter to change it and **F7** to reset it to the Marrow default read when this editor opened. Filtering does not discard edits. If you filter and press F8 together, Apply still saves the entire draft. A row change or reset waits for a fresh action on the new list. **Apply** or **F8** accepts all changes together. **Cancel**, **Esc** or the close button returns to your previous search without changing anything.

**Guide only** lasts until the guide closes. A new guide starts with Marrow’s defaults unless it has a saved profile. **Local world** (`--world-save`) keeps settings for the current world and profile separately from projects and HUD layout. A rejected save keeps the draft open. If the save is temporarily unavailable, you can keep reading or cancel the pending settings request. Echo retries with bounded delays and opens an editable draft only after a definitive read. A damaged document stays untouched. Switching world or profile discards a pending draft. These three settings apply without restarting Minecraft.

**Building the example:** The client contributes two key bindings and English and Spanish labels for their actions and category. Even a single-card build includes these language files; it still omits the demo book, diagrams and journal artwork. No blocks or items are registered.

## Player HUD

Press **H** alone in the world, or choose **HUD** in the guide’s library. The latter returns to the same search. The ordinary meters start hidden. The optional Block info widget uses the pack’s default. The game continues while editing.

Choose [**Presets**](hud.md#choose-a-layout) for In-Game Info or the WAILA-style inspector. Choose **Panels** and an empty position to start with a [smaller preset or your own readings](hud.md#start-from-a-preset). Presets become ordinary editable rows, not locked layouts. Choose **Share** to [export one panel for a pack](hud.md#share-a-panel). For the individual widgets:

1. Choose **Frame time** or **Timer** with a click or **Tab**. **Space** toggles visibility. The nine anchor cells and arrow keys position the widget. Use **−** and **+** (keyboard minus and equals) for 25-point steps from 75% to 200%.
2. **R** resets just the selected widget to its author default. **Enter** or **Apply** accepts the draft. **Cancel**, the close button and **Esc** discard it. If the world refuses a save, the draft stays open.
3. Close the guide to see the overlay. Widgets sharing an anchor stack when there is room. A panel that cannot fit is omitted rather than drawn over another. The example reserves the bottom 48 logical pixels; it does not measure or replace the vanilla hotbar.

**Frame time** is the rounded interval between consecutive HUD passes, not server tick time. The first interval and gaps longer than a second have no value. **Timer** shows minutes and seconds since this dashboard started sampling, not the age of the world. The timer itself is not saved.

**Session only** keeps the layout across guide openings until the client unloads or its world or profile changes. **Local world** (`--world-save`) restores preferences in the same world and profile. This build also offers **Materials**: checked rows across all saved projects, not inventory quantities or pending edits. If the notebook cannot be read, the editor shows **Unavailable** and the overlay omits the reading. The HUD and notebook use separate keys.

## Block inspection

A pack can enable a small read-only card like [Waila](https://www.curseforge.com/minecraft/mc-mods/waila). Aim at a block to see its name and registry ID, such as `minecraft:redstone_lamp`. A pack can add a live reading or a tip. Point at stone instead and the lamp’s lines disappear. Look into the sky, at an entity or into an unavailable section and there is no card. The title is derived from the registry path, not a translation or verified publisher name.

- **Player:** In the HUD editor, select **Block info** to hide, move, scale or reset it. The card never captures input. When the displayed block has related pages, the guide offers an **About** link for that exact subject. One page opens directly; several offer a choice. Nothing opens automatically.
- **Pack maker:** Add `--inspect` to the [guide build](../README.md#try-the-field-guide). The example [book settings](../examples/fieldguide/assets/fieldguide/book.json) choose the initial widget and `max_details` (zero for identity only). Player overrides take precedence. If another widget takes part of the space, the card keeps the block identity and as many whole detail lines as fit, in order. If even the identity cannot fit, the card and its About link disappear. No new shortcut is installed.
- **Mod developer:** [Publish a note or a state property](library.md#add-block-information), or use your own linked Blood provider. No Waila jar, recipe browser or world modification is involved.

For a native pack outside the verifier, select [the inspection entry](../examples/fieldguide/src/hooks/inspection_entry.blood) instead of the session entry in [the package](../examples/fieldguide/package.blood) and add `.WorldRead` to the client manifest. For both abilities, select [the saved inspection entry](../examples/fieldguide/src/hooks/inspect_saved_entry.blood) and also grant `.Save`. Exactly one HUD entry should be loaded. The standalone client lists inactive files relative to its package (for example, `src/hooks/world_entry.blood`). Prefix those paths with the member directory only when copying into a Blood workspace. A data file cannot grant permissions.

With the [live prerequisites](#live-prerequisites), this command uses a disposable world:

```sh
blood run echo_verify.main -- guide --inspect --extended --world-save --out dist/live-inspection
```

The driver, not the mod, places the lamp, changes its power source and replaces it with stone. It checks the lamp’s observed `lit` property, the extra author’s tip, the guide link, hiding, placement, target loss and the saved scale after a restart. The same scenario turns a log sideways and opens its page and project from one [card](../examples/starter/woodshop/logs.json). This does not establish server-side power, inventory contents or quest credit.

## Local projects

Every build includes the same project editor. **The default keeps projects only until you close the guide.** To keep them across launches in a local world, use `blood run echo_verify.main -- guide --world-save --extended --prepare --out dist/guide-planner`. The old `--planner` flag is an alias for `--world-save`. Neither flag installs another mod.

1. Open **Quest hint**, step forward to **power** and press **F6**. Use Tab to move from the note to the material name and quantity, then choose **+ Add**. Leave the quantity blank for one, or enter 1–4,294,967,295 (at most ten digits). An oversized number is rejected, not saved as a smaller number.
2. Choose **Recipes** or press **F7**. Use Left and Right to compare **Direct power** and **Lever switch**. With [Keeper](../tests/addons/keeper/notes.json) installed you can also choose **Wire run**. Check the source ID and ingredients before selecting **Use recipe** or pressing Enter. F6 cancels the preview. Browsing does not save or replace anything.
3. Mark individual rows. Recipe ingredients come first, then your personal rows. The count shows ready rows, not inventory items. Switching recipes resets only the ingredient marks. **Remove recipe** returns to your personal list. Choose **Save** or press **F8** to accept the draft, including any pending material. **Discard** leaves the previous project intact.
4. From a result list, press **F6** for saved projects. Use the header arrows to switch pins. **F9** opens the saved page at its named step, paused. **Unpin** requires confirmation and removes the whole project.

Pages without recipes still support notes and personal materials. The editor hides **Recipes** and ignores F7 unless a recipe is offered or already saved.

Every exact page contract has one pin. Re-pinning a different frame on the same page preserves the note and materials. If a recipe disappears or its requirements change, the editor flags the saved choice. Its old rows and marks remain usable. Nothing picks a replacement. If the page itself disappears, edit the pin from the list. See [selection and storage rules](library.md#save-local-projects).

**Storage boundary:** the default [session hook](../examples/fieldguide/src/hooks/session_entry.blood) has no save service. The opt-in [world hook](../examples/fieldguide/src/hooks/world_entry.blood) requests [`.Save` without `.WorldWrite`](https://github.com/MarrowMC/marrow/blob/fba2848a94b8a32784a39b9974ced362a9e5dcd9/packages/core/manifest/caps.blood#L1003-L1009). A successful save queues data in `data/marrow/fieldguide.msav` in the integrated world. A rejection keeps the draft open and the last accepted plan intact.

Only [`load_blob` returning `-1`](https://github.com/MarrowMC/marrow/blob/fba2848a94b8a32784a39b9974ced362a9e5dcd9/packages/sdk/services_v2.blood#L3955-L3962) means the save is absent. Marrow can return `-2` before world data is ready. The passive HUD retries a temporarily unavailable layout or visible Materials notebook independently. The delay starts at 1 ms and doubles up to one second. Wall-clock changes do not affect the wait. Opening the HUD editor bypasses a layout delay. Changing world or profile starts fresh. A malformed document stays untouched until an explicit retry or scope change. The [simulator test](../examples/fieldguide/tests/client/client_tests.blood) injects the early failure; a normal live restart does not prove that timing.

The `fieldguide.profile` setting separates local notebooks (default `local`). It is not authentication. A profile or world change cancels even an editor that has not appeared yet. Each draft has its own undo history. Session data stays with the original owner until close. Anyone with the save can read the notes. Loading malformed or unsupported data never writes a replacement. No cloud sync, recipe solving or quest credit.

## Add a recipe

A publisher can extend another author’s lesson without changing its files. Add a declaration like this to `myport/switch.json` inside your own pack, next to its other catalog sources. The target is the **page anchor**, not the selected frame. This example assumes the [harbor lesson](../examples/content/harbor/lesson.json) is present.

```json
[
  {
    "key": {"id":"myport:switch","kind":"build:recipe","version":1},
    "target": {"id":"harbor:signal#test","kind":"guide:step","version":1},
    "recipe": {
      "name": "Wall switch",
      "materials": [
        {"item":{"id":"minecraft:redstone_lamp","kind":"minecraft:item","version":1},"name":"Redstone lamp","quantity":1},
        {"item":{"id":"minecraft:lever","kind":"minecraft:item","version":1},"name":"Lever","quantity":1}
      ]
    }
  }
]
```

Use a unique key in your namespace and a nonempty name. Give each ingredient a distinct typed item reference, a name and a positive whole quantity. Omit `ready`: only the player can check a row. The payload defines a planning alternative, not a new Minecraft crafting recipe. The [importer](../tools/echo_index/src/main.blood) validates these declarations in the catalog pass; no recipe registry or second index is necessary.

## Write a card in game

![A ladder card with guide text, an inspection tip and a linked materials checklist](screenshots/card-preview.png)

1. Open **G → Write** in the library. On an empty form, **Try example** starts a ladder card. Opening the guide from a linked inspection can prefill the block ID; clear it to try the example. Or enter a block ID such as `minecraft:oak_log` and some guide text. Leave the title blank for a name derived from the ID. The optional tip is a single inspection line (128 UTF-8 bytes). Enter starts a new line in the guide text.
2. Check the preview. **Materials** adds an optional checklist. Enter an item registry ID and count (blank means one). Give long item paths a short display name. Press Enter in the ID or count, or click **+ Add**. **Clear** drops only the pending entry, **−** removes one accepted row, and **Done** returns to your page.
3. Click **Copy JSON**. Paste the result into a file such as `../my-pack/workshop/logs.json`. Only the file path establishes its permanent identity. The editor validates the bytes it offers to the clipboard; it cannot verify that a mod providing a named item is installed.
4. [Check and build your file](#make-a-block-card). The editor never writes to disk, changes the loaded guide or saves an unfinished draft. **Esc**, **Guide**, a world change or closing the window discards it. The form creates new cards; edit JSON directly for property mappings, translations or links.

## Make a block card

A block card can add a guide page, an on-screen line, or both. A page can also supply a recipe. No Blood code, separate page file or list of blocks is required.

**1. Make a folder next to the Echo checkout.** Create `../my-pack/workshop/logs.json` from the repository root. This keeps your drafts out of the project inventory. The `workshop` folder is your author name. The filename is the permanent name of this entry. Both can match your block, for example `mill/press.json` for `mill:press`. Use lowercase letters, digits, dots, underscores and hyphens. Do not start a name with a dot.

**2. Write what you want players to see.** This is a complete file:

```json
{
  "block": "minecraft:oak_log",
  "page": {"title": "Roof beams", "text": "Place a log against the side of another block."},
  "detail": {"label": "Tip", "text": "Use the side face"},
  "materials": [{"item":"minecraft:oak_log", "quantity":4}]
}
```

Keep the title, locale and each keyword on one line. In `page.text`, use `\n` or `\r\n` for a line break. The [page and file limits](library.md#block-cards) apply before Echo publishes the card.

The [starter card](../examples/starter/woodshop/logs.json) reads `axis` instead of showing fixed text. Use `property` and optional `values` to turn the game’s state into words. The author chooses those words. A missing reading never invents an answer.

**3. Check before launching.** From the repository root, use Blood 0.0.28. The first command reads only the selected file. The second checks all publishers together against a sample you supply. Neither reads a world.

```sh
blood run echo_index.main -- --preview ../my-pack/workshop/logs.json
blood run echo_index.main -- --preview ../my-pack 'minecraft:oak_log[axis=x]'
```

To compare states, pass them to the same command. Echo loads the pack once, prints warnings once and reports each sample in order. An invalid sample stops the command with an error. Earlier output may already be visible.

```sh
blood run echo_index.main -- --preview examples/starter 'minecraft:oak_log[axis=y]' 'minecraft:oak_log[axis=x]'
```

For the workshop example, expect `Tip: Use the side face`, `Roof beams` and `4 x Oak Log`. For a property with named values, the first command also suggests a sample. A missing property or untranslated value explains why its line stays hidden. A typo such as `page.txet` reports the file and valid fields. Fix the file and run the command again. Preview writes no indexes.

**4. Build just your pack.** Set up the [stable SDK](../README.md#versions-and-upgrades) and choose a new output folder outside your content:

```sh
blood run echo_verify.main -- guide --content ../my-pack/workshop/logs.json --pack-only --inspect --out dist/my-guide
```

Use the file path to leave unfinished neighbors out. For the whole pack, use `--content ../my-pack`, the folder **above** the publisher folders. The card keeps the same ID either way. Neither build adds the sample lamp, links or artwork.

`--content` requires `--pack-only` and cannot be combined with `--extended`. Omit `--inspect` for a guide without crosshair access. `--world-save` is independent. The command verifies `guide.clot` without installing it in a world. Distribute that file alongside the generated `PLAY.txt` to players with a matching system. Keep the full build folder and locks for future verification.

Players can search for the article and pin it as a project. With inspection enabled, they can also aim at the block and open **About**. Renaming the folder or file changes its saved identity; edit the title or text instead. For translations, timelines and advanced links, use the full format below.

## Add a page

For the full format, add a publisher folder under [examples/content](../examples/content). Use a new publisher name. For example, the [keeper](../tests/addons/keeper) adds two articles to existing subjects without editing either original publisher or the guide.

1. Declare your own public name in `<publisher>/<file>.json`. Give the entry a `key` and the exact typed `target` it describes. To create an independent root use `null`. See [notes.json](../tests/addons/keeper/notes.json).
2. Put a lesson in `<publisher>/guide/<file>.json`. Set `anchor` to **your key**, not the target. One page may bind to each anchor. This checks names, not publisher authenticity. See [circuit.json](../tests/addons/keeper/guide/circuit.json).
3. Supply one or more editions. Each needs a distinct locale, title, summary, keywords and captions. For an article use `frames: []` and `captions: {}`. Locale selection prefers an exact match, then `en_us`, then the first edition. The page names the fallback locale.
4. Optionally add [exact page links](library.md#link-pages) outside the editions. They resolve in both directions even when the original page is in another mod. If a page is absent, the author tool warns and the guide omits that connection.
5. For a demonstration add frames with distinct IDs, positive `duration_ms` and a visual key. IDs must be nonblank, at most 256 UTF-8 bytes, and free of ASCII control characters. The reader checks this before publishing a page so the notebook can save the same ID. Shorten incompatible IDs in the source and update their caption keys together. Existing pins never redirect to a renamed step. Every edition needs exactly one nonblank caption per frame ID, not per array position. Reorder the frames without renaming the captions. The [signal lesson](../examples/content/harbor/guide/signal.json) uses the example renderer’s [diagram atlas](../examples/fieldguide/assets/fieldguide/diagrams.json). A missing visual shows “Diagram unavailable” without hiding the caption.

6. For a longer explanation add [named sections](library.md#write-sections): headings, text, bullets, steps, notes and embeds. Give every edition one entry in `section_texts` per section ID. Reorder the sections without touching the translations. A section may name a `subject`, such as a build or another author’s page. If it is not in the catalog, the author tool warns and the guide shows the text alone. The signal lesson shows its finished stand and leads from a step to the [channel crossing](../examples/content/voyage/guide/channel.json).

Follow a direct anchor or a link to it, such as `coast:hint`, and the first page on that path opens. Otherwise the reader checks the subject’s descendants. It opens a single match, offers multiple matches, or reports no match. A broken typed link is an error, not a fuzzy search.

## Change the journal design

These are choices in the example client, not requirements for an Echo mod. The library supplies the selected page, playback, references and notebook. Your renderer can use those without copying the book, registering its controls or loading any of its art.

- **Restyle the book:** [shared/ui.blood](../examples/fieldguide/src/shared/ui.blood) draws the paper, ink, fields and controls. [reader/layout.blood](../examples/fieldguide/src/reader/layout.blood) places them. Keep the control IDs intact for keyboard navigation and automation. A HUD row exposes its current status as `widget.N.on` or `widget.N.off`. Wait for that state before reading the corresponding toggle.
- **Keep the grid:** The example uses 12 logical pixels around the page, 4 more inside list rows and a 16-pixel gap between the index and preview. The toolbar centers its controls 18 pixels from the top. Below 364 pixels it shortens the settings and language labels to F8 and F7 rather than dropping the HUD button.
- **Keep the illustration in focus:** Selected rows use a single neutral fill. HUD meters and block details share one translucent backing and an 8-pixel inset at 100% scale. Avoid colored edge strips, pointers and decorative dividers.
- **Illustrate a page:** In [diagrams.json](../examples/fieldguide/assets/fieldguide/diagrams.json), `covers` maps a full anchor ID, including its fragment, to a zero-based strip in [journal.png](../examples/fieldguide/assets/fieldguide/textures/gui/journal.png). The two strips are 384 × 80 pixels each. Put the subject near the middle: the smallest two-column preview shows the central 124 pixels. The assignment follows the page across translations, not the translated title. In an article with sections, the illustration scrolls with the summary and text.
- **Leave it out:** Omit `covers` or an individual entry. The library view falls back to the first diagram or plain text. A first-frame blueprint takes priority over cover art, and the guide drops previews that would crowd out the summary. Inside a lesson the actual step always determines the diagram or build.

## Build the indexes

From the repository root, with the [pinned Blood compiler](../README.md#versions-and-upgrades), no game required:

```sh
out=$(mktemp -d)
cp -R examples/content "$out/content"
cp -R tests/addons/keeper "$out/content/keeper"
blood run echo_index.main -- examples/subjects.json "$out/content" \
  "$out/catalog.json" --guide "$out/lessons.json"
```

The importer validates all four pages against the catalog before writing either file. The verifier keeps the validated cards, lesson text and both indexes in memory while checking the client. An edit during that check belongs to the next build. The two outputs are individually atomic, not a transaction. Use a fresh staging directory. Publish them and their listed assets together only after a successful build. The example [pack driver](../tools/echo_verify/src/packs/stages.blood) does this in a fresh directory with `--extended`. For your own documents, follow [the custom pack steps](#make-a-block-card). The live scenario assertions target the fixtures, not arbitrary books.

The default catalog-only command skips the guide folder. Guide mode only reads directly contained JSON files there. It skips hidden entries, symlinks and deeper directories. Guide asset names are lowercase `publisher:guide/file.json`, at most 256 bytes. Use letters, digits, dots, underscores and hyphens in each name, with no leading dot. Each index lists at most 64 sources. Each source and each index is limited to 64 KiB. Failures such as a duplicate anchor, wrong publisher, missing file or incomplete translation reject the candidate guide. The core catalog does not depend on that candidate.

## Embed without a game

Add only [echo](../packages/echo) to the Blood workspace and declare `Dep { name: "echo", caps: [] }`. Use `echo.Reader.new` with authored values, [`echo.Reader.from_pack`](../packages/echo/src/assembly/lesson_pack.blood) with both index texts and one bounded asset reader, or `echo.Reader.load` if you already have a published snapshot. The importer and client own file and asset access.

```blood
namespace guest

test "a route author adds a text lesson without rendering or a game" {
    let pier = echo.Ref { id: "sailing:estuary#north", kind: "sailing:stop", version: 1 }
    let c = echo.Catalog.new()
    assert c.add(pier, .None).is_ok()
    let edition = echo.Edition {
        locale: "en_us", title: "North pier", summary: "Look for the green buoy.",
        keywords: ["harbor"], captions: Map.new<str, str>()
    }
    let entry = echo.Lesson { anchor: pier.clone(), editions: [move edition], frames: [] }
    let snapshot = echo.Catalog.publish(move c)
    let .Ok(reader) = echo.Reader.new(move snapshot, [move entry], "en_us") else {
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

Use the [pinned stable checkout](../README.md#versions-and-upgrades) for `MARROW_SDK`. In addition to Git, Bash and Blood, supply:

- `MARROW_JDK25_HOME` pointing to JDK 25, and `MARROW_PRISM_DIR` pointing to a Prism root provisioned for the selected game.
- `MARROW_MC264_JAR` pointing to the matching vanilla client JAR. Set `MARROW_MC264_CP` to the Java classpath containing that JAR and the game’s libraries. Use absolute paths: the host build runs in a temporary checkout.
- A display or `xvfb-run` on headless Linux. The driver uses a disposable world, not the player’s saves.

```sh
blood run echo_verify.main -- guide --world-save --extended --out dist/live-planner
```

## Loading and controls

- The [Materials check](../examples/fieldguide/tests/client/client_tests.blood) delays only the notebook after the layout has loaded. The tally appears when storage recovers without opening a screen. The HUD stops reading after recovery and does not poll damaged data.
- The [settings check](../examples/fieldguide/tests/client/settings_tests.blood) presses G and F8 before the first world draw. The editor opens with saved preferences after binding. Escape or a change of world or profile cancels the request.

The simulator also covers a disconnect and return to the same world path with no HUD draw in between. On Minecraft 26.4.1 with Marrow 0.3.7, the combined inspection, Keeper and world-save run passed **516/516** checks. It follows links back to step 2, types a quantity of 2, then checks the saved materials and each selected HUD position after relaunch. The session guide passed **387/387** checks, including deleting one character, undoing that edit and confirming that a new draft cannot undo the previous draft’s edits. These are driver actions, not physical keystrokes.

## Native input check

On Linux ARM64 with Minecraft 26.4.1 and Marrow 0.3.7, we used OS-level X11 events in a disposable world, not the driver’s widget-click shortcut. To repeat:

1. In **Options → Controls → Key Binds → Echo**, assign H to both entries. Minecraft flags the conflict and pressing H opens neither. Unbind the guide and verify G does nothing. Set the guide to J, relaunch, check that J works and G does not, then use Reset and check the reverse.
2. With no screen open, aim at a block in a disposable creative world. Open the guide. Move the pointer, click outside the panel, scroll and hold forward. Verify camera angles, the player position, the block and the selected hotbar slot stay unchanged. Press Tab, type `tide`, press Enter and check for **Channel crossing**. If a text field still has focus, Escape first clears focus.
3. Exit and open the HUD editor, then close it. Repeat the world inputs. In the recorded run, the player moved, the view turned, the target broke and the selected slot changed. These positive controls distinguish isolation from input that never arrived.

The [native screen](https://github.com/MarrowMC/marrow/blob/fba2848a94b8a32784a39b9974ced362a9e5dcd9/host/src/mc264/java/com/marrow/mc264/MarrowScreen.java#L8-L23) handles gameplay isolation. On this SDK, [cancelling a modal event](https://github.com/MarrowMC/marrow/blob/fba2848a94b8a32784a39b9974ced362a9e5dcd9/packages/runtime/lib.blood#L12047-L12063) also removes its queued text or click. The [input hook](../examples/fieldguide/src/client/lifecycle.blood) therefore intercepts Escape, not ordinary text, clicks or scrolling. No `InputWrite` permission is needed.

## What the tests establish

The [stable verification commands](../README.md#run-the-minecraft-proof) check compiled grants for each storage mode, both native bindings and their localized entries. The driver checks the UI tree and captures frames. These Linux ARM64 runs used the separately built, unmodified Marrow host and driver. Marrow’s own `ParallelFeatureAccelTest` intermittently fails during the host build, before Minecraft launches. This is separate from the game results below. [SDK tests](../examples/fieldguide/tests/client/mods_tests.blood) also exercise disabled or quarantined entries, an interrupted settings request, typing while changing pages, and a provider opening a child screen. The live handoff check below exercises a second mod without linking it into Echo.

- **Portable HUD presets, Marrow 0.3.26, Blood 0.0.26:** The inspection and save build loaded [Site check](../examples/starter/woodshop/site.json) and restored it after relaunch at 390×360 and 1440×810. A separate windowed run reordered its rows and copied **My shift** on an isolated X display. A second pack used the clipboard JSON under a different publisher. Minecraft showed the new row order and 125% scale, read the new player's coordinates and hid the full Air gauge. This tests a rebuild, not hot loading or network sharing.
- **First-use checks, Marrow 0.3.26, Blood 0.0.26:** The guide scenarios open the writer, inspect its compiled page, tip and seven-stick checklist, and turn the Time preset into an editable panel. The ordinary test never touches the clipboard. A separate windowed Minecraft run used a private X display and verified that the exported ladder JSON reached the system clipboard. The standalone workshop's campfire JSON was built separately and its three material rows were adopted in a live project. Both player packs were staged into new disposable Prism instances, not existing player folders.
- **Earlier panel checks, Marrow 0.3.26, Blood 0.0.26:** With player panels, the default guide passed 501/501 live checks. The combined inspection, Keeper and local-save build passed 673/673 including relaunch at each of 390 × 360 and 1440 × 810. The driver chooses Middle right, adds Local time, renames Timer to Watch, and checks real values after applying. The combined run additionally checks the conditional Materials gauge and a Hunger row before and after restart. Both opened the native defaults screen, cancelled back to the same filtered list and edited F8 preferences separately. The HUD test waits for the selected widget’s heading before checking its controls.
- **Marrow 0.3.26 with [Mod Menu 0.0.2](https://github.com/MarrowMC/modmenu/tree/17eee629b71057957736bdd5381355ba314c09f0):** two independently compiled packs ran together on Minecraft 26.4.1, Linux ARM64. From **Mods**, filter to `modmenu`, choose **Settings**, then **Done**. The same filtered list returns. Filter to `fieldguide`, choose **Settings**, change **Result details** from **Type** to **ID** and choose **Done**. The existing guide retains its style; the next guide shows IDs. The driver passed 70/70 checks, including the host-owned controls and the returning search. It did not alter a real player’s installation or test remote server settings.
- **Earlier browser check, Marrow 0.3.15:** Minecraft 26.4.1 on Linux ARM64, Blood 0.0.23. The default guide passed 455/455 driver checks. Inspection with Keeper and world saves passed 595/595, including the second launch. Both searched the host’s real catalog, distinguished the Echo library from the field guide, opened the guide’s settings and returned to the filtered list. The original guide search survived. These are driver actions, not physical keystrokes.
- Tab now visits buttons as well as text fields. Registering Close first made the space in a note activate the button. The note, item and quantity now precede buttons. The unchanged test typed all three and verified the saved note after restarting. One run alongside compilation timed out waiting for five frames (594/595); the same pack and script passed when run alone.
- **Earlier blueprint run:** the inspection-enabled client passed 599/599 scripted checks in Minecraft 26.4.1 on Marrow 0.3.7. Against a deliberately different platform the guide reported 1 match, 5 missing and 9 wrong. After two quarter-turns **and selecting the top layer**, both visible blocks matched. The driver set up the test world. The guide issued no placement commands. These two samples cover different sets of cells, not a repair of the stand.
- The 0.3.7 single-card pack contains the authored file, two indexes and two language files, no example atlas or shortcut list. Before the addition of native key labels, a separate build with only [one card](../examples/starter/woodshop/logs.json) and two generated indexes showed both grain directions. The player could open **About: Oak Log**, pin the article, add 12 logs and return to the same page. With no recipe provider, F7 left the notebook open. Rebuilding from the whole starter folder produced the same pack and both lockfiles byte for byte on this host.
- The [settings scenario](../tools/echo_verify/src/scenarios/guide.blood) changes a filtered result from **Article** to its source ID, cancels a reset and checks that the guide kept the original search. Closing the default guide dropped the change. The world-save run with Keeper and inspection restored it in a second process, then reset it. [Simulator tests](../examples/fieldguide/tests/client/settings_tests.blood) cover rejected writes, damaged saves and a profile switch.
- The [default guide run](../tools/echo_verify/src/scenarios/guide.blood) exercised translations, search, navigation, keyboard recipe selection and clearing session projects on close. Both session packs opened the HUD with H and from the library, resized a widget and cancelled a reset without losing the applied layout.
- Both world-save runs restored the passive overlay before any shortcut in a second game process. The saved tally was **2 / 3 ready** with the base catalog and **2 / 4 ready** with Keeper. Each run checked the selected recipe, marks, manual row, note and paused step. Discarding a recipe removal kept the saved choice. Confirming **Unpin** changed the overlay to **0 / 0 ready**. This tests a clean restart, not crash durability.
- A separate three-launch test on the [earlier development host](https://github.com/MarrowMC/marrow/commit/7a1e8ba35bc98f80e6fbe950fff0c9be04d7d865) used the same disposable world and two `--world-save` packs. With `--extended`, choose **Wire run**, mark the lamp and save. Without Keeper, the editor reports **Recipe missing: Wire run**. Check the dust, change the note and save. Restore the extended pack: the same recipe, both checkmarks and the new note return, and the exact step opens. The automatic two-process scenario does not swap packs.
- The [SDK tests](../examples/fieldguide/tests/reader/input_tests.blood) exercise simultaneous text and Enter, replacement screens, held actions, cancellation and narrow windows. A hidden client with no live screen or profile retains no shared state.
- **Page sections (local):** [simulator tests](../examples/fieldguide/tests/reader/section_tests.blood) read every kind to the end at the smallest window and a large one, follow a link and return to the same section, and hold the place when the diagram changes step. The live scenario has not been run on a page with sections.
- **Language limit:** the Key Binds rows have English and Spanish labels. Most guide controls remain English. Page content uses the selected edition. The 0.3.7 capture still rendered the accented letter in `Lámpara` as `?` despite a correct Spanish UI tree. A passing node assertion alone does not prove a font renders every character.
- Quick links are authored references. Only the opt-in inspection adapter reads the actual crosshair. The lesson draws authored diagrams and interactive blueprint layers, not a running circuit or isolated 3D world. It awards no progress. See [server observations](server-observations.md).
