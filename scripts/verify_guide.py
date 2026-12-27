"""Exercise the player guide in an unmodified Minecraft client with a real pack."""

import argparse
from pathlib import Path
import subprocess

from versions import ROOT, Runtime, arguments
from verify_pack import (
    Binding,
    check_consumer,
    copy_sources,
    drive,
    fuse,
    health,
    is_link,
    prepare,
    run_modes,
    stage_indexes,
    text_node,
    world_ready,
)


EMPTY_PROJECTS = "Open a page and press F6 to pin it."
# Two in-world bindings, with two labels and one category in each language.
GUIDE_TABLES = {"mcnt": 2, "mloc2": 6}


class Run:
    """One Minecraft process. Every interaction observes a fresh semantic tree."""

    def __init__(self):
        self.steps = world_ready()
        self.steps.append({"type": "wait", "frames": 20})

    def act(self, *, until: str | None = None, **body) -> None:
        self.steps.append({"type": "act", "body": body})
        if until:
            self.steps.append({"type": "wait", "tree_has": "mod:fieldguide/" + until})
        else:
            # Rapid key taps can land on one client tick even with five draws in
            # between. Pace them in the running world, then observe a fresh HUD.
            if body["type"] == "key":
                self.steps.append({"type": "wait", "ticks": 2, "timeout_ms": 5000})
            self.steps.append({"type": "wait", "frames": 5})
        self.steps.append({"type": "tree"})

    def key(self, key: str | int, *, until: str | None = None) -> None:
        field = "key" if isinstance(key, str) else "code"
        self.act(type="key", action="tap", until=until, **{field: key})

    def click(self, widget: str) -> None:
        self.act(type="click", id="mod:fieldguide/" + widget)

    def text(self, widget: str, value: str) -> None:
        self.act(type="text", id="mod:fieldguide/" + widget, value=value)

    def expect(self, *labels: str) -> None:
        self.steps.extend(text_node(label) for label in labels)

    def shot(self, name: str) -> None:
        self.steps.append(
            {
                "type": "screenshot",
                "stage": "final",
                "save": name + ".png",
                "non_blank": True,
            }
        )

    def check_before_quit(self) -> None:
        # The relaunch driver runs assertions after quit. Cache state before each exit.
        self.steps.append({"type": "state"})
        self.steps.extend(health())


def choose_recipe(run: Run, extended: bool, *, keyboard: bool = False) -> str:
    if keyboard:
        run.key(296, until="recipe_name")  # F7
    else:
        run.click("recipes")
    run.expect("Direct power", "Source: harbor:direct", "1 x Redstone block")
    if keyboard:
        # A ClientTick can span several rendered frames. This button appears
        # only after leaving the first recipe; the assertions still check its data.
        run.key(262, until="prev_recipe")  # Right
    else:
        run.click("next_recipe")
    run.expect("Lever switch", "Source: harbor:lever", "1 x Lever")
    if extended:
        run.click("next_recipe")
        run.expect("Wire run", "Source: keeper:wired", "4 x Redstone dust")
    run.shot("recipes")
    if keyboard:
        run.key("Enter", until="active_recipe")
    else:
        run.click("use_recipe")
    name = "Wire run" if extended else "Lever switch"
    run.expect(f"Recipe: {name}", "1 x Redstone lamp")
    return name


def session_projects(run: Run, extended: bool) -> None:
    # Both builds have the same screens. Only the default forgets on close.
    run.click("back")
    run.click("shortcut.1")
    run.click("projects")
    name = choose_recipe(run, extended, keyboard=True)
    run.click("save")
    run.expect("Kept until guide closes")
    run.click("return")
    run.click("back")
    run.key(295)
    run.expect(f"Recipe: {name}", "Kept until guide closes")
    run.key("Escape")
    run.key("G", until="search")
    run.text("search", "tide")
    run.expect("1 result", "Article")  # Closing a session drops the guide preferences.
    run.click("clear")
    run.click("projects")
    run.expect(EMPTY_PROJECTS)
    run.click("return")


