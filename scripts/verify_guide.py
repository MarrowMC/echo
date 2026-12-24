"""Exercise the player guide in an unmodified Minecraft client with a real pack."""

import argparse
import json
from pathlib import Path
import subprocess

from versions import ROOT, Runtime, arguments
from verify_pack import (
    check_consumer,
    copy_sources,
    drive,
    fuse,
    prepare,
    run_modes,
    stage_index,
    text_node,
)


def health() -> list[dict]:
    return [
        {"type": "state_eq", "field": "in_world", "value": True},
        {"type": "state_eq", "field": "trap_count", "value": 0},
        {"type": "state_eq", "field": "quarantined_count", "value": 0},
    ]


class Run:
    """One Minecraft process. Every interaction observes a fresh semantic tree."""

    def __init__(self):
        self.steps = [
            {
                "method": "POST",
                "path": "/wait",
                "body": {"splash_done": True, "timeout_ms": 90000},
            },
            {
                "method": "POST",
                "path": "/wait",
                "body": {
                    "state_eq": {"field": "in_world", "value": True},
                    "timeout_ms": 90000,
                },
            },
            {"type": "wait", "frames": 20},
        ]
        self.key("G")

    def act(self, **body) -> None:
        self.steps.extend(
            [
                {"type": "act", "body": body},
                {"type": "wait", "frames": 5},
                {"type": "tree"},
            ]
        )

    def key(self, key: str | int) -> None:
        field = "key" if isinstance(key, str) else "code"
        self.act(type="key", action="tap", **{field: key})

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

    def quit_world(self) -> None:
        self.key("Escape")
        # The relaunch driver runs assertions after quit. Cache state before each exit.
        self.steps.append({"type": "state"})
        self.steps.extend(health())


def projects(first: Run, again: Run) -> None:
    empty = "Open a lesson and press F6 to pin it."
    note = "Keep the east pier lit"
    first.click("projects")
    first.expect(empty)
    first.click("return")
    first.click("shortcut.1")
    first.click("next")
    first.expect("Step 2 / 3")
    first.click("projects")
    first.expect("Harbor signal  /  power")
    first.text("note", note)
    first.text("material", "Redstone lamp")
    first.text("quantity", "2")
    first.click("add")
    first.text("material", "Redstone block")
    first.click("add")
    first.click("check.0")
    first.expect("1 / 2 ready")
    first.click("save")
    first.expect("Queued for world save")
    first.shot("saved")
    first.quit_world()

    again.key(295)  # F6
    again.expect(
        "Harbor signal  /  power",
        "1 / 2 ready",
        "2 x Redstone lamp",
        "1 x Redstone block",
    )
    again.steps.append(
        {**text_node(note), "role": "Input", "id": "mod:fieldguide/note"}
    )
    again.shot("restored")
    # The total alone would pass with the two checkmarks swapped.
    again.click("check.0")
    again.expect("0 / 2 ready")
    again.click("check.0")
    again.expect("1 / 2 ready")
    again.click("resume")
    again.expect("harbor:signal#test", "Step 2 / 3", "Play")
    again.shot("resumed")
    again.click("back")
    again.click("projects")
    again.click("unpin")
    again.expect("Unpin again to delete this project.")
    again.click("unpin")
    again.click("projects")
    again.expect(empty)
    again.quit_world()


def related(r: Run) -> None:
    r.expect("4 results")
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


def lessons(r: Run) -> None:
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
    r.expect("2 results")
    r.click("result.1")
    r.expect("voyage:channel#jetty", "Showing en_us")
    r.shot("article")
    r.click("close")
    r.key("G")
    r.expect("2 results")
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


def scenario(extended: bool, planner: bool, mc: str) -> dict:
    first = Run()
    game = {
        "version": 1,
        "id": "echo_projects" if planner else "echo_guide",
        "mc_versions": [mc],
        "timeout_ms": 90000,
        "world": {"name": "guide", "preset": "superflat"},
        "steps": first.steps,
        "assertions": health(),
    }
    if planner:
        again = Run()
        projects(first, again)
        game["relaunch"] = {
            "reuse_game_dir": True,
            "expected_msav_files": ["saves/guide/data/marrow/fieldguide.msav"],
        }
        game["reload_steps"] = again.steps
    else:
        first.key("Tab")
        if extended:
            related(first)
        else:
            lessons(first)
        first.key("Escape")
        first.shot("closed")
        first.steps.append(
            {"type": "state_eq", "field": "mc_screen_open", "value": False}
        )
    return game


def verify(
    runtime: Runtime, work: Path, mode: str, extended: bool, planner: bool
) -> None:
    work.mkdir(parents=True, exist_ok=False)
    mods = work / "mods"
    libraries = ["echo", "guide"]
    client = copy_sources(ROOT / "examples/fieldguide", mods / "fieldguide")
    if planner:
        # Only this profile replaces the entry point and grants world saves.
        libraries.append("plan")
        copy_sources(ROOT / "examples/planner", client, overlay=True)
    for library in libraries:
        mod_id = "echo" if library == "echo" else f"echo_{library}"
        copy_sources(ROOT / "packages" / library, mods / mod_id)
    check_consumer(runtime, client, *libraries)
    content = ROOT / "examples/content"
    if extended:
        content = copy_sources(content, work / "content")
        copy_sources(ROOT / "tests/addons/keeper", content / "keeper")
    index = work / "index.json"
    lessons = work / "lessons.json"
    subprocess.run(
        [
            "blood",
            "run",
            "echo_index.main",
            "--",
            ROOT / "examples/subjects.json",
            content,
            index,
            "--guide",
            lessons,
        ],
        cwd=ROOT,
        check=True,
    )
    # Two indexes plus the book settings, diagram atlas and all their sources.
    expected_assets = 4
    for path, name in ((index, "catalog.json"), (lessons, "lessons.json")):
        manifest = json.loads(path.read_text())
        stage_index(content, client / "assets", "fieldguide", name, manifest)
        expected_assets += len(manifest["sources"])
    caps = {"Input", "Hud", "Assets"}
    if planner:
        caps.add("WorldWrite")
    pack = fuse(runtime, work, "guide", expected_assets, grants={"fieldguide": caps})
    if mode != "pack":
        path = prepare(runtime, work, scenario(extended, planner, runtime.mc))
        if mode == "live":
            drive(runtime, work, pack, path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    run_modes(parser)
    parser.add_argument(
        "--extended",
        action="store_true",
        help="include a second author with two more articles",
    )
    parser.add_argument(
        "--planner",
        action="store_true",
        help="enable the local world notebook and verify a full game restart",
    )
    with arguments(parser) as (args, runtime):
        verify(
            runtime,
            args.out.resolve(),
            args.mode,
            args.extended,
            args.planner,
        )
