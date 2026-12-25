"""Release policy for Echo verification builds. Never installs or updates a world."""

import argparse
from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def unique_fields(pairs: list[tuple]) -> dict:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate lock or policy field")
    return fields


def read_json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return data


POLICY = read_json(ROOT / "versions.json")
RELEASE = re.compile(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}")


def runtime_channel(override: str | None = None) -> str:
    value = os.environ.get("MARROW_CHANNEL", "stable") if override is None else override
    if value not in ("stable", "nightly"):
        raise ValueError(f"Unknown Marrow channel: {value!r}")
    return value


def target_for(track: str) -> dict:
    if track not in ("latest", "lts"):
        raise ValueError(f"Unknown Minecraft track: {track!r}")
    target = POLICY[track]
    if not target:
        raise ValueError(
            "No Minecraft LTS is designated. Keep existing instances pinned."
        )
    return target


def saved_target(pack: Path, track: str, channel: str) -> dict:
    """A saved track name describes the original choice, not today's release."""
    locked = read_json(pack.with_name("marrow.lock.json"))
    if locked.get("channel") != channel or locked.get("track") != track:
        raise ValueError("Instance pin mismatch: use the original channel and track")
    if type(locked.get("schema")) is not int or locked["schema"] != 1:
        raise ValueError("Unsupported instance pin schema")
    locked_versions(locked)
    fields = POLICY["latest"]
    for key, example in fields.items():
        if type(locked.get(key)) is not type(example) or not locked[key]:
            raise ValueError(f"Invalid instance pin: {key}")
    return {key: locked[key] for key in fields}


def check_sdk(version: str) -> None:
    """Preflight Echo's caret requirement before building a host. Marrow still solves each mod."""
    requirement = POLICY["sdk"]
    minimum = requirement.removeprefix("^")
    if not requirement.startswith("^") or not RELEASE.fullmatch(minimum):
        raise ValueError(
            f"Expected a complete SDK caret requirement, found {requirement!r}"
        )
    floor = tuple(map(int, minimum.split(".")))
    actual = tuple(map(int, version.split(".")))
    # A caret fixes the prefix through the first non-zero component.
    prefix = 1 if floor[0] else 2 if floor[1] else 3
    if actual < floor or actual[:prefix] != floor[:prefix]:
        raise ValueError(f"Marrow {version} does not satisfy SDK {requirement}")


def select(
    track: str, channel: str, marrow: str, revision: str, *, saved: dict | None = None
) -> dict:
    """A channel chooses a build, never a different Minecraft release."""
    channel = runtime_channel(channel)
    target = target_for(track) if saved is None else saved
    if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("Expected an exact Marrow source revision")
    if not isinstance(marrow, str) or not RELEASE.fullmatch(marrow):
        raise ValueError(f"Expected an exact Marrow release version, found {marrow!r}")
    if saved is None:
        check_sdk(marrow)
    if channel == "nightly" and saved is None:
        target = {**target, "blood": POLICY["nightly_blood"]}
    else:
        if marrow != target["marrow"]:
            raise ValueError(f"Expected Marrow {target['marrow']}, found {marrow}")
        if revision != target["revision"]:
            raise ValueError(
                "Marrow revision does not match the pin. Use the original source checkout."
            )
    return {
        **target,
        "track": track,
        "channel": channel,
        "marrow": marrow,
        "revision": revision,
    }


