"""Stage Echo and a separate consumer outside the SDK. No edits to the source pack."""

import argparse
from copy import deepcopy
from dataclasses import dataclass
import json
import os
import platform
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from versions import POLICY, ROOT, Runtime, arguments, write_lock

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


def is_link(path: Path) -> bool:
    """Windows directory junctions are distinct from symlinks on Python 3.12+."""
    return path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction())


def copy_sources(source: Path, target: Path, *, include_assets: bool = True) -> Path:
    """Stage only authored Blood and JSON, never local caches, links or saves."""

    if is_link(source):
        raise ValueError(f"Cannot copy linked source: {source}")
    if target.resolve().is_relative_to(source.resolve()):
        raise ValueError(f"Cannot stage {target} inside its source {source}")

    def skip(folder: str, names: list[str]) -> set[str]:
        return {
            name
            for name in names
            if name.startswith(".")
            or (not include_assets and name == "assets")
            or is_link(Path(folder) / name)
            or (
                not name.endswith((".blood", ".json"))
                and not (Path(folder) / name).is_dir()
            )
        }

    return shutil.copytree(source, target, ignore=skip)


def consumer_path(name: str) -> Path:
    # Manifest exclusions use workspace-relative paths, even for staged sources.
    return Path("tests" if name in POLICY["test_mods"] else "examples") / name


def check_consumer(runtime: Runtime, source: Path) -> None:
    """Build and test an out-of-tree consumer against the distributed SDK."""
    with tempfile.TemporaryDirectory(prefix="echo-sdk-") as directory:
        root = Path(directory) / "sdk"
        subprocess.run(
            [runtime.cli, "sdk", "install", "--from", runtime.sdk, "--dest", root],
            check=True,
        )
        client = consumer_path(source.name)
        copy_sources(source, root / client)
        copy_sources(ROOT / "packages/echo", root / "packages/echo")
        members = sorted(
            file.parent.relative_to(root).as_posix()
            for file in root.rglob("package.blood")
        )
        (root / "workspace.blood").write_text(
            "Workspace { members: " + json.dumps(members) + " }\n"
        )
        subprocess.run(["blood", "test", "--release", client], cwd=root, check=True)
        subprocess.run(["blood", "lint", client], cwd=root, check=True)


def world_ready() -> list[dict]:
    return [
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
    ]


def health() -> list[dict]:
    return [
        {"type": "state_eq", "field": "in_world", "value": True},
        {"type": "state_eq", "field": "trap_count", "value": 0},
        {"type": "state_eq", "field": "quarantined_count", "value": 0},
    ]


def text_node(label: str) -> dict:
    return {"type": "tree_has", "role": "Text", "nonzero_bounds": True, "label": label}


def with_tides(scenario: dict) -> None:
    replace_label(scenario, "voyage:", "voyage:channel  /  3 contributions")
    replace_label(
        scenario, "Echo  /", "Echo  /  Extension explorer    7 paths    0 issues"
    )
    scenario["assertions"].append(
        text_node("tides:call / voyage:channel#jetty / voyage:channel")
    )


def without_bell(scenario: dict) -> None:
    replace_label(scenario, "access:pulse /", "access:pulse / missing bells:ready")
    replace_label(scenario, "minecraft:", "minecraft:redstone_lamp  /  6 contributions")
    replace_label(
        scenario, "Echo  /", "Echo  /  Extension explorer    5 paths    1 issue"
    )


def checked_index(data: bytes) -> bytes:
    if len(data) > 64 * 1024:
        raise ValueError(f"Index exceeds 64 KiB ({len(data)} bytes)")
    return data


def with_sources(index: dict, sources: list[str]) -> bytes:
    text = json.dumps(
        {**index, "sources": sources}, ensure_ascii=False, separators=(",", ":")
    )
    return checked_index(text.encode("utf-8"))


def reload_indexes(index: dict) -> dict[str, bytes]:
    files = {"invalid.json": b"["}
    original = index["sources"]
    for name, sources in [
        ("broken", [*original, "inspector:invalid.json"]),
        ("incomplete", [s for s in original if s != "voyage:channel.json"]),
        ("quiet", [s for s in original if s != "bells:cue.json"]),
    ]:
        files[f"{name}.json"] = with_sources(index, sources)
    return files


def reload_steps(scenario: dict) -> None:
    """Compare every visible branch before and after each change in one world."""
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