def layout(run: Run, progress: str | None = None) -> None:
    run.key("H", until="hud_apply")
    run.expect("HUD layout", "Frame time", "Timer", "100%")
    run.expect("Local world" if progress else "Session only")
    run.key(32)  # Space shows the selected widget.
    run.expect("Hide")
    run.key("Tab")
    run.expect("Show")
    run.click("hud_toggle")
    run.expect("Hide")
    run.click("anchor.2")
    run.click("hud_grow")
    run.expect("125%")
    if progress:
        run.click("widget.2")
        run.expect(progress)
        run.click("hud_toggle")
        run.click("anchor.0")  # Share the frame-time anchor without covering it.
    run.shot("layout")
    # The timer is available immediately. Frame time needs two consecutive
    # samples after a pause, so wait for that reading before checking both.
    run.key("Enter", until="hud.interval")
    run.expect("Frame time", "Timer")
    if progress:
        run.expect("Materials", progress)
    run.shot("hud")


def reader_settings(run: Run, persistent: bool) -> None:
    run.text("search", "tide")
    run.expect("1 result", "Channel crossing", "Article")
    run.click("settings")
    run.expect("Settings", "Local world" if persistent else "Guide only")
    run.expect("Page IDs", "Result details", "Key hints", "No pending changes")
    run.shot("settings")
    run.text("settings.search", "details")
    run.steps.append(
        {"type": "tree_absent", "id_prefix": "mod:fieldguide/option.page_ids"}
    )
    run.click("option.details")
    run.expect("1 pending change")
    run.shot("settings-filter")
    run.click("settings.clear")
    run.click("option.page_ids")
    run.expect("2 pending changes")
    run.click("reset.page_ids")
    run.expect("1 pending change")
    run.click("settings.apply")
    run.expect("1 result", "Channel crossing", "voyage:channel#jetty")
    run.shot("settings-result")
    run.key(297, until="settings.apply")  # F8 edits preferences from the library.
    run.click("reset.details")
    run.key("Escape", until="search")
    run.expect("1 result", "voyage:channel#jetty")
    run.click("clear")


def projects(first: Run, again: Run, extended: bool, *, inspect: bool = False) -> None:
    note = "Keep the east pier lit"
    first.click("projects")
    first.expect(EMPTY_PROJECTS)
    first.click("return")
    first.click("shortcut.1")
    first.click("next")
    first.expect("Step 2 / 3")
    if extended:
        # Neither link was authored in Harbor. Open a backlink, then a direct link.
        first.click("related")
        first.expect("Related pages", "2 results", "Lamp wiring", "Mark the jetty")
        first.shot("backlinks")
        first.click("result.0")
        first.expect("keeper:circuit")
        first.click("related")
        first.expect("harbor:signal#test", "Step 1 / 3")
        first.click("back")
        first.expect("keeper:circuit")
        first.click("back")
        first.click("topic_back")
        first.expect("harbor:signal#test", "Step 2 / 3", "Play")
        first.shot("link-return")
    first.click("projects")
    first.expect("Harbor signal  /  power")
    first.text("note", note)
    first.text("material", "Oak plank")
    first.text("quantity", "2")
    first.click("add")
    first.click("check.0")
    first.expect("1 / 1 ready")
    name = choose_recipe(first, extended)
    total = 4 if extended else 3
    first.expect(f"1 / {total} ready")
    first.click("check.0")
    first.expect(f"2 / {total} ready")
    first.click("save")
    first.expect("Queued for world save")
    first.shot("saved")
    first.key("Escape")
    progress = f"2 / {total} ready"
    layout(first, progress)
    first.check_before_quit()

    # Check the passive layout before any shortcut has opened a screen.
    again.steps.append({"type": "wait", "tree_has": "mod:fieldguide/hud.interval"})
    again.steps.append({"type": "tree"})
    again.expect("Frame time", "Timer", "Materials", progress)
    again.shot("hud-restored")
    if inspect:
        again.key("H", until="hud_apply")
        again.click("widget.3")
        again.expect("Block info", "125%", "Hide")
        again.click("hud_cancel")
    again.key("G", until="search")
    again.text("search", "tide")
    again.expect("1 result", "voyage:channel#jetty")
    again.click("settings")
    again.expect("No pending changes")
    again.shot("settings-restored")
    again.click("reset.details")
    again.key(297, until="search")
    again.expect("1 result", "Article")
    again.click("clear")
    again.key(295, until="note")  # F6
    again.expect(
        "Harbor signal  /  power",
        f"Recipe: {name}",
        f"2 / {total} ready",
        "1 x Redstone lamp",
    )
    again.steps.append(
        {**text_node(note), "role": "Input", "id": "mod:fieldguide/note"}
    )
    again.shot("restored")
    again.click("check.0")
    again.expect(f"1 / {total} ready")
    again.click("check.0")
    again.expect(f"2 / {total} ready")
    again.click("recipes")
    again.expect(name, "Source: keeper:wired" if extended else "Source: harbor:lever")
    again.click("cancel_recipe")
    again.click("resume")
    again.expect("harbor:signal#test", "Step 2 / 3", "Play")
    again.shot("resumed")
    again.click("back")
    again.click("projects")
    again.click("recipes")
    again.click("remove_recipe")
    again.expect("1 / 1 ready", "2 x Oak plank")
    again.click("return")  # Discard the draft, not the original recipe.
    again.click("projects")
    again.expect(f"Recipe: {name}")
    again.click("unpin")
    again.expect("Unpin again to delete this project.")
    again.click("unpin")
    again.click("projects")
    again.expect(EMPTY_PROJECTS)
    again.key("Escape", until="hud.materials")
    again.expect("0 / 0 ready")
    again.check_before_quit()