def instance_lock(
    pin: dict, info: dict, sources: str, *, mod_versions: dict | None = None
) -> dict:
    """Bind the inspected .clot and the solver's per-mod source digests together."""
    expected = {
        "mc": pin["mc"],
        "marrow_version": pin["marrow"],
        "sdk_schema_hash": pin["sdk_schema_hash"],
        "bmod_abi": pin["bmod_abi"],
        "digest_ok": True,
    }
    for key, value in expected.items():
        if type(info.get(key)) is not type(value) or info[key] != value:
            raise ValueError(f"{key}: expected {value}, found {info.get(key)}")
    if not isinstance(info.get("blake3"), str) or not re.fullmatch(
        "[0-9a-f]{64}", info["blake3"]
    ):
        raise ValueError("Missing pack digest")
    if mod_versions is None:
        mod_versions = POLICY["mods"]
    mods = []
    hashes = source_hashes(sources)
    for mod in sorted(info["mods"], key=lambda m: m["id"]):
        name, version = mod["id"], mod["version"]
        if name not in mod_versions or version != mod_versions[name]:
            raise ValueError(f"Unexpected mod pin: {name}@{version}")
        digest = hashes.pop((name, version), None)
        if not digest:
            raise ValueError(f"marrow.lock missing {name}@{version}")
        # Local source packs have no registry downloads or remote mirrors.
        mods.append({"id": name, "version": version, "blake3": digest, "layers": []})
    if hashes or not mods or len(mods) != info["mod_count"]:
        raise ValueError("marrow.lock disagrees with the compiled mod set")
    required = info.get("required_pack_hash")
    if not isinstance(required, str) or not re.fullmatch("0x[0-9a-f]{16}", required):
        raise ValueError("Missing required_pack_hash")
    return {
        "schema": 1,
        **pin,
        "clot_blake3": info["blake3"],
        "required_pack_hash": required,
        "mods": mods,
    }


def source_hashes(text: str) -> dict:
    """Read only the three scalar fields of each generated LockedMod."""
    hashes = {}
    for block in re.findall(r"LockedMod\s*\{([^{}]*)\}", text):
        pairs = re.findall(
            r'^\s*(id|version|blake3_hex):\s*"([^"\n]+)"', block, re.MULTILINE
        )
        if len(pairs) != 3:
            raise ValueError(
                "Expected exactly one ID, version and digest per mod in marrow.lock"
            )
        fields = dict(pairs)
        key = fields.get("id"), fields.get("version")
        digest = fields.get("blake3_hex", "")
        if not all(key) or key in hashes or not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError("Invalid or duplicate mod in marrow.lock")
        hashes[key] = digest
    return hashes


def locked_versions(locked: dict) -> dict[str, str]:
    rows = locked.get("mods")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Invalid mod pins: expected a nonempty list")
    result = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Invalid mod pin: expected an object")
        name, version = row.get("id"), row.get("version")
        if (
            not isinstance(name, str)
            or not name
            or name in result
            or not isinstance(version, str)
            or not RELEASE.fullmatch(version)
        ):
            raise ValueError("Invalid mod pin: expected a unique ID and exact release")
        result[name] = version
    return result


def write_lock(path: Path, pins: dict) -> None:
    # Never replace a lock, even when two builders race for a fresh folder.
    with path.open("x", encoding="utf-8") as file:
        file.write(json.dumps(pins, indent=2, sort_keys=True) + "\n")


def verify_lock(path: Path, expected: dict) -> None:
    # Python equality treats True and 1 as equal. Compare canonical JSON types.
    if json.dumps(read_json(path), sort_keys=True) != json.dumps(
        expected, sort_keys=True
    ):
        raise ValueError(
            f"Instance pin mismatch: {path}. Keep this instance and build in a new directory."
        )


def check_world(world: Path, pins: dict) -> None:
    """Compare the existing host-owned lock. Never create, migrate or repair a world."""
    path = world / ".marrow/pack.lock.json"
    try:
        saved = read_json(path)
    except (OSError, ValueError) as error:
        raise ValueError(f"Cannot verify world lock {path}") from error
    expected = {"schema": 1, "marrow_version": pins["marrow"]}
    for name in (
        "mc",
        "mc_code",
        "world_data_version",
        "host_abi",
        "bmod_abi",
        "required_pack_hash",
    ):
        expected[name] = pins[name]
    for name, value in expected.items():
        if type(saved.get(name)) is not type(value) or saved[name] != value:
            raise ValueError(
                f"World pin mismatch: {name}. Use the original instance; no changes made."
            )