@dataclass(frozen=True)
class Binding:
    """The requested hook and grants, independent of the built artifact."""

    name: str
    base: tuple[str, ...]
    entry: str | None = None
    extra: tuple[str, ...] = ()

    @property
    def grants(self) -> dict[str, set[str]]:
        return {self.name: {*self.base, *self.extra}}

    def stage(self, mods: Path, *, include_assets: bool = True) -> Path:
        copy_sources(ROOT / "packages/echo", mods / "echo")
        source = consumer_path(self.name)
        client = copy_sources(
            ROOT / source, mods / self.name, include_assets=include_assets
        )
        if self.entry is None:
            return client

        package = client / "package.blood"
        manifest = client / "marrow.blood"
        sources = package.read_text(encoding="utf-8")
        text = manifest.read_text(encoding="utf-8")
        # Match the workspace path in unloaded, not a suffix in an unrelated field.
        (unloaded,) = re.findall(r"(?m)^[ \t]*unloaded:\s*\[[^]]*\]", sources)
        (caps,) = re.findall(r"(?m)^[ \t]*caps:\s*\[[^]]*\]", text)
        selected = f'"{source.as_posix()}/{self.entry}.blood"'
        session = f'"{source.as_posix()}/session_entry.blood"'
        declared = [cap.strip() for cap in caps.split("[", 1)[1][:-1].split(",")]
        if (
            unloaded.count(selected) != 1
            or session in unloaded
            or not (client / f"{self.entry}.blood").is_file()
            or not (client / "session_entry.blood").is_file()
            or sorted(declared) != sorted(f".{cap}" for cap in self.base)
        ):
            raise ValueError(f"Unexpected {self.name} binding for {self.entry}")
        updated = unloaded.replace(selected, session)
        package.write_text(sources.replace(unloaded, updated), encoding="utf-8")
        grants = caps[:-1] + "".join(f", .{cap}" for cap in self.extra) + "]"
        manifest.write_text(text.replace(caps, grants), encoding="utf-8")
        return client


INSPECTOR = Binding("inspector", ("Hud", "Assets"))
# Optional bindings never enter the default matrix.
OPTIONAL_CASES = {
    "wayfinder": Binding("wayfinder", ("Hud", "Assets", "WorldRead")),
    "settings": Binding("inspector", INSPECTOR.base, "settings_entry", ("Save",)),
}


def case_binding(case: str) -> Binding:
    if case in CASES:
        return INSPECTOR
    if case not in OPTIONAL_CASES:
        raise ValueError(f"Unknown verification case: {case}")
    return OPTIONAL_CASES[case]


def stage_content(work: Path, case: str, indexer: Path, client: Path) -> None:
    owner = client.name
    assets = client / "assets"
    content = work / "content"
    if case == "wayfinder":
        # Only the external waypoint and its two publishers. No guide or inspector.
        copy_sources(ROOT / "examples/content/voyage", content / "voyage")
        for publisher in ("pilots", "ferries"):
            copy_sources(ROOT / "tests/addons" / publisher, content / publisher)
        subjects = work / "subjects.json"
        subjects.write_bytes(b"[]")
        (assets / owner).mkdir(parents=True)
    else:
        copy_sources(ROOT / "examples/content", content)
        subjects = ROOT / "examples/subjects.json"
    index_file = work / "index.json"
    command = [indexer, subjects, content, index_file]
    if case in ("reordered", "missing", "restored"):
        guide = content / "harbor/lesson.json"
        entries = json.loads(guide.read_text())
        guide.write_text(json.dumps(entries[::-1]))
    if case in ("missing", "restored"):
        bell = content / "bells/cue.json"
        bell.unlink()
        if case == "restored":
            # Observe the gap before restoring, then refresh the same index.
            subprocess.run(command, check=True)
            if "bells:cue.json" in json.loads(index_file.read_bytes())["sources"]:
                raise RuntimeError("The removed cue survived reindexing")
            shutil.copyfile(ROOT / "examples/content/bells/cue.json", bell)
    if case == "extended":
        # Only the add-on folder changes. The consumer knows neither cue's ID.
        copy_sources(ROOT / "tests/addons/tides", content / "tides")
    if case == "mismatch":
        pulse = content / "access/pulse.json"
        data = json.loads(pulse.read_text())
        data[0]["target"]["version"] = 2
        pulse.write_text(json.dumps(data))

    subprocess.run(command, check=True)
    stage_indexes(content, assets, owner, index_file.read_bytes(), case=case)


