"""Stage Echo and a separate consumer outside the SDK. No edits to the source pack."""

import argparse
from copy import deepcopy
import json
import os
import platform
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
CASES = (
    "baseline",
    "reordered",
    "missing",
    "restored",
    "extended",
    "mismatch",
    "reload",
)


def replace_label(scenario: dict, prefix: str, expected: str) -> None:
    (node,) = [
        a for a in scenario["assertions"] if a.get("label", "").startswith(prefix)
    ]
    node["label"] = expected


def check_consumer(sdk: Path, name: str, *libraries: str) -> None:
    """Build and test an out-of-tree consumer against the distributed SDK."""
    with tempfile.TemporaryDirectory(prefix="echo-sdk-") as directory:
        root = Path(directory) / "sdk"
        subprocess.run(
            [sdk / "dist/marrow", "sdk", "install", "--from", sdk, "--dest", root],
            check=True,
        )
        client = Path("examples") / name
        shutil.copytree(ROOT / client, root / client)
        for library in libraries:
            source = Path("packages") / library
            shutil.copytree(ROOT / source, root / source)
        members = sorted(
            file.parent.relative_to(root).as_posix()
            for file in root.rglob("package.blood")
        )
        (root / "workspace.blood").write_text(
            "Workspace { members: " + json.dumps(members) + " }\n"
        )
        subprocess.run(["blood", "test", "--release", client], cwd=root, check=True)
        subprocess.run(["blood", "lint", client], cwd=root, check=True)


def text_node(label: str) -> dict:
    return {"type": "tree_has", "role": "Text", "nonzero_bounds": True, "label": label}


def with_tides(scenario: dict) -> None:
    replace_label(scenario, "voyage:", "voyage:channel  /  3 contributions")
    replace_label(
        scenario, "Echo  /", "Echo  /  Extension explorer    5 paths    0 issues"
    )
    scenario["assertions"].append(
        text_node("tides:call / voyage:channel#jetty / voyage:channel")
    )


def without_bell(scenario: dict) -> None:
    replace_label(scenario, "access:pulse /", "access:pulse / missing bells:ready")
    replace_label(scenario, "minecraft:", "minecraft:redstone_lamp  /  4 contributions")
    replace_label(
        scenario, "Echo  /", "Echo  /  Extension explorer    3 paths    1 issue"
    )


def stage_reloads(scenario: dict, assets: Path, index: dict) -> None:
    """Compare every visible branch before and after each change in one world."""
    inspector = assets / "inspector"
    shutil.copytree(ROOT / "tests/addons/tides", assets / "tides")
    (inspector / "invalid.json").write_text("[")
    original = index["sources"]
    for name, sources in [
        ("tides", [*original, "tides:call.json"]),
        ("broken", [*original, "inspector:invalid.json"]),
        ("incomplete", [s for s in original if s != "voyage:channel.json"]),
        ("quiet", [s for s in original if s != "bells:cue.json"]),
    ]:
        (inspector / f"{name}.json").write_text(
            json.dumps({**index, "sources": sources})
        )

    expanded = {"assertions": deepcopy(scenario["assertions"])}
    with_tides(expanded)
    quiet = {"assertions": deepcopy(scenario["assertions"])}
    without_bell(quiet)
    steps = scenario["steps"]
    steps.extend(scenario["assertions"])
    steps.append(text_node("Active catalog: catalog"))
    for name, status, expected in [
        ("tides", "Active catalog: tides", expanded),
        ("broken", "Kept tides / malformed inspector:invalid.json", expanded),
        ("absent", "Kept tides / cannot read inspector:absent.json", expanded),
        ("incomplete", "Kept tides / missing voyage:channel", expanded),
        ("quiet", "Active catalog: quiet", quiet),
        ("catalog", "Active catalog: catalog", None),
    ]:
        steps.extend(
            [
                {"type": "config", "key": "inspector.catalog", "value": name},
                {"type": "wait", "frames": 12},
                {"type": "tree"},
                {
                    "type": "screenshot",
                    "stage": "final",
                    "save": f"{name}.png",
                    "non_blank": True,
                },
                text_node(status),
            ]
        )
        if expected is not None:
            steps.extend(expected["assertions"])
    # The scenario's original assertions run after the final restoration.


