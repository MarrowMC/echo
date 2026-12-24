"""Compare native pack outputs. This does not exercise calls between live mods."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile


PROVIDER = Path(__file__).resolve().parents[1] / "tests/waypoint"


def build(cli: Path, root: Path, case: str) -> Path:
    output = root / case
    output.mkdir()
    subprocess.run(
        [
            cli,
            "fuse",
            "--compile",
            "waypoint",
            "--mc",
            "26.1.2",
            "--no-vessel-patches",
            "-o",
            output / "route.clot",
        ],
        cwd=root,
        check=True,
    )
    return output


def main() -> None:
    cli = Path(os.environ["MARROW_SDK"]).resolve() / "dist/marrow"
    with tempfile.TemporaryDirectory(prefix="echo-exports-") as directory:
        root = Path(directory)
        source = shutil.copytree(PROVIDER, root / "waypoint")
        manifest = source / "marrow.blood"
        original = manifest.read_text()
        manifest.write_text(original.replace('["waypoint.current"]', "[]"))
        baseline = build(cli, root, "baseline")
        manifest.write_text(original)
        exported = build(cli, root, "exported")
        manifest.write_text(
            original.replace("[.ClientTick]", "[.ClientTick, .Shutdown]")
        )
        control = build(cli, root, "control")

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