def wayfinder_scenario(mc: str) -> dict:
    steps = world_ready()

    def observe(action: dict, shot: str, *labels: str) -> None:
        steps.extend([action, {"type": "wait", "frames": 45}, {"type": "tree"}])
        steps.extend(text_node(label) for label in labels)
        steps.append(
            {
                "type": "screenshot",
                "stage": "final",
                "save": f"{shot}.png",
                "non_blank": True,
            }
        )

    def dock(value: str, *labels: str) -> None:
        observe(
            {"type": "config", "key": "wayfinder.placement", "value": value},
            value,
            *labels,
        )

    # Only the driver can move the player. Exercise both horizontal axes.
    observe(
        {"type": "cmd", "text": "/tp @p 0.5 80 0.5"},
        "approach",
        "East Pier",
        "Head east",
    )
    dock("right", "East Pier", "Head east")
    observe(
        {"type": "cmd", "text": "/tp @p 24.5 80 12.5"},
        "north",
        "East Pier",
        "Head north",
    )
    observe(
        {"type": "cmd", "text": "/tp @p 24.5 80 0.5"}, "arrival", "East Pier", "Arrived"
    )
    dock("above_bar", "East Pier", "Arrived")
    for marker, shot, labels in [
        (
            "ferries:closed",
            "rejected",
            ["East Pier", "Arrived", "Radius must be 1-128", "Previous marker kept"],
        ),
        ("ferries:west", "alternate", ["West Landing", "Head west"]),
    ]:
        observe(
            {"type": "config", "key": "wayfinder.marker", "value": marker},
            shot,
            *labels,
        )
    observe(
        {"type": "cmd", "text": "/tp @p -23.5 80 0.5"},
        "landed",
        "West Landing",
        "Arrived",
    )
    dock("hidden")
    dock("left", "West Landing", "Arrived")
    return {
        "version": 1,
        "id": "echo_wayfinder",
        "mc_versions": [mc],
        "timeout_ms": 90000,
        "world": {"name": "wayfinder", "preset": "superflat"},
        "steps": steps,
        "assertions": health(),
    }


def settings_scenario(base: dict) -> dict:
    """A real second process must pick up the saved catalog without another edit."""
    expanded = deepcopy(base)
    with_tides(expanded)

    def observe(steps, expected, status, shot):
        steps.extend([{"type": "wait", "frames": 25}, {"type": "tree"}])
        steps.extend(expected["assertions"])
        steps.append(text_node(status))
        steps.append(
            {
                "type": "screenshot",
                "stage": "final",
                "save": f"{shot}.png",
                "non_blank": True,
            }
        )

    steps = world_ready()
    observe(steps, base, "Active: catalog  /  Row height: 13", "initial")
    for height, startup, status, shot in [
        ("17", "absent", "Not applied: cannot read inspector:absent.json", "unknown"),
        ("99", "tides", "Not applied: Use a row height from 11 to 18", "range"),
        (
            "17",
            "tides",
            "Active: catalog  /  Row height: 17  /  Next launch: tides",
            "pending",
        ),
    ]:
        request = json.dumps({"row_height": height, "startup": startup})
        steps.append({"type": "config", "key": "inspector.edit", "value": request})
        observe(steps, base, status, shot)
    replay = world_ready()
    observe(replay, expanded, "Active: tides  /  Row height: 17", "restarted")
    return {
        **base,
        "id": "echo_settings",
        "steps": steps,
        "assertions": health(),
        "relaunch": {"reuse_game_dir": True},
        "reload_steps": replay,
    }


def scenario_for(case: str, mc: str) -> dict:
    if case == "wayfinder":
        return wayfinder_scenario(mc)
    scenario = json.loads((ROOT / "tests/harbor.json").read_text())
    scenario["mc_versions"] = [mc]
    if case == "settings":
        return settings_scenario(scenario)
    if case == "missing":
        without_bell(scenario)
    elif case == "extended":
        with_tides(scenario)
    elif case == "reload":
        reload_steps(scenario)
    elif case == "mismatch":
        replace_label(
            scenario, "minecraft:", "minecraft:redstone_lamp  /  7 contributions"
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
            scenario, "Echo  /", "Echo  /  Extension explorer    6 paths    1 issue"
        )

    return scenario


def indexed_source(root: Path, name: str, owner: str) -> tuple[Path, Path]:
    """Map one canonical publisher:path to a regular, unlinked source."""
    publisher, sep, path = name.partition(":")
    parts = (publisher, *path.split("/"))
    if (
        not sep
        or ":" in path
        or "/" in publisher
        or "\\" in name
        or any(part in ("", ".", "..") for part in parts)
    ):
        raise ValueError(f"Invalid source {name}")
    if Path(publisher) == Path(owner):
        raise ValueError(f"Source {name} conflicts with {owner} assets")
    source = root
    for part in parts:
        source /= part
        if is_link(source):
            raise ValueError(f"Cannot stage a linked source: {name}")
    if not source.is_file():
        raise FileNotFoundError(source)
    return Path(*parts), source


