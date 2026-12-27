"""Probe server observations in a disposable integrated-server world, never a user save."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile

from versions import ROOT, Runtime, arguments
from verify_pack import (
    check_consumer,
    copy_sources,
    drive,
    fuse,
    health,
    prepare,
    run_modes,
    text_node,
    world_ready,
)


def scenario(target: dict, mc: str) -> tuple[dict, list[str]]:
    x, y, z = target["x"], target["y"], target["z"]
    if target["dimension"] != 0 or not all(type(i) is int for i in (x, y, z)):
        raise ValueError("The server control requires an integer Overworld position")
    lamp = f"{x} {y} {z}"
    neighbor = f"{x + 1} {y} {z}"
    chunk = f"{x} {z}"
    if not (4 <= x % 16 <= 11 and 6 <= z % 16 <= 11):
        raise ValueError("Keep the station and viewing platform inside one chunk")
    result = {
        "version": 1,
        "id": "echo_station",
        "world": {"name": "echo_station", "preset": "superflat"},
        "mc_versions": [mc],
        "timeout_ms": 90000,
        "steps": world_ready(),
        "assertions": health(),
    }
    steps = result["steps"]
    markers = []

    def command(text: str) -> None:
        steps.append({"type": "cmd", "text": "/" + text})

    def settle(frames: int) -> None:
        steps.append({"type": "wait", "frames": frames, "timeout_ms": 45000})

    def probe(name: str, condition: str, expected: str) -> None:
        # The SDK input is only a fresh request number. Vanilla, not the test
        # client, evaluates both predicates bracketing the server callback.
        settle(45)
        serial = len(markers) // 2 + 1
        before = f"ECHO_CONTROL_{name}_BEGIN"
        after = f"ECHO_CONTROL_{name}_END"
        markers.extend((before, after))
        command(f"execute {condition} run say {before}")
        settle(12)
        steps.append({"type": "config", "key": "station.request", "value": str(serial)})
        settle(24)
        steps.extend(
            [
                {"type": "tree"},
                text_node(f"Station: Overworld / {lamp}"),
                {
                    **text_node(f"Request {serial} / SDK: {expected}"),
                    "id": "mod:station/sample",
                },
                {
                    "type": "tree_has",
                    "id": "mod:station/raw",
                    "role": "Text",
                    "nonzero_bounds": True,
                },
                text_node("Signal unsupported: zero may mean no reading"),
                {
                    "type": "screenshot",
                    "stage": "final",
                    "save": name.lower() + ".png",
                    "non_blank": True,
                },
            ]
        )
        command(f"execute {condition} run say {after}")
        settle(12)

    absent = f"unless loaded {lamp}"
    powered = f"if loaded {lamp} if block {lamp} minecraft:redstone_lamp[lit=true] if block {neighbor} minecraft:redstone_block"
    dark = f"if loaded {lamp} if block {lamp} minecraft:redstone_lamp[lit=false] if block {neighbor} minecraft:air"
    probe("AWAY", absent, "unavailable")
    command(f"forceload add {chunk}")
    settle(100)
    command(f"setblock {lamp} minecraft:redstone_lamp")
    probe("DARK", dark, "zero")
    command(f"setblock {neighbor} minecraft:redstone_block")
    probe("POWERED", powered, "positive")
    command(f"forceload remove {chunk}")
    command("tick sprint 1200t")
    settle(100)
    probe("GONE", absent, "unavailable")
    command(f"forceload add {chunk}")
    settle(100)
    probe("RETURN", powered, "positive")
    # Repeat with the lamp on the player's screen, not just a remote chunk.
    command(
        f"fill {x - 4} {y - 2} {z - 6} {x + 4} {y - 2} {z + 4} minecraft:smooth_stone"
    )
    command(f"fill {x} {y - 1} {z} {x + 1} {y - 1} {z} minecraft:stone_bricks")
    command(f"tp @p {x + 0.5} {y - 1} {z - 3.5} 0 0")
    settle(130)
    nearby = f"if entity @a[x={x},y={y - 1},z={z - 4},dx=0,dy=1,dz=0]"
    probe("NEAR", f"{powered} {nearby}", "positive")
    command(f"setblock {neighbor} minecraft:air")
    probe("OFF", f"{dark} {nearby}", "zero")
    steps.append(
        {
            "type": "tree_has",
            "id": "mod:station/clock",
            "role": "Text",
            "nonzero_bounds": True,
        }
    )
    return result, markers


def check_world(
    runtime: Runtime, work: Path, pack: Path, path: Path, expected: list[str]
) -> None:
    """Separate missing vanilla evidence from a bad SDK sample or driver failure."""
    with tempfile.TemporaryDirectory(prefix="echo-world-") as temp:
        root = Path(temp)
        failure = None
        try:
            drive(runtime, work, pack, path, game_root=root)
        except subprocess.CalledProcessError as error:
            failure = error
        logs = list(root.glob("opencode/marrow-e2e-*/stdout.log"))
        if len(logs) != 1:
            if failure:
                raise failure
            raise ValueError("Expected exactly one vanilla server log")
        # Never save chat, command input or the full game log as evidence.
        actual = re.findall(
            r"^.*?\[Server thread/INFO\]: (?:\[Not Secure\] )?\[Server\] (ECHO_CONTROL_[A-Z_]+)$",
            logs[0].read_text(errors="replace"),
            re.MULTILINE,
        )
    (work / "vanilla-checks.txt").write_text(
        "".join(f"{marker}\n" for marker in actual)
    )
    if actual != expected:
        raise ValueError(
            f"Vanilla did not confirm the full sequence: {actual!r}, expected {expected!r}"
        ) from failure
    print(f"Confirmed {len(actual)} vanilla controls. Quest credit remains disabled.")
    if failure:
        raise failure


def verify(runtime: Runtime, work: Path, mode: str) -> None:
    work.mkdir(parents=True, exist_ok=False)
    mods = work / "mods"
    copy_sources(ROOT / "packages/echo", mods / "echo")
    probe = copy_sources(ROOT / "examples/station", mods / "station")
    # A literal zero cannot pass the simulated nonzero control.
    check_consumer(runtime, probe)
    pack = fuse(
        runtime, work, "station", 1, grants={"station": {"WorldRead", "Hud", "Assets"}}
    )
    if mode == "pack":
        return
    target = json.loads((probe / "assets/station/target.json").read_text())
    steps, expected = scenario(target, runtime.mc)
    path = prepare(runtime, work, steps)
    if mode != "live":
        return
    check_world(runtime, work, pack, path, expected)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        required=True,
        help="fresh directory for the probe pack and results",
    )
    run_modes(parser)
    with arguments(parser) as (args, runtime):
        verify(runtime, args.out.resolve(), args.mode)


if __name__ == "__main__":
    main()
