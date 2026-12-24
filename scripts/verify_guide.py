"""Exercise the player guide in an unmodified Minecraft client with a real pack."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess

from verify_pack import ROOT, check_consumer, drive, fuse, stage_index, text_node


def scenario(extended: bool) -> dict:
    steps = [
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

    def act(action: dict) -> None:
        steps.extend(
            [
                {"type": "act", "body": action},
                {"type": "wait", "frames": 5},
                {"type": "tree"},
            ]
        )

    def key(k: str) -> None:
        act({"type": "key", "key": k, "action": "tap"})

    def click(widget: str) -> None:
        act({"type": "click", "id": "mod:fieldguide/" + widget})

    def search(term: str) -> None:
        act({"type": "text", "id": "mod:fieldguide/search", "value": term})

    def shot(name: str) -> None:
        steps.append(
            {
                "type": "screenshot",
                "stage": "final",
                "save": name + ".png",
                "non_blank": True,
            }
        )

    key("G")
    key("Tab")
    if extended:
        # The base UI fits three rows. Reach a fourth page without a keyboard.
        steps.append(text_node("4 results"))
        click("next_list")
        steps.append(text_node("Channel crossing"))
        click("open")
        steps.append(text_node("voyage:channel#jetty"))
        click("back")
        click("prior_list")
        steps.append(text_node("Mark the jetty"))
        search("tide")
        steps.append(text_node("1 result"))
        click("shortcut.0")
        steps.extend(
            [
                text_node("Related pages"),
                text_node("2 results"),
                text_node("Lamp wiring"),
                text_node("Harbor signal"),
            ]
        )
        shot("choices")
        click("result.0")
        steps.append(text_node("keeper:circuit"))
        shot("addon")
        click("back")
        click("result.1")
        steps.append(text_node("harbor:signal#test"))
        click("back")
        click("topic_back")
        steps.extend([text_node("1 result"), text_node("Channel crossing")])
        key("Enter")
        steps.append(text_node("voyage:channel#jetty"))
        click("back")
        # The hint still links directly to the original named step.
        click("shortcut.1")
        steps.append(text_node("harbor:signal#test"))
    else:
        steps.extend(
            [
                text_node("Field guide"),
                text_node("Harbor signal"),
                text_node("Channel crossing"),
            ]
        )
        shot("library")
        click("shortcut.0")
        steps.extend([text_node("harbor:signal#test"), text_node("Step 1 / 3")])
        click("next")
        steps.append(text_node("Step 2 / 3"))
        shot("powered")
        click("play")
        steps.append(text_node("Pause"))
        click("play")
        steps.append(text_node("Play"))
        steps.append(text_node("Step 2 / 3"))
        click("previous")
        steps.append(text_node("Step 1 / 3"))
        click("replay")
        steps.append(text_node("Pause"))
        click("back")
        click("shortcut.1")
        steps.append(text_node("harbor:signal#test"))
        click("back")
        click("language")
        steps.append(text_node("Lámpara del puerto"))
        search("señal")
        steps.append(text_node("1 result"))
        shot("search")
        key("Enter")
        steps.extend([text_node("harbor:signal#test"), text_node("Step 1 / 3")])
        click("next")
        steps.append(text_node("Step 2 / 3"))
        shot("spanish")
        click("next")
        steps.append(text_node("Step 3 / 3"))
        click("replay")
        steps.append(text_node("Step 1 / 3"))
        click("play")
        click("back")
        steps.append(text_node("1 result"))
        search("unfindable")
        steps.append(text_node("No lessons found"))
        click("clear")
        steps.append(text_node("2 results"))
        click("result.1")
        steps.append(text_node("voyage:channel#jetty"))
        steps.append(text_node("Showing en_us"))
        shot("article")
        click("close")
        key("G")
        steps.append(text_node("2 results"))
        # Use the keyboard alone, including the two subject shortcuts.
        act({"type": "key", "code": 266, "action": "tap"})
        steps.append(text_node("harbor:signal#test"))
        act({"type": "key", "code": 262, "action": "tap"})
        steps.append(text_node("Step 2 / 3"))
        act({"type": "key", "code": 259, "action": "tap"})
        act({"type": "key", "code": 267, "action": "tap"})
        steps.append(text_node("Step 1 / 3"))
        act({"type": "key", "code": 259, "action": "tap"})
        act({"type": "key", "code": 264, "action": "tap"})
        key("Enter")
        steps.append(text_node("voyage:channel#jetty"))
    key("Escape")
    shot("closed")
    steps.append({"type": "state_eq", "field": "mc_screen_open", "value": False})
    return {
        "version": 1,
        "id": "echo_guide",
        "mc_versions": ["26.1.2"],
        "timeout_ms": 90000,
        "world": {"name": "guide", "preset": "superflat"},
        "steps": steps,
        "assertions": [
            {"type": "state_eq", "field": "in_world", "value": True},
            {"type": "state_eq", "field": "trap_count", "value": 0},
            {"type": "state_eq", "field": "quarantined_count", "value": 0},
        ],
    }


def verify(sdk: Path, work: Path, pack_only: bool, extended: bool) -> None:
    work.mkdir(parents=True, exist_ok=False)
    check_consumer(sdk, "fieldguide", "echo", "guide")
    mods = work / "mods"
    shutil.copytree(ROOT / "packages/echo", mods / "echo")
    shutil.copytree(ROOT / "packages/guide", mods / "echo_guide")
    client = shutil.copytree(ROOT / "examples/fieldguide", mods / "fieldguide")
    content = ROOT / "examples/content"
    if extended:
        content = shutil.copytree(content, work / "content", symlinks=True)
        shutil.copytree(ROOT / "tests/addons/keeper", content / "keeper")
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
    pack = fuse(sdk, work, "guide", expected_assets)
    if not pack_only:
        path = work / "scenario.json"
        path.write_text(json.dumps(scenario(extended), ensure_ascii=False, indent=2))
        drive(sdk, work, pack, path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pack-only", action="store_true")
    parser.add_argument(
        "--extended",
        action="store_true",
        help="include a second author with two more articles",
    )
    args = parser.parse_args()
    if not os.environ.get("MARROW_SDK"):
        parser.error("set MARROW_SDK to a built Marrow checkout")
    verify(
        Path(os.environ["MARROW_SDK"]).resolve(),
        args.out.resolve(),
        args.pack_only,
        args.extended,
    )