def output(*args, cwd: Path) -> str:
    return subprocess.check_output(args, cwd=cwd, text=True).strip()


@dataclass(frozen=True)
class Runtime:
    """Toolchain identity for one local source build, resolved once before staging."""

    sdk: Path
    pins: dict
    cli: Path
    native: Path | None = None

    @property
    def mc(self) -> str:
        return self.pins["mc"]

    def inspect(self, pack: Path) -> dict:
        return json.loads(
            output(self.cli, "inspect", pack.resolve(), "--json", cwd=self.sdk)
        )

    def lock(self, pack: Path, info: dict, *, mod_versions: dict | None = None) -> dict:
        if clean_revision(self.sdk) != self.pins["revision"]:
            raise ValueError("SDK changed while building the pack")
        sources = pack.with_name("marrow.lock").read_text(encoding="utf-8")
        return instance_lock(self.pins, info, sources, mod_versions=mod_versions)

    def verify(self, pack: Path, world: Path | None = None) -> None:
        path = pack.with_name("marrow.lock.json")
        # Revalidation is relative to the saved instance, not new mod defaults.
        locked = read_json(path)
        versions = locked_versions(locked)
        expected = self.lock(pack, self.inspect(pack), mod_versions=versions)
        verify_lock(path, expected)
        if world is not None:
            check_world(world, expected)


def clean_revision(sdk: Path) -> str:
    if not (sdk / ".git").exists():
        raise ValueError("MARROW_SDK must point to a Marrow source checkout")
    revision = output("git", "rev-parse", "HEAD", cwd=sdk)
    if output(
        "git",
        "status",
        "--porcelain",
        "--",
        "cli",
        "packages",
        "host/src",
        "workspace.blood",
        cwd=sdk,
    ):
        raise ValueError("Use a clean SDK revision for a reproducible build")
    return revision


def sdk_fingerprint(sdk: Path) -> str:
    # Read the same generated constant Marrow publishes in release.json.
    source = (sdk / "packages/sdk/opcodes_gen.blood").read_text(encoding="utf-8")
    hashes = re.findall(
        r"^pub const SDK_SCHEMA_HASH: u64 = (0x[0-9a-fA-F]{16})u64$",
        source,
        re.MULTILINE,
    )
    if len(hashes) != 1:
        raise ValueError("Missing or ambiguous generated SDK schema hash")
    return hashes[0].lower()


def checkout_runtime(sdk: Path, dest: Path, revision: str) -> None:
    """Only tracked files from the selected commit can supply live artifacts."""
    subprocess.run(
        ["git", "clone", "--quiet", "--local", "--shared", "--no-checkout", sdk, dest],
        check=True,
    )
    subprocess.run(
        ["git", "switch", "--quiet", "--detach", revision], cwd=dest, check=True
    )


def build_host(sdk: Path, db: Path) -> Path:
    """The driver otherwise searches dist and host/build left by earlier checkouts."""
    if not os.environ.get("MARROW_MC264_CP"):
        raise ValueError(
            "Live verification requires MARROW_MC264_CP for the typed host adapter"
        )
    lib = {"win32": "marrow.dll", "darwin": "libmarrow.dylib"}.get(
        sys.platform, "libmarrow.so"
    )
    native = sdk / "dist" / lib
    native.parent.mkdir(exist_ok=True)
    subprocess.run(
        ["blood", "--db", db, "build", "runtime", "--cdylib", "--opt=2", "-o", native],
        cwd=sdk,
        check=True,
    )
    env = {**os.environ, "MARROW_SDK": str(sdk), "MARROW_BLOOD": shutil.which("blood")}
    subprocess.run(["bash", "host/src/build-core.sh"], cwd=sdk, env=env, check=True)
    return native


