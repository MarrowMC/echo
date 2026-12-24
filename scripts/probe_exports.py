"""Compare native pack outputs. This does not exercise calls between live mods."""

import argparse
from pathlib import Path
import tempfile

from verify_pack import copy_sources, fuse
from versions import ROOT, Runtime, arguments


def build(runtime: Runtime, root: Path, case: str, manifest: str) -> Path:
    output = root / case
    source = copy_sources(ROOT / "tests/waypoint", output / "mods/waypoint")
    (source / "marrow.blood").write_text(manifest)
    fuse(runtime, output, "route", 0, grants={"waypoint": set()})
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    with (
        arguments(parser) as (_, runtime),
        tempfile.TemporaryDirectory(prefix="echo-exports-") as directory,
    ):
        root = Path(directory)
        original = (ROOT / "tests/waypoint/marrow.blood").read_text()
        baseline = build(
            runtime, root, "baseline", original.replace('["waypoint.current"]', "[]")
        )
        exported = build(runtime, root, "exported", original)
        control = build(
            runtime,
            root,
            "control",
            original.replace("[.ClientTick]", "[.ClientTick, .Shutdown]"),
        )

        for name in ("marrow.lock", "generated_dispatch.blood", "route.clot"):
            before = (baseline / name).read_bytes()
            after = (exported / name).read_bytes()
            if after == (control / name).read_bytes():
                raise RuntimeError(
                    f"{name}: changing a hook had no effect; inconclusive"
                )
            if name == "marrow.lock" and before == after:
                raise RuntimeError("Manifest change was not recorded; inconclusive")
            result = "changed" if before != after else "identical"
            print(f"{name}: export {result}, hook changed")


if __name__ == "__main__":
    main()