def stage_indexes(
    content: Path,
    assets: Path,
    owner: str,
    catalog: bytes,
    *,
    lessons: bytes | None = None,
    case: str = "baseline",
) -> int:
    """Keep the publisher's bytes unless the scenario deliberately changes sources."""
    index = json.loads(checked_index(catalog))
    sources = index["sources"]
    files = {"catalog.json": catalog}
    if lessons is not None:
        files["lessons.json"] = checked_index(lessons)
        sources = [*sources, *json.loads(lessons)["sources"]]
    if case == "reordered":
        files["catalog.json"] = with_sources(index, index["sources"][::-1])
    elif case == "reload":
        files.update(reload_indexes(index))
    if is_link(content):
        raise ValueError(f"Cannot stage linked content: {content}")
    if content.is_file():
        if sources != [f"{content.parent.name}:{content.name}"]:
            raise ValueError(f"Index does not match the selected file: {content}")
        content = content.parent.parent
    inputs = [(content, name) for name in sources]
    if case in ("settings", "reload"):
        addon = "tides:call.json"
        files["tides.json"] = with_sources(index, [*index["sources"], addon])
        inputs.append((ROOT / "tests/addons", addon))

    # Check the entire batch before staging any assets.
    for filename in files:
        path = assets / owner / filename
        if os.path.lexists(path):
            raise FileExistsError(path)

    copies = {}
    for root, name in inputs:
        relative, source = indexed_source(root, name, owner)
        destination = assets / relative
        if destination in copies or os.path.lexists(destination):
            raise ValueError(f"Source {name} conflicts with staged assets")
        copies[destination] = source
    for destination, source in copies.items():
        destination.parent.mkdir(parents=True, exist_ok=True)
        with source.open("rb") as src, destination.open("xb") as dest:
            shutil.copyfileobj(src, dest)
    for filename, data in files.items():
        with (assets / owner / filename).open("xb") as dest:
            dest.write(data)
    return len(copies)


def run_modes(parser: argparse.ArgumentParser) -> None:
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--pack-only",
        action="store_const",
        const="pack",
        dest="mode",
        help="build and inspect without launching",
    )
    modes.add_argument(
        "--prepare",
        action="store_const",
        const="prepare",
        dest="mode",
        help="also write and validate each scenario without launching",
    )
    parser.set_defaults(mode="live")