@contextmanager
def cli_database(
    private: Path, sdk: Path, revision: str, compiler: dict, incremental: bool
):
    """Keep the compiler's input checks and build a new executable on every run."""
    if not incremental:
        yield private
        return
    identity = [
        str(sdk.resolve()),
        revision,
        compiler,
        sys.platform,
        platform.machine(),
    ]
    key = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    folder = ROOT / ".blood" / "verification" / key
    folder.mkdir(parents=True, exist_ok=True)
    # Blood supersedes the first build when two processes own the same store.
    # A busy or abandoned claim must never block an independent verification.
    claim = folder / "building"
    try:
        claim.mkdir()
    except FileExistsError:
        yield private
        return
    try:
        yield folder / "db"
    finally:
        claim.rmdir()


@contextmanager
def load_runtime(
    sdk: Path,
    track: str,
    channel: str,
    *,
    pack: Path | None = None,
    live: bool = False,
    incremental: bool = False,
):
    if live and incremental:
        raise ValueError("Use a fresh build for live runs; omit --incremental")
    saved = saved_target(pack, track, channel) if pack is not None else None
    target = saved if saved is not None else target_for(track)
    revision = clean_revision(sdk)
    # Reject the wrong source before executing any of its code.
    pins = select(track, channel, target["marrow"], revision, saved=saved)
    compiler = json.loads(output("blood", "--version", "--json", cwd=ROOT))
    blood = compiler["version"]
    if blood != pins["blood"]:
        raise ValueError(f"Expected Blood {pins['blood']}, found {blood}")
    with tempfile.TemporaryDirectory(prefix="echo-cli-") as temp:
        if live:
            clean = Path(temp) / "source"
            checkout_runtime(sdk, clean, revision)
            sdk = clean
        # dist/marrow may still contain a nightly build after a checkout.
        cli = Path(temp) / ("marrow.exe" if os.name == "nt" else "marrow")
        with cli_database(
            Path(temp) / "db", sdk, revision, compiler, incremental
        ) as db:
            subprocess.run(
                ["blood", "--db", db, "build", "cli.main", "--opt=2", "-o", cli],
                cwd=sdk,
                check=True,
            )
        if clean_revision(sdk) != revision:
            raise ValueError("SDK changed while compiling the CLI")
        version = output(cli, "--version", cwd=sdk).removeprefix("marrow ")
        pins = select(track, channel, version, revision, saved=saved)
        if channel == "nightly" and saved is None:
            pins["sdk_schema_hash"] = sdk_fingerprint(sdk)
        native = build_host(sdk, Path(temp) / "db") if live else None
        yield Runtime(sdk, pins, cli, native)


@contextmanager
def arguments(parser: argparse.ArgumentParser):
    parser.add_argument(
        "--channel",
        choices=("stable", "nightly"),
        help="defaults to MARROW_CHANNEL or stable",
    )
    parser.add_argument(
        "--track",
        choices=("latest", "lts"),
        default="latest",
        help="Minecraft support track; LTS is fixes only",
    )
    parser.add_argument(
        "--incremental",
        action="store_true",
        help="reuse Blood compiler data for local CLI builds (not live runs)",
    )
    args = parser.parse_args()
    if not os.environ.get("MARROW_SDK"):
        parser.error("set MARROW_SDK to a clean Marrow source checkout")
    out = getattr(args, "out", None)
    if out is not None and (out.exists() or out.is_symlink()):
        parser.error(f"Output already exists: {out}. Choose a fresh directory.")
    try:
        sdk = Path(os.environ["MARROW_SDK"]).resolve()
        with load_runtime(
            sdk,
            args.track,
            runtime_channel(args.channel),
            pack=getattr(args, "pack", None),
            live=getattr(args, "mode", None) == "live",
            incremental=args.incremental,
        ) as runtime:
            yield args, runtime
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Recheck a local Echo pack against its original pins without modifying it."
    )
    parser.add_argument("pack", type=Path)
    parser.add_argument(
        "--world",
        type=Path,
        help="compare an existing world lock without launching or changing it",
    )
    with arguments(parser) as (args, runtime):
        runtime.verify(args.pack, args.world)
        print(
            f"Verified {args.pack.name}: Minecraft {runtime.mc}, Marrow {runtime.pins['marrow']} ({runtime.pins['channel']})"
        )