def related(r: Run, total: int) -> None:
    r.expect(f"{total} results")
    r.click("next_list")
    # At GUI scale 3 the second screen holds both rows 2 and 3.
    r.expect("Channel crossing")
    r.click("result.3")
    r.expect("voyage:channel#jetty")
    r.click("back")
    r.click("prior_list")
    r.expect("Harbor signal")
    r.text("search", "keeper:marker")
    r.expect("1 result", "Mark the jetty")
    r.click("open")
    r.expect("keeper:marker")
    r.click("back")
    r.text("search", "tide")
    r.expect("1 result")
    r.click("shortcut.0")
    r.expect("Related pages", "2 results", "Lamp wiring", "Harbor signal")
    r.shot("choices")
    r.click("result.0")
    r.expect("keeper:circuit")
    r.shot("addon")
    r.click("back")
    r.click("result.1")
    r.expect("harbor:signal#test")
    r.click("back")
    r.click("topic_back")
    r.expect("1 result", "Channel crossing")
    r.key("Enter")
    r.expect("voyage:channel#jetty")
    r.click("back")
    r.click("shortcut.1")
    r.expect("harbor:signal#test")


def lessons(r: Run, total: int) -> None:
    r.expect("Field guide", "Harbor signal", "Channel crossing")
    r.shot("library")
    r.click("shortcut.0")
    r.expect("harbor:signal#test", "Step 1 / 3")
    r.click("next")
    r.expect("Step 2 / 3")
    r.shot("powered")
    r.click("play")
    r.expect("Pause")
    r.click("play")
    r.expect("Play", "Step 2 / 3")
    r.click("previous")
    r.expect("Step 1 / 3")
    r.click("replay")
    r.expect("Pause")
    r.click("back")
    r.click("shortcut.1")
    r.expect("harbor:signal#test")
    r.click("back")
    r.click("language")
    r.expect("Lámpara del puerto")
    r.text("search", "señal")
    r.expect("1 result")
    r.shot("search")
    r.key("Enter")
    r.expect("harbor:signal#test", "Step 1 / 3")
    r.click("next")
    r.expect("Step 2 / 3")
    r.shot("spanish")
    r.click("next")
    r.expect("Step 3 / 3")
    r.click("replay")
    r.expect("Step 1 / 3")
    r.click("play")
    r.click("back")
    r.expect("1 result")
    r.text("search", "unfindable")
    r.expect("No lessons found")
    r.click("clear")
    r.expect(f"{total} results")
    r.click("result.1")
    r.expect("voyage:channel#jetty", "Showing en_us")
    r.shot("article")
    r.click("close")
    r.key("G", until="search")
    r.expect(f"{total} results")
    # Navigate both shortcuts and a search result using only keys.
    r.key(266)
    r.expect("harbor:signal#test")
    r.key(262)
    r.expect("Step 2 / 3")
    r.key(259)
    r.key(267)
    r.expect("Step 1 / 3")
    r.key(259)
    r.key(264)
    r.key("Enter")
    r.expect("voyage:channel#jetty")


