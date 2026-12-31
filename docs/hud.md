# Build an information panel

## Choose a layout

![In-Game Info in the upper left and Block info above the crosshair](screenshots/hud-presets.png)

Press **H** in a world and choose **Presets**. The small screen beside each choice shows where it will appear. Nothing changes in play until you press **Apply**.

- **In-Game Info** starts at the top left, or the next empty position. The inspection build shows FPS, local time, day, world time, coordinates, chunk and weather. Without world access you get FPS, local time, frame time and a timer. Change the order, labels, position or scale in **Panels**. Picking the same rows again opens the existing panel. If you customized the rows, a new copy needs an empty position.
- **Block info (WAILA)** turns on the [crosshair inspector](field-guide.md#block-inspection) and selects it in **Widgets**. It shows the block name, registry ID and available tips or properties. It starts at the pack’s position (top center in the example). Moving or resizing it is a player preference. Choosing it again preserves that preference. Without inspection this choice is unavailable.

**Want both?** Start with **In-Game Info**, choose **< Widgets**, reopen **Presets**, select **Block info (WAILA)** and press **Apply**. To use just the panel, hide the Block info widget. **Cancel** discards the entire draft. These are Echo layouts inspired by the two mods, not imports of their configs or providers.

![In-Game Info at the top left and the current redstone lamp at the top center](screenshots/hud-together.png)

## Build your own

Choose **H → Panels**. Select **Time** at an empty position or start from **+ Reading**. No config file is required.

<a href="screenshots/panel-readings.png"><img src="screenshots/panel-readings.png" alt="The reading picker with inspection and world saves enabled" width="49%"></a> <a href="screenshots/panel-editor.png"><img src="screenshots/panel-editor.png" alt="Editing the Hunger gauge below time, Watch and Materials" width="49%"></a>

## Start from a preset

![Five built-in starters and a second page of pack presets](screenshots/hud-starters.png)

The list shows only presets whose sources are available in this build. A preset fills **one empty position** in your draft. Edit its rows like any other panel before pressing **Apply**. A hidden panel is still yours; a preset never replaces it.

- **Time** adds Local time and Timer. **Performance** adds FPS and Frame time.
- With inspection, **Travel** adds XYZ, Chunk and World time. **Survival** adds Health, Hunger and Air gauges. The Air row hides when full.
- With local saves, **Building** adds your Materials gauge and Timer.

## Share a panel

![Name one panel and copy its settings from the Share screen](screenshots/preset-share.png)

Select a filled position and choose **Share**. Name the preset, choose **Copy JSON** and paste it into a file such as `content/woodshop/site.json`. **Back** returns to the same draft. Copying does not apply the layout, edit the installed pack or upload anything.

The file contains the name, scale and ordered rows, including your custom captions. Check those captions before sharing. It contains no sampled values, player ID, world, position, visibility setting or other panel. A coordinate row requests coordinates from the receiving client. It does not send yours.

### Add a preset to a pack

Try [Site check](../examples/starter/woodshop/site.json). It shows a shift timer, your location when allowed and an air gauge only below full. The inspection demo includes it. In **H → Panels**, pick an empty position. Use the arrows between the position and **+ Reading** if there are more than five choices.

```sh
blood run echo_index.main -- --preview examples/starter/woodshop/site.json
blood run echo_verify.main -- guide --content examples/starter --pack-only --inspect --out dist/site-guide
```

The first command prints each source contract, style and condition without reading the game. The second requires the [pinned SDK](../README.md#versions-and-upgrades) and builds a pack with the preset and oak log card. Substitute your content folder or just one file. The publisher folder and filename supply the ID, so two authors can use the same display name. The picker lists built-ins first, then pack presets by ID.

The document takes a nonblank `name`, one to eight `lines` and optional `scale` (75–200, default 100). Keep names and captions on one line, up to 48 UTF-8 bytes each. Each row takes a full `source` reference and optional `caption`, `style` (`Pair`, `Value` or `Gauge`) and `condition` (`Always`, `BelowHalf`, `NotFull` or `Full`). Defaults are `Pair` and `Always`. Unknown fields fail validation.

**Preset missing?** Check the [available readings](#available-readings). The picker requires every source, including its kind and version. Gauges and thresholds need a source that supports a capacity. A pack cannot enable inspection or saves through JSON. Once applied, your copy no longer depends on the preset. Removing or changing the original cannot rewrite your rows.

## Make a survival readout

1. Choose the position button (initially **Top left**) and pick **Middle right**. Each of the nine positions holds its own ordered list of up to eight readings.
2. Choose **Time** to add **Local time** and **Timer**. Select Timer, focus **Custom label**, and type **Watch**. Clear a label to restore the provider name. Labels use at most 48 UTF-8 bytes on a single line. **Undo label** discards an invalid edit without losing the rest of the draft. **Up**, **Down** and **Remove** operate on the selected row. Use the page arrows after four rows.
3. With the inspection build, add **Hunger**. Click **Label + value** to choose **Gauge**, then **Show: Always** to choose **Below half**. When hunger reaches 10/20 the whole line disappears. No empty slot is left behind. The editor still lists the row so you can change the rule.
4. Adjust the panel size or hide the whole group. Open the position picker to work on a second group. To relocate the current group, choose **Move panel** there and pick an empty position. A move never replaces another panel.
5. **Widgets** returns to the other half of the same draft. **Apply** accepts both, while **Cancel**, **Esc** or closing the editor discards both. In a world-save build a refused write keeps the draft open for retry. The default build keeps it in the current session only.

A row can show a caption and value, just the value, or a gauge with its reading. Gauges and conditions are offered for readings with a capacity. **Below half** is strict, **Not full** includes zero, and **Full** includes overfill. Missing readings do not draw. Unknown or zero capacity cannot satisfy a threshold. The editor shows an absent source as offline and keeps its exact identity in the save.

## Available readings

Each source uses kind `fieldguide:readout`, version `1`. Prefix each key below with `fieldguide:`. For example, Hunger uses `{"id":"fieldguide:food","kind":"fieldguide:readout","version":1}`. Materials, Health, Hunger and Air support gauges and thresholds.

| Build | Choices and keys | Meaning |
| --- | --- | --- |
| All | Frame time `interval`, Timer `timer`, Local time `clock`, FPS `fps` | HUD interval, elapsed session time, the local clock supplied by Marrow, and the rate of observed HUD frames over a window of at least a second. FPS is not server TPS. |
| With local saves | Materials `materials` | Checked project rows / saved rows, not inventory. |
| With inspection | Block info `inspection`, XYZ `position`, Chunk `chunk`, Dimension `dimension` | Aimed block name, local block coordinates, chunk X/Z and dimension ID. XYZ and Chunk are omitted under reduced debug information or if the debug policy is unavailable. |
| With inspection | Health `health`, Hunger `food`, Armor `armor`, Air `air` | Health in whole HP rounded up, food points, armor points and air ticks. Absorption is not included in health. |
| With inspection | World time `time`, Day `day`, Weather `weather` | Overworld clock and one-based day, and dimension weather. The clock starts at 06:00. Clockless dimensions do not report a fabricated dawn. |

Use both build options for all 16 readings. The [build instructions](../README.md#try-the-field-guide) explain the separate permissions. The HUD reserves space above the hotbar. Existing widgets take priority, then the custom panels in creation order. Groups stack inward; a group that cannot fit does not cover a higher-priority group.

## What GT New Horizons does

The reference is [InGame Info XML](https://github.com/GTNewHorizons/InGame-Info-XML), not the separate InfoHUD repository. The assembler pins [2.9.10 in GTNH 2.9.3](https://github.com/GTNewHorizons/DreamAssemblerXXL/blob/3ff99031b63ded63f12cc9360191d54233c05a41/releases/manifests/2.9.3.json) and [2.10.5 in the examined daily](https://github.com/GTNewHorizons/DreamAssemblerXXL/blob/3ff99031b63ded63f12cc9360191d54233c05a41/releases/manifests/daily.json). The following is a source review, not a claim to have played those packs.

The [pack configuration](https://github.com/GTNewHorizons/GT-New-Horizons-Modpack/blob/8c752f110cccf3f4f61761d8860cb10c64ea7573/config/InGameInfoXML/InGameInfo.xml) defines 32 potential lines in three groups. It does not show 32 permanent rows.

| Group | What the pack composes |
| --- | --- |
| Top left, 18 lines | Player name and ping icon, threshold-colored FPS, calendar, time, dimension, loaded chunks, biome, temperature, humidity, entity counts, chunk and ore-region coordinates, height, direction, light, weather, precipitation, slime chunks and up to three nearby player names and distances. |
| Middle left, 5 lines | Held item and four armor slots with icons, remaining durability and threshold-based formatting. |
| Bottom right, 9 lines | Active potion icons and remaining durations, suppressing expired entries. |

The [pack settings](https://github.com/GTNewHorizons/GT-New-Horizons-Modpack/blob/8c752f110cccf3f4f61761d8860cb10c64ea7573/config/InGameInfoXML.cfg) control scale, offsets for nine anchors, visibility during chat and the player list, and whether to replace F3. The mod does more than these defaults:

- Its [parsers](https://github.com/GTNewHorizons/InGame-Info-XML/tree/6209fea44dcc8d5c370c354f2564ec32813e8522/src/main/java/com/github/lunatrius/ingameinfo/parser) read XML, JSON or text. The [command](https://github.com/GTNewHorizons/InGame-Info-XML/blob/6209fea44dcc8d5c370c354f2564ec32813e8522/src/main/java/com/github/lunatrius/ingameinfo/command/InGameInfoCommand.java) supports loading, saving, reloading, enabling, disabling, listing tags and opening configuration.
- A [tag registry](https://github.com/GTNewHorizons/InGame-Info-XML/blob/6209fea44dcc8d5c370c354f2564ec32813e8522/src/main/java/com/github/lunatrius/ingameinfo/tag/registry/TagRegistry.java) resolves variables and aliases. Its sources include memory, server, riding, mouse-over targets, movement, vitals and experience. Integrations cover GregTech, Blood Magic, Simply Jetpacks, Thaumcraft and TerraFirmaCraft. Availability depends on installed mods and the host.
- [Values](https://github.com/GTNewHorizons/InGame-Info-XML/tree/6209fea44dcc8d5c370c354f2564ec32813e8522/src/main/java/com/github/lunatrius/ingameinfo/value) combine strings, variables, arithmetic, comparisons, Boolean logic, translation, formatting, item counts, icons and optional file data. [Client updates](https://github.com/GTNewHorizons/InGame-Info-XML/blob/6209fea44dcc8d5c370c354f2564ec32813e8522/src/main/java/com/github/lunatrius/ingameinfo/InGameInfoCore.java#L160-L196) evaluate lines, count only active ones and leave rendering to the overlay pass. The newer [Dashboard integration](https://github.com/GTNewHorizons/InGame-Info-XML/blob/6209fea44dcc8d5c370c354f2564ec32813e8522/src/main/java/com/github/lunatrius/ingameinfo/client/gui/DashboardHud.java) measures each active group and lets the editor reposition or hide it.

Echo takes the separation of readings, conditions and placement from this approach. It does **not** import IGI files, execute arbitrary expressions, read arbitrary files, expose nearby players, or implement the full equipment, effects, biome, lighting and integration catalog. Those require their own providers and permission decisions. The [library contract](library.md#compose-a-hud) is independent of the example editor.