def stage(work: Path, case: str, indexer: Path) -> Path:
    mods = work / "mods"
    shutil.copytree(ROOT / "packages/echo", mods / "echo")
    shutil.copytree(ROOT / "examples/inspector", mods / "inspector")
    assets = mods / "inspector/assets"
    content = shutil.copytree(ROOT / "examples/content", work / "content")
    scenario = json.loads((ROOT / "tests/harbor.json").read_text())
    if case in ("reordered", "missing", "restored"):
        guide = content / "harbor/lesson.json"
        entries = json.loads(guide.read_text())
        guide.write_text(json.dumps(entries[::-1]))
    if case in ("missing", "restored"):
        bell = content / "bells/cue.json"
        bell.unlink()
        if case == "restored":
            shutil.copyfile(ROOT / "examples/content/bells/cue.json", bell)
        else:
            without_bell(scenario)
    if case == "extended":
        # Only the add-on folder changes. The consumer knows neither cue's ID.
        shutil.copytree(ROOT / "tests/addons/tides", content / "tides")
        with_tides(scenario)
    if case == "mismatch":
        pulse = content / "access/pulse.json"
        data = json.loads(pulse.read_text())
        data[0]["target"]["version"] = 2
        pulse.write_text(json.dumps(data))
        replace_label(
            scenario, "minecraft:", "minecraft:redstone_lamp  /  5 contributions"
        )
        replace_label(
            scenario, "access:pulse /", "access:pulse / incompatible bells:ready"
        )
        scenario["assertions"].append(
            text_node(
                "bells:ready / harbor:signal#test / harbor:signal / minecraft:redstone_lamp"
            )
        )
        replace_label(
            scenario, "Echo  /", "Echo  /  Extension explorer    4 paths    1 issue"
        )

    index_file = work / "index.json"
    subprocess.run(
        [indexer, ROOT / "examples/subjects.json", content, index_file], check=True
    )
    index = json.loads(index_file.read_text())
    if case == "reordered":
        # Exercise the runtime independently of the importer's canonical ordering.
        index["sources"].reverse()
    stage_index(content, assets, "inspector", "catalog.json", index)
    if case == "reload":
        stage_reloads(scenario, assets, index)
    scenario_file = work / "scenario.json"
    scenario_file.write_text(json.dumps(scenario))
    return scenario_file


def stage_index(
    content: Path, assets: Path, owner: str, filename: str, index: dict
) -> None:
    for name in index["sources"]:
        namespace, source = name.split(":")
        destination = assets / namespace / source
        if namespace == owner or destination.exists():
            raise ValueError(f"Source {name} conflicts with {owner} assets")
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(content / namespace / source, destination)
    (assets / owner / filename).write_text(json.dumps(index))


def verify(sdk: Path, work: Path, case: str, pack_only: bool, indexer: Path) -> None:
    print(f"{case}: {work}", flush=True)
    work.mkdir(parents=True, exist_ok=False)
    scenario = stage(work, case, indexer)
    expected_assets = {"missing": 7, "extended": 9, "reload": 14}.get(case, 8)
    pack = fuse(sdk, work, "harbor", expected_assets)
    if not pack_only:
        drive(sdk, work, pack, scenario)


def fuse(sdk: Path, work: Path, name: str, expected_assets: int) -> Path:
    cli = sdk / "dist/marrow"
    pack = work / f"{name}.clot"
    subprocess.run(
        [
            cli,
            "fuse",
            "--compile",
            work / "mods",
            "--sdk",
            sdk,
            "--mc",
            "26.1.2",
            "--no-vessel-patches",
            "-o",
            pack,
        ],
        cwd=work,
        check=True,
    )
    inspected = subprocess.run(
        [cli, "inspect", pack, "--json"], cwd=work, stdout=subprocess.PIPE, check=True
    )
    metadata = json.loads(inspected.stdout)
    expected_mods = {p.parent.name for p in (work / "mods").glob("*/marrow.blood")}
    if (
        not metadata["digest_ok"]
        or metadata["mod_count"] != len(expected_mods)
        or {mod["id"] for mod in metadata["mods"]} != expected_mods
        or metadata["assets"] != expected_assets
    ):
        raise RuntimeError(f"Unexpected contents in {pack}")
    return pack


def drive(
    sdk: Path, work: Path, pack: Path, scenario: Path, *, game_root: Path | None = None
) -> None:
    cli = sdk / "dist/marrow"
    driver = [
        cli,
        "mc-driver",
        "--require-runtime",
        "--mc",
        "26.1.2",
        "--clot",
        pack,
        "--scenario",
        scenario,
        "--timeout-sec",
        "150",
        "--out-dir",
        work / "results",
    ]
    if not os.environ.get("DISPLAY"):
        driver = [
            "xvfb-run",
            "-a",
            "-s",
            "-screen 0 1280x720x24 +extension GLX",
            *driver,
        ]
    # This Marrow driver defaults to x86-64 on Linux when Bash hasn't exported HOSTTYPE.
    env = {**os.environ, "HOSTTYPE": platform.machine()}
    if game_root is not None:
        # Keep the disposable world just long enough to check server-side evidence.
        env["TMPDIR"] = str(game_root)
        driver.append("--keep-gamedir")
    subprocess.run(driver, cwd=sdk, env=env, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES)
    parser.add_argument(
        "--pack-only", action="store_true", help="skip Minecraft; not a live proof"
    )
    parser.add_argument(
        "--out", type=Path, help="keep packs and results under a fresh directory"
    )
    args = parser.parse_args()
    if not os.environ.get("MARROW_SDK"):
        parser.error("set MARROW_SDK to a built Marrow checkout")
    sdk = Path(os.environ["MARROW_SDK"]).resolve()
    with tempfile.TemporaryDirectory(prefix="echo-probe-") as tmp:
        out = args.out.resolve() if args.out else Path(tmp)
        indexer = Path(tmp) / "echo-index"
        subprocess.run(
            ["blood", "build", "echo_index.main", "-o", indexer], cwd=ROOT, check=True
        )
        for case in [args.case] if args.case else CASES:
            verify(sdk, out / case, case, args.pack_only, indexer)
        if not args.case:
            expected = (out / "baseline/index.json").read_bytes()
            for case in ("reordered", "restored", "mismatch"):
                if (out / case / "index.json").read_bytes() != expected:
                    raise RuntimeError(f"Unexpected index change for {case}")


if __name__ == "__main__":
    main()