def inspection(run: Run, extended: bool, persistent: bool) -> None:
    # Only the driver sets up the disposable world. The mod gets no commands,
    # positions or expected state through its configuration.
    def command(text: str, frames: int = 0) -> None:
        run.steps.append({"type": "cmd", "text": "/" + text})
        if frames:
            run.steps.extend([{"type": "wait", "frames": frames}, {"type": "tree"}])

    def absent(prefix: str) -> None:
        run.steps.append(
            {"type": "tree_absent", "id_prefix": "mod:fieldguide/" + prefix}
        )

    command("forceload add 8 8", 50)
    command("fill 4 78 3 12 78 11 minecraft:stone")
    command("setblock 8 80 8 minecraft:redstone_lamp")
    command("tp @p 8.5 79 5.5 0 0", 140)
    run.expect("Redstone Lamp", "minecraft:redstone_lamp", "Light: Off")
    if extended:
        run.expect("Tip: Try a lever")
    else:
        absent("detail.keeper:")
    run.shot("inspection-off")
    command("setblock 9 80 8 minecraft:redstone_block", 50)
    run.expect("Redstone Lamp", "Light: On")
    run.shot("inspection-on")
    run.key("G", until="inspect_page")
    absent("inspect.")
    run.expect("About: Redstone Lamp")
    run.shot("inspection-guide")
    run.click("inspect_page")
    if extended:
        run.expect("Related pages", "2 results", "Lamp wiring", "Harbor signal")
        run.shot("inspection-choices")
        run.click("result.1")
    run.expect("harbor:signal#test", "Step 1 / 3")
    run.shot("inspection-lesson")
    run.key("Escape", until="inspect.title")
    slot = "widget.3" if persistent else "widget.2"
    run.key("H", until="hud_apply")
    absent("inspect.")
    run.click(slot)
    run.expect("Block info", "Hide")
    run.click("hud_toggle")
    run.click("hud_apply")
    absent("inspect.")
    absent("detail.")
    run.key("H", until="hud_apply")
    run.click(slot)
    run.expect("Show")
    run.click("hud_toggle")
    run.click("anchor.0")
    run.click("hud_grow")
    run.expect("125%")
    run.shot("inspection-layout")
    run.key("Enter", until="inspect.title")
    run.expect("Light: On")
    run.shot("inspection-moved")
    command("setblock 8 80 8 minecraft:stone", 40)
    run.expect("Stone", "minecraft:stone")
    absent("detail.")
    run.shot("inspection-stone")

    # This block has no predeclared subject, guide sidecar or separate tooltip file.
    command("setblock 8 80 8 minecraft:oak_log[axis=y]", 40)
    run.expect("Oak Log", "minecraft:oak_log", "Grain: Upright")
    run.shot("card-upright")
    command("setblock 8 80 8 minecraft:oak_log[axis=x]", 40)
    run.expect("Oak Log", "Grain: East / west")
    run.shot("card-sideways")
    run.key("G", until="inspect_page")
    run.expect("About: Oak Log")
    run.click("inspect_page")
    run.expect("woodshop:logs#page", "Lay a log sideways")
    run.shot("card-article")
    run.click("projects")
    run.expect("Lay a log sideways", "0 / 0 ready", "Open page")
    absent("recipes")
    run.key(296)  # F7 has no action on a project without recipes.
    absent("recipe_heading")
    run.expect("Open page")
    run.shot("card-plan")
    run.key("Escape", until="inspect.title")
    command("tp @p 8.5 79 5.5 0 -65", 35)
    absent("inspect.")
    absent("detail.")
    run.shot("inspection-clear")
    command("forceload remove 8 8")


def scenario(
    extended: bool, persistent: bool, mc: str, *, inspect: bool = False
) -> dict:
    first = Run()
    if inspect:
        inspection(first, extended, persistent)
    first.key("G", until="search")
    reader_settings(first, persistent)
    game = {
        "version": 1,
        "id": "echo_projects" if persistent else "echo_fieldguide",
        "mc_versions": [mc],
        "timeout_ms": 90000,
        "world": {"name": "guide", "preset": "superflat"},
        "steps": first.steps,
        "assertions": health(),
    }
    if persistent:
        again = Run()
        projects(first, again, extended, inspect=inspect)
        game["relaunch"] = {
            "reuse_game_dir": True,
            "expected_msav_files": ["saves/guide/data/marrow/fieldguide.msav"],
        }
        game["reload_steps"] = again.steps
    else:
        first.key("Tab")
        total = 2 + (2 if extended else 0) + int(inspect)
        if extended:
            related(first, total)
        else:
            lessons(first, total)
        session_projects(first, extended)
        first.key("Escape")
        first.shot("closed")
        layout(first)
        first.key("G", until="search")
        first.click("hud_layout")
        first.expect("HUD layout")
        first.click("hud_reset")
        first.click("hud_cancel")
        first.expect("Field guide")
        first.key("Escape", until="hud.interval")
        first.expect("Frame time", "Timer")
        first.steps.append({"type": "state"})
        first.steps.append(
            {"type": "state_eq", "field": "mc_screen_open", "value": False}
        )
    return game