def prepare(runtime: Runtime, work: Path, scenario: dict) -> Path:
    """The standalone e2e validator only inspects the first launch."""
    path = work / "scenario.json"
    documents = {path: scenario}
    if "relaunch" in scenario:
        replay = {
            k: v for k, v in scenario.items() if k not in ("relaunch", "reload_steps")
        }
        replay["steps"] = scenario["reload_steps"]
        documents[work / "scenario-reload.json"] = replay
    for dest, document in documents.items():
        dest.write_text(
            json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        subprocess.run(
            [runtime.cli, "e2e", "--scenario", dest, "--validate"],
            cwd=runtime.sdk,
            check=True,
        )
    return path


def verify(
    runtime: Runtime,
    work: Path,
    case: str,
    mode: str,
    indexer: Path,
    checked: set[Binding],
) -> None:
    binding = case_binding(case)
    print(f"{case}: {work}", flush=True)
    work.mkdir(parents=True, exist_ok=False)
    client = binding.stage(work / "mods")
    if binding not in checked:
        check_consumer(runtime, client)
        checked.add(binding)
    stage_content(work, case, indexer, client)
    expected_assets = {
        "missing": 7,
        "extended": 9,
        "reload": 14,
        "settings": 10,
        "wayfinder": 4,
    }.get(case, 8)

    pack = fuse(
        runtime,
        work,
        "wayfinder" if case == "wayfinder" else "harbor",
        expected_assets,
        grants=binding.grants,
    )
    if mode != "pack":
        path = prepare(runtime, work, scenario_for(case, runtime.mc))
        if mode == "live":
            drive(runtime, work, pack, path)


def fuse(
    runtime: Runtime,
    work: Path,
    name: str,
    expected_assets: int,
    *,
    grants: dict[str, set[str]],
    tables: dict[str, int] | None = None,
) -> Path:
    pack = work / f"{name}.clot"
    lock = work / "marrow.lock.json"
    if lock.exists() or pack.exists():
        raise FileExistsError(f"Refusing to replace a pinned build in {work}")
    subprocess.run(
        [
            runtime.cli,
            "fuse",
            "--compile",
            work / "mods",
            "--sdk",
            runtime.sdk,
            "--mc",
            runtime.mc,
            "--no-vessel-patches",
            "-o",
            pack,
        ],
        cwd=work,
        check=True,
    )
    metadata = runtime.inspect(pack)
    # Only an explicitly tested consumer can bring its fixture pin into a new pack.
    fixtures = {k: v for k, v in POLICY["test_mods"].items() if k in grants}
    pins = runtime.lock(pack, metadata, mod_versions=POLICY["mods"] | fixtures)
    check_contents(pack, metadata, expected_assets, grants, tables)
    write_lock(lock, pins)
    return pack


def check_contents(
    pack: Path,
    metadata: dict,
    expected_assets: int,
    grants: dict[str, set[str]],
    tables: dict[str, int] | None = None,
) -> None:
    expected_mods = {
        p.parent.name for p in (pack.parent / "mods").glob("*/marrow.blood")
    }
    if (
        metadata["mod_count"] != len(expected_mods)
        or {mod["id"] for mod in metadata["mods"]} != expected_mods
        or metadata["assets"] != expected_assets
    ):
        raise RuntimeError(f"Unexpected contents in {pack}")
    for table, count in (tables or {}).items():
        if metadata.get(table) != count:
            raise RuntimeError(
                f"Missing or unexpected {table} entries: expected {count}, found {metadata.get(table)}"
            )
    # Only the consuming mod may register hooks or request capabilities.
    for mod in metadata["mods"]:
        mod_id = mod["id"]
        caps = {
            item.strip().removeprefix(".")
            for item in mod["caps"].strip("[]").split(",")
            if item
        }
        if caps != grants.get(mod_id, set()) or (
            mod_id not in grants and mod["hooks_mask"]
        ):
            raise RuntimeError(
                f"Unexpected grants in {mod_id}: {mod['caps']}, {mod['hooks']}"
            )


def drive(
    runtime: Runtime,
    work: Path,
    pack: Path,
    scenario: Path,
    *,
    game_root: Path | None = None,
) -> None:
    if runtime.native is None:
        raise ValueError("Live verification requires a freshly built runtime")
    runtime.verify(pack)
    cli = runtime.cli
    driver = [
        cli,
        "mc-driver",
        "--require-runtime",
        "--agent-jar",
        runtime.sdk / "host/build/marrow-agent-core.jar",
        "--dll",
        runtime.native,
        "--mc",
        runtime.mc,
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
    env = {**os.environ, "HOSTTYPE": platform.machine(), "MARROW_SDK": str(runtime.sdk)}
    if game_root is not None:
        # Keep the disposable world just long enough to check server-side evidence.
        env["TMPDIR"] = str(game_root)
        driver.append("--keep-gamedir")
    subprocess.run(driver, cwd=runtime.sdk, env=env, check=True)


def fresh_output(path: Path) -> Path:
    # Reserve the whole run before staging any case, not just one case at a time.
    path.mkdir(parents=True, exist_ok=False)
    return path.resolve()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--case", choices=(*CASES, *OPTIONAL_CASES))
    selection.add_argument(
        "--include-wayfinder",
        action="store_true",
        help="also run the independent internal Wayfinder pack in this matrix",
    )
    run_modes(parser)
    parser.add_argument(
        "--out", type=Path, help="keep packs and results under a fresh directory"
    )
    with (
        arguments(parser) as (args, runtime),
        tempfile.TemporaryDirectory(prefix="echo-probe-") as tmp,
    ):
        out = fresh_output(args.out) if args.out else Path(tmp)
        cases = (args.case,) if args.case else CASES
        if args.include_wayfinder:
            cases += ("wayfinder",)

        indexer = Path(tmp) / "echo-index"
        subprocess.run(
            [
                "blood",
                "--db",
                Path(tmp) / "db",
                "build",
                "echo_index.main",
                "-o",
                indexer,
            ],
            cwd=ROOT,
            check=True,
        )
        checked: set[Binding] = set()
        for case in cases:
            verify(runtime, out / case, case, args.mode, indexer, checked)
        if not args.case:
            expected = (out / "baseline/index.json").read_bytes()
            for case in ("reordered", "restored", "mismatch"):
                if (out / case / "index.json").read_bytes() != expected:
                    raise RuntimeError(f"Unexpected index change for {case}")


if __name__ == "__main__":
    main()