def guide_binding(persistent: bool, *, inspect: bool = False) -> Binding:
    """The default guide has no world or save access."""
    entry, extra = {
        (False, False): (None, ()),
        (True, False): ("world_entry", ("Save",)),
        (False, True): ("inspection_entry", ("WorldRead",)),
        (True, True): ("inspect_saved_entry", ("Save", "WorldRead")),
    }[persistent, inspect]
    return Binding("fieldguide", ("Assets", "Hud", "Input"), entry, extra)


def checked_content(source: Path, work: Path) -> Path:
    """Keep pack output outside the source tree, including unfinished siblings."""
    if is_link(source):
        raise ValueError(f"Expected unlinked content: {source}")
    if source.is_dir():
        boundary = source
    elif source.is_file() and source.suffix == ".json" and not is_link(source.parent):
        boundary = source.parent
    else:
        raise ValueError(f"Expected a content folder or publisher/card.json: {source}")
    if work.resolve().is_relative_to(boundary.resolve()):
        raise ValueError("Choose an output directory outside your content")
    return source.resolve()


def verify(
    runtime: Runtime,
    work: Path,
    mode: str,
    extended: bool,
    persistent: bool,
    *,
    inspect: bool = False,
    content: Path | None = None,
) -> None:
    if content is not None:
        if mode != "pack" or extended:
            raise ValueError("Use --content with --pack-only and without --extended")
        content = checked_content(content, work)
    work.mkdir(parents=True, exist_ok=False)
    samples = content is None
    binding = guide_binding(persistent, inspect=inspect)
    client = binding.stage(work / "mods", include_assets=samples)
    if not samples:
        # Keep the client’s Key Binds translations without the demo book or art.
        copy_sources(
            ROOT / "examples/fieldguide/assets/fieldguide/lang",
            client / "assets/fieldguide/lang",
        )
    if content is None:
        subjects = ROOT / "examples/subjects.json"
        content = ROOT / "examples/content"
        if extended or inspect:
            content = copy_sources(content, work / "content")
        if inspect:
            copy_sources(ROOT / "tests/addons/meter", content / "meter")
            copy_sources(ROOT / "examples/starter/woodshop", content / "woodshop")
        if extended:
            copy_sources(ROOT / "tests/addons/keeper", content / "keeper")
    else:
        subjects = work / "subjects.json"
        subjects.write_text("[]", encoding="utf-8")
    index = work / "index.json"
    lessons = work / "lessons.json"
    subprocess.run(
        [
            "blood",
            "--db",
            work / ".blood/indexer",
            "run",
            "echo_index.main",
            "--",
            subjects,
            content,
            index,
            "--guide",
            lessons,
        ],
        cwd=ROOT,
        check=True,
    )
    # Report invalid cards before installing and testing a consumer SDK.
    check_consumer(runtime, client)
    # Custom builds have no demo shortcuts or diagram atlas.
    expected_assets = (6 if samples else 4) + stage_indexes(
        content,
        client / "assets",
        "fieldguide",
        index.read_bytes(),
        lessons=lessons.read_bytes(),
    )
    pack = fuse(
        runtime,
        work,
        "guide",
        expected_assets,
        grants=binding.grants,
        tables=GUIDE_TABLES,
    )
    if mode != "pack":
        path = prepare(
            runtime, work, scenario(extended, persistent, runtime.mc, inspect=inspect)
        )
        if mode == "live":
            drive(runtime, work, pack, path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    run_modes(parser)
    parser.add_argument(
        "--content",
        type=Path,
        help="build one publisher/card.json or a folder of publishers, without samples (--pack-only)",
    )
    parser.add_argument(
        "--inspect",
        action="store_true",
        help="enable read-only crosshair details and exercise the block tooltip",
    )
    parser.add_argument(
        "--extended",
        action="store_true",
        help="include a second author with two articles and an alternative recipe",
    )
    parser.add_argument(
        "--world-save",
        "--planner",
        dest="persistent",
        action="store_true",
        help="persist projects and HUD in a local world; live mode checks a restart",
    )
    with arguments(parser) as (args, runtime):
        verify(
            runtime,
            args.out.resolve(),
            args.mode,
            args.extended,
            args.persistent,
            inspect=args.inspect,
            content=args.content,
        )
