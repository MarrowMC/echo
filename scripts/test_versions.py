"""Offline release checks. No Minecraft installation or network required."""

from contextlib import redirect_stderr
from io import StringIO
import json
import os
from pathlib import Path
import re
import runpy
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import verify_guide
import verify_pack
import versions


ROOT = Path(__file__).resolve().parents[1]
POLICY = json.loads((ROOT / "versions.json").read_text())


def next_patch(version: str) -> str:
    """Keep the incompatible fixture distinct when a real release catches up."""
    prefix, patch_number = version.rsplit(".", 1)
    return f"{prefix}.{int(patch_number) + 1}"


class SourceChecks(unittest.TestCase):
    def test_every_manifest_has_one_version_pin(self):
        seen = []
        manifests = [
            p
            for folder in ("packages", "examples", "tests")
            for p in (ROOT / folder).rglob("marrow.blood")
        ]
        for path in manifests:
            with self.subTest(path=path.relative_to(ROOT)):
                fields = dict(
                    re.findall(
                        r"^\s*(id|version|sdk|mc):\s*(.*)$",
                        path.read_text(),
                        re.MULTILINE,
                    )
                )
                name = json.loads(fields["id"])
                group = "test_mods" if path.is_relative_to(ROOT / "tests") else "mods"
                self.assertEqual(json.loads(fields["version"]), POLICY[group][name])
                self.assertEqual(json.loads(fields["sdk"]), POLICY["sdk"])
                self.assertEqual(json.loads(fields["mc"]), [POLICY["latest"]["mc"]])
                seen.append(name)
        self.assertCountEqual(seen, [*POLICY["mods"], *POLICY["test_mods"]])
        self.assertTrue(POLICY["mods"].keys().isdisjoint(POLICY["test_mods"]))

    def test_one_guide_selects_only_the_requested_host_permissions(self):
        self.assertEqual(
            sorted(p.parent.name for p in (ROOT / "packages").rglob("package.blood")),
            ["echo"],
        )
        source = ROOT / "examples/fieldguide"
        inputs = {
            path.name: path.read_bytes()
            for path in source.glob("*.blood")
            if path.name not in ("package.blood", "marrow.blood")
        }
        for save, inspect, entry in [
            (False, False, "session_entry"),
            (True, False, "world_entry"),
            (False, True, "inspection_entry"),
            (True, True, "inspect_saved_entry"),
        ]:
            with self.subTest(entry=entry), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                binding = verify_guide.guide_binding(save, inspect=inspect)
                mod = binding.stage(root)
                expected = {"Assets", "Hud", "Input"}
                if inspect:
                    expected.add("WorldRead")
                if save:
                    expected.add("Save")
                self.assertEqual(binding.grants, {"fieldguide": expected})
                self.assertCountEqual(
                    [p.name for p in root.iterdir()], ["echo", "fieldguide"]
                )
                manifest = (mod / "marrow.blood").read_text()
                self.assertIn('deps: ["echo"]', manifest)
                self.assertNotIn(".WorldWrite", manifest)
                self.assertEqual(".WorldRead" in manifest, inspect)
                self.assertEqual(".Save" in manifest, save)
                package = (mod / "package.blood").read_text()
                active = [
                    p for p in mod.glob("*_entry.blood") if f'/{p.name}"' not in package
                ]
                self.assertEqual(active, [mod / f"{entry}.blood"])
                hook = active[0].read_text()
                self.assertEqual("marrow.WorldRead" in hook, inspect)
                self.assertEqual("marrow.Save" in hook, save)
                for name, data in inputs.items():
                    self.assertEqual((mod / name).read_bytes(), data, name)

    def test_staging_does_not_copy_inputs_into_themselves(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "mod"
            source.mkdir()
            (source / "lib.blood").touch()
            with self.assertRaisesRegex(ValueError, "inside"):
                verify_pack.copy_sources(source, source / "out/mods/mod")
            self.assertFalse((source / "out").exists())
            sibling = verify_pack.copy_sources(source, Path(temp) / "mod-test")
            self.assertTrue((sibling / "lib.blood").exists())

    def test_existing_output_is_rejected_before_first_harbor_case(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "reload").mkdir()
            with self.assertRaises(FileExistsError):
                verify_pack.fresh_output(root)
            self.assertEqual(list(root.iterdir()), [root / "reload"])
            out = verify_pack.fresh_output(root / "other")
            self.assertTrue(out.is_dir())
            with self.assertRaises(FileExistsError):
                verify_pack.fresh_output(out)

    def test_channel_does_not_invent_an_lts_or_change_the_stable_pin(self):
        stable = POLICY["latest"]
        head = "a" * 40
        with (
            patch.dict(versions.POLICY, lts=None),
            self.assertRaisesRegex(ValueError, "LTS"),
        ):
            versions.select("lts", "stable", stable["marrow"], stable["revision"])
        older = {**stable, "mc": "25.1", "revision": "b" * 40}
        with patch.dict(versions.POLICY, lts=older):
            pin = versions.select("lts", "stable", older["marrow"], older["revision"])
            self.assertEqual(pin["mc"], older["mc"])
            self.assertEqual(versions.target_for("latest"), stable)
        with self.assertRaisesRegex(ValueError, "revision"):
            versions.select("latest", "stable", stable["marrow"], head)
        with self.assertRaisesRegex(ValueError, "Marrow"):
            versions.select(
                "latest", "stable", next_patch(stable["marrow"]), stable["revision"]
            )
        nightly = versions.select("latest", "nightly", stable["marrow"], head)
        self.assertEqual(nightly["revision"], head)
        self.assertEqual(nightly["mc"], stable["mc"])
        self.assertEqual(nightly["blood"], POLICY["nightly_blood"])
        self.assertNotEqual(nightly["channel"], "stable")
        with self.assertRaisesRegex(ValueError, "revision"):
            versions.select("latest", "nightly", stable["marrow"], "main")
        regular = versions.select(
            "latest", "stable", stable["marrow"], stable["revision"]
        )
        self.assertEqual(regular, {**stable, "track": "latest", "channel": "stable"})

    def test_nightly_respects_the_sdk_range_before_building_the_host(self):
        with patch.dict(versions.POLICY, sdk="^0.3.2"):
            for version in ("0.3.1", "0.4.0", "1.0.0", "0.03.2", "latest"):
                with self.subTest(version=version), self.assertRaises(ValueError):
                    versions.select("latest", "nightly", version, "a" * 40)
            for version in ("0.3.2", "0.3.10"):
                pin = versions.select("latest", "nightly", version, "a" * 40)
                self.assertEqual(pin["marrow"], version)

    def test_stable_is_default_and_channels_never_select_a_different_game(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(versions.runtime_channel(), "stable")
            os.environ["MARROW_CHANNEL"] = "nightly"
            self.assertEqual(versions.runtime_channel(), "nightly")
            self.assertEqual(versions.runtime_channel("stable"), "stable")
            os.environ["MARROW_CHANNEL"] = "next"
            with self.assertRaisesRegex(ValueError, "channel"):
                versions.runtime_channel()
        self.assertEqual(versions.POLICY["latest"]["mc"], POLICY["latest"]["mc"])


class InstanceChecks(unittest.TestCase):
    def setUp(self):
        self.pin = {**POLICY["latest"], "channel": "stable", "track": "latest"}
        self.info = {
            "mc": self.pin["mc"],
            "marrow_version": self.pin["marrow"],
            "bmod_abi": self.pin["bmod_abi"],
            "sdk_schema_hash": self.pin["sdk_schema_hash"],
            "digest_ok": True,
            "blake3": "1" * 64,
            "mod_count": 1,
            "required_pack_hash": "0x1111111111111111",
            "mods": [{"id": "echo", "version": POLICY["mods"]["echo"]}],
        }
        self.sources = (
            'LockedMod {\n id: "echo"\n version: "'
            + POLICY["mods"]["echo"]
            + '"\n blake3_hex: "'
            + "2" * 64
            + '"\n}'
        )

    def test_fixture_versions_cannot_enter_normal_locks_but_old_locks_still_verify(
        self,
    ):
        info = {**self.info, "mods": [{"id": "wayfinder", "version": "0.1.0"}]}
        sources = self.sources.replace('"echo"', '"wayfinder"').replace(
            POLICY["mods"]["echo"], "0.1.0"
        )
        with self.assertRaisesRegex(ValueError, "Unexpected mod pin"):
            versions.instance_lock(self.pin, info, sources)
        old = versions.instance_lock(
            self.pin, info, sources, mod_versions={"wayfinder": "0.1.0"}
        )
        self.assertEqual(versions.locked_versions(old), {"wayfinder": "0.1.0"})

    def test_exact_metadata_is_required_even_if_the_digest_passes(self):
        current = versions.instance_lock(self.pin, self.info, self.sources)
        self.assertEqual(current["mc"], self.pin["mc"])
        self.assertEqual(current["marrow"], self.pin["marrow"])
        self.assertEqual(current["mods"][0]["blake3"], "2" * 64)
        for key, bad in (
            ("mc", "27.1"),
            ("marrow_version", next_patch(self.pin["marrow"])),
            ("bmod_abi", self.pin["bmod_abi"] + 1),
            ("sdk_schema_hash", None),
            ("digest_ok", False),
        ):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                versions.instance_lock(self.pin, {**self.info, key: bad}, self.sources)
        for wrong in ("0.1.0", "0.2.0", "latest"):
            with self.subTest(wrong=wrong), self.assertRaisesRegex(ValueError, "echo"):
                versions.instance_lock(
                    self.pin,
                    {**self.info, "mods": [{"id": "echo", "version": wrong}]},
                    self.sources,
                )
        with self.assertRaisesRegex(ValueError, "marrow.lock"):
            versions.instance_lock(self.pin, self.info, "")

    def test_rechecking_a_pin_never_changes_it(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "marrow.lock.json"
            lock = versions.instance_lock(self.pin, self.info, self.sources)
            versions.write_lock(path, lock)
            original = path.read_bytes()
            versions.verify_lock(path, lock)
            with self.assertRaises(FileExistsError):
                versions.write_lock(path, lock)
            for change in (
                {"mc": "27.1"},
                {"channel": "nightly"},
                {"revision": "f" * 40},
                {"mods": []},
                {"clot_blake3": "0" * 64},
            ):
                with (
                    self.subTest(change=change),
                    self.assertRaisesRegex(ValueError, "pin"),
                ):
                    versions.verify_lock(path, {**lock, **change})
            self.assertEqual(path.read_bytes(), original)

    def test_world_preflight_is_read_only_and_rejects_either_direction(self):
        with tempfile.TemporaryDirectory() as temp:
            world = Path(temp)
            path = world / ".marrow/pack.lock.json"
            with self.assertRaisesRegex(ValueError, "world lock"):
                versions.check_world(world, self.pin)
            self.assertFalse(path.exists())
            path.parent.mkdir()
            original = {
                "schema": 1,
                "mc": self.pin["mc"],
                "mc_code": self.pin["mc_code"],
                "marrow_version": self.pin["marrow"],
                "world_data_version": self.pin["world_data_version"],
                "host_abi": self.pin["host_abi"],
                "bmod_abi": self.pin["bmod_abi"],
                "required_pack_hash": "0x1111111111111111",
            }
            pins = {**self.pin, "required_pack_hash": original["required_pack_hash"]}
            path.write_text(json.dumps(original))
            versions.check_world(world, pins)
            for key, wrong in (
                ("mc", "26.1.2"),
                ("mc", "27.1"),
                ("mc_code", 270100),
                ("marrow_version", next_patch(self.pin["marrow"])),
                ("world_data_version", 0),
                ("host_abi", self.pin["host_abi"] + 1),
                ("bmod_abi", self.pin["bmod_abi"] - 1),
                ("required_pack_hash", "0x0"),
                ("schema", 2),
            ):
                data = json.dumps({**original, key: wrong})
                path.write_text(data)
                with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                    versions.check_world(world, pins)
                self.assertEqual(path.read_text(), data)

    def test_invalid_mod_pin_is_rejected_as_an_invalid_document(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            path = folder / "marrow.lock.json"
            runtime = versions.Runtime(folder, self.pin, folder / "marrow")
            for mods in (
                None,
                [None],
                [{"id": "echo"}],
                [{"id": "echo", "version": "latest"}],
            ):
                with self.subTest(mods=mods):
                    path.write_text(json.dumps({"mods": mods}))
                    with self.assertRaisesRegex(ValueError, "Invalid mod pin"):
                        runtime.verify(folder / "guide.clot")

    def test_retired_libraries_still_verify_only_as_an_existing_snapshot(self):
        old = {
            name: "0.2.0" for name in ("echo", "echo_guide", "echo_plan", "fieldguide")
        }
        info = {
            **self.info,
            "mods": [{"id": k, "version": v} for k, v in old.items()],
            "mod_count": len(old),
        }
        sources = "\n".join(
            self.sources.replace('"echo"', json.dumps(name)).replace(
                POLICY["mods"]["echo"], version
            )
            for name, version in old.items()
        )
        lock = versions.instance_lock(self.pin, info, sources, mod_versions=old)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            pack = folder / "guide.clot"
            path = folder / "marrow.lock.json"
            versions.write_lock(path, lock)
            (folder / "marrow.lock").write_text(sources)
            before = path.read_bytes()
            runtime = versions.Runtime(folder, self.pin, folder / "marrow")
            with (
                patch.object(
                    versions, "clean_revision", return_value=self.pin["revision"]
                ),
                patch.object(versions.Runtime, "inspect", return_value=info),
            ):
                runtime.verify(pack)
                with self.assertRaisesRegex(ValueError, "mod pin"):
                    runtime.lock(pack, info)
            self.assertEqual(path.read_bytes(), before)

    def test_recheck_keeps_the_original_snapshot_after_new_release_defaults(self):
        lock = versions.instance_lock(self.pin, self.info, self.sources)
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            pack = folder / "guide.clot"
            path = folder / "marrow.lock.json"
            versions.write_lock(path, lock)
            (folder / "marrow.lock").write_text(self.sources)
            original = path.read_bytes()
            runtime = versions.Runtime(folder, self.pin, folder / "marrow")
            with (
                patch.object(
                    versions, "clean_revision", return_value=self.pin["revision"]
                ),
                patch.object(versions.Runtime, "inspect", return_value=self.info),
                patch.dict(
                    versions.POLICY["mods"], echo=next_patch(POLICY["mods"]["echo"])
                ),
            ):
                runtime.verify(pack)
                # Existing pins do not authorize building a new stale version.
                with self.assertRaisesRegex(ValueError, "mod pin"):
                    runtime.lock(pack, self.info)
            self.assertEqual(path.read_bytes(), original)

    def test_original_sdk_can_recheck_after_the_latest_game_and_runtime_move(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            pack = folder / "guide.clot"
            lock = versions.instance_lock(self.pin, self.info, self.sources)
            path = folder / "marrow.lock.json"
            versions.write_lock(path, lock)
            (folder / "marrow.lock").write_text(self.sources)
            original = path.read_bytes()
            future = {
                **POLICY["latest"],
                "mc": "27.1",
                "revision": "a" * 40,
                "marrow": next_patch(self.pin["marrow"]),
                "blood": "0.1.0",
            }
            with (
                patch.dict(versions.POLICY, latest=future),
                patch.object(
                    versions, "clean_revision", return_value=self.pin["revision"]
                ) as revision,
                patch.object(
                    versions,
                    "output",
                    side_effect=[
                        json.dumps({"version": self.pin["blood"]}),
                        "marrow " + self.pin["marrow"],
                    ],
                ),
                patch.object(versions.Runtime, "inspect", return_value=self.info),
                patch.object(versions.subprocess, "run") as build,
            ):
                with versions.load_runtime(
                    folder, "latest", "stable", pack=pack
                ) as runtime:
                    runtime.verify(pack)
                    self.assertEqual(runtime.pins, self.pin)
                build.reset_mock()
                for track, channel in (("latest", "nightly"), ("lts", "stable")):
                    with self.assertRaisesRegex(ValueError, "pin"):
                        with versions.load_runtime(folder, track, channel, pack=pack):
                            self.fail("recheck changed channels or game tracks")
                revision.return_value = future["revision"]
                with self.assertRaisesRegex(ValueError, "revision"):
                    with versions.load_runtime(folder, "latest", "stable", pack=pack):
                        self.fail("new SDK rechecked an old runtime")
                build.assert_not_called()
            self.assertEqual(path.read_bytes(), original)

    def test_duplicate_fields_cannot_conceal_a_conflicting_source_pin(self):
        wrong = 'blake3_hex: "' + "0" * 64 + '"\n '
        ambiguous = self.sources.replace("blake3_hex:", wrong + "blake3_hex:")
        with self.assertRaisesRegex(ValueError, "marrow.lock"):
            versions.instance_lock(self.pin, self.info, ambiguous)

    def test_ambiguous_instance_fields_are_not_accepted(self):
        lock = versions.instance_lock(self.pin, self.info, self.sources)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "marrow.lock.json"
            path.write_text('{"channel":"nightly",' + json.dumps(lock)[1:])
            with self.assertRaisesRegex(ValueError, "duplicate"):
                versions.verify_lock(path, lock)
            path.write_text(json.dumps({**lock, "schema": True}))
            with self.assertRaisesRegex(ValueError, "mismatch"):
                versions.verify_lock(path, lock)


class ToolchainChecks(unittest.TestCase):
    def test_nightly_pins_its_own_generated_sdk_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            sdk = Path(tmp)
            source = sdk / "packages/sdk/opcodes_gen.blood"
            source.parent.mkdir(parents=True)
            row = "pub const SDK_SCHEMA_HASH: u64 = 0xABCDEF1234567890u64\n"
            source.write_text(row)
            self.assertEqual(versions.sdk_fingerprint(sdk), "0xabcdef1234567890")
            for invalid in ("", row * 2, row.replace("ABCDEF", "")):
                source.write_text(invalid)
                with self.assertRaisesRegex(ValueError, "SDK schema"):
                    versions.sdk_fingerprint(sdk)

    def test_live_build_excludes_leftover_jars_and_native_libraries(self):
        with tempfile.TemporaryDirectory() as tmp:
            sdk, clean = Path(tmp) / "sdk", Path(tmp) / "clean"
            sdk.mkdir()

            def git(*args):
                subprocess.run(["git", *args], cwd=sdk, check=True, capture_output=True)

            git("init", "-q")
            (sdk / "workspace.blood").write_text("Workspace {}")
            git("add", "workspace.blood")
            git(
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.invalid",
                "commit",
                "-qm",
                "fixture",
            )
            pinned = versions.clean_revision(sdk)
            for artifact in (
                "host/build/marrow-agent-core.jar",
                "host/build/marrow-bridge-core.jar",
                "dist/libmarrow.so",
            ):
                path = sdk / artifact
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_bytes(b"stale")
            git(
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.invalid",
                "commit",
                "--allow-empty",
                "-qm",
                "next",
            )
            versions.checkout_runtime(sdk, clean, pinned)
            self.assertEqual(versions.clean_revision(clean), pinned)
            self.assertFalse((clean / "dist").exists())
            self.assertFalse((clean / "host/build").exists())
            self.assertEqual((sdk / "dist/libmarrow.so").read_bytes(), b"stale")

    def test_incremental_rechecks_share_only_compiler_state(self):
        release = POLICY["latest"]
        compiler = {
            "version": release["blood"],
            "compiler": "first",
            "store_vintage": "v1",
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sdk = root / "sdk"

            def query(*cmd, cwd):
                if cmd[0] == "blood":
                    return json.dumps(compiler)
                return "marrow " + release["marrow"]

            def compile_cli(checkout=sdk, incremental=True):
                build.reset_mock()
                with versions.load_runtime(
                    checkout, "latest", "stable", incremental=incremental
                ) as runtime:
                    build.assert_called_once()
                    command = build.call_args.args[0]
                    self.assertEqual(command[-1], runtime.cli)
                    self.assertEqual(command[3:6], ["build", "cli.main", "--opt=2"])
                    return command[2], runtime.cli

            with (
                patch.object(versions, "ROOT", root),
                patch.object(
                    versions, "clean_revision", return_value=release["revision"]
                ),
                patch.object(versions, "output", query),
                patch.object(versions.subprocess, "run") as build,
            ):
                first, cli = compile_cli()
                repeat, new_cli = compile_cli()
                self.assertEqual(first, repeat)
                self.assertNotEqual(cli, new_cli)
                self.assertNotEqual(first, compile_cli(root / "other")[0])
                self.assertNotEqual(first, compile_cli(incremental=False)[0])
                compiler["compiler"] = "second"
                self.assertNotEqual(first, compile_cli()[0])
                with self.assertRaisesRegex(ValueError, "live"):
                    with versions.load_runtime(
                        sdk, "latest", "stable", live=True, incremental=True
                    ):
                        self.fail("live run reused a local compiler database")

    def test_competing_cli_build_uses_private_database_and_a_failure_releases_claim(
        self,
    ):
        with (
            tempfile.TemporaryDirectory() as temp,
            patch.object(versions, "ROOT", Path(temp)),
        ):
            root = Path(temp)

            def database(revision="a"):
                return versions.cli_database(
                    root / "private", root / "sdk", revision, {}, True
                )

            with self.assertRaisesRegex(RuntimeError, "compile failed"):
                with (
                    database() as first,
                    database() as second,
                    database("b") as changed,
                ):
                    self.assertNotEqual(first, root / "private")
                    self.assertEqual(second, root / "private")
                    self.assertNotIn(changed, (first, second))
                    raise RuntimeError("compile failed")
            with database() as retry:
                self.assertEqual(retry, first)

    def test_stale_cli_in_sdk_directory_is_never_selected(self):
        # A previous nightly can report the same SemVer as the tagged checkout.
        with tempfile.TemporaryDirectory() as directory:
            sdk = Path(directory)
            (sdk / ".git").mkdir()
            expected = POLICY["latest"]
            stale = sdk / "dist/marrow"

            def query(*cmd, cwd):
                self.assertNotEqual(cmd[0], stale)
                if cmd[0] == "git":
                    return expected["revision"] if "rev-parse" in cmd else ""
                if cmd[0] == "blood":
                    return json.dumps({"version": expected["blood"]})
                return "marrow " + expected["marrow"]

            with (
                patch.object(versions, "output", query),
                patch.object(versions.subprocess, "run") as build,
            ):
                with versions.load_runtime(sdk, "latest", "stable") as runtime:
                    self.assertNotEqual(runtime.cli, stale)
                    self.assertEqual(runtime.pins["revision"], expected["revision"])
                    self.assertIn("cli.main", build.call_args.args[0])
                    self.assertIn(runtime.cli, build.call_args.args[0])
                    self.assertEqual(build.call_args.kwargs["cwd"], sdk)


def documentation():
    return [
        *ROOT.glob("*.md"),
        *(ROOT / "docs").glob("*.md"),
        ROOT / "tests/wayfinder/README.md",
    ]


class DocumentationChecks(unittest.TestCase):
    def test_quick_start_follows_the_release_policy(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        stable = POLICY["latest"]
        for label, value in (
            ("Minecraft", stable["mc"]),
            ("Marrow", stable["marrow"]),
            ("Blood", stable["blood"]),
            ("Echo", POLICY["mods"]["echo"]),
        ):
            with self.subTest(label=label):
                self.assertIn(f"{label} {value}", text[:1500], label)
        self.assertIn(
            f"[v{stable['marrow']}](https://github.com/MarrowMC/marrow/tree/{stable['revision']})",
            text,
        )
        self.assertIn(f"(`{POLICY['sdk']}`)", text)
        nightly = next(line for line in text.splitlines() if "**Nightly**" in line)
        self.assertIn(f"Blood {POLICY['nightly_blood']}", nightly)
        self.assertEqual("**no LTS yet**" in text, POLICY["lts"] is None)
        self.assertIn("--channel nightly", text)
        guide = (ROOT / "docs/field-guide.md").read_text(encoding="utf-8")
        controls = guide.split("## Controls", 1)[1].split("## ", 1)[0]
        self.assertIn("../README.md#versions-and-upgrades", controls)
        for pinned in re.findall(r"Minecraft (\d+\.\d+\.\d+)", controls):
            self.assertEqual(pinned, stable["mc"])

    def command_error(self, name, args):
        # Run the real __main__ path, including its argument parser, but don't
        # boot an interpreter for every example or let it launch the SDK.
        script = ROOT / "scripts" / name
        stderr = StringIO()
        with (
            patch.dict(os.environ),
            patch.object(sys, "argv", [str(script), *args]),
            patch.object(subprocess, "Popen", side_effect=AssertionError("spawned")),
            redirect_stderr(stderr),
            self.assertRaises(SystemExit) as stop,
        ):
            os.environ.pop("MARROW_SDK", None)
            runpy.run_path(str(script), run_name="__main__")
        self.assertEqual(stop.exception.code, 2)
        return stderr.getvalue()

    def test_incremental_recheck_accepts_a_pack_without_a_live_host(self):
        message = self.command_error(
            "versions.py", ["demo/guide.clot", "--incremental"]
        )
        self.assertIn("set MARROW_SDK", message)

    def test_unknown_flag_fails_before_sdk_discovery_and_restores_environment(self):
        with patch.dict(os.environ, {"MARROW_SDK": "not-an-sdk"}):
            message = self.command_error("verify_pack.py", ["--not-a-mode"])
            self.assertIn("unrecognized arguments: --not-a-mode", message)
            self.assertNotIn("set MARROW_SDK", message)
            self.assertEqual(os.environ["MARROW_SDK"], "not-an-sdk")

    def test_documented_commands_parse_before_toolchain_discovery(self):
        scripts = {
            "verify_guide.py",
            "verify_pack.py",
            "verify_station.py",
            "versions.py",
            "probe_exports.py",
        }
        seen = set()
        for doc in documentation():
            for command in re.findall(
                r"python3 scripts/([^`\n]+)", doc.read_text(encoding="utf-8")
            ):
                name, *args = shlex.split(command)
                with self.subTest(doc=doc.name, command=command):
                    self.assertIn(name, scripts)
                    seen.add(name)
                    self.assertIn("set MARROW_SDK", self.command_error(name, args))
        self.assertEqual(seen, scripts)

    def test_local_markdown_targets_resolve(self):
        docs = {p.resolve(): p.read_text(encoding="utf-8") for p in documentation()}
        anchors = {
            p: {
                re.sub(r"[^a-z0-9 _-]", "", heading.lower()).replace(" ", "-")
                for heading in re.findall(r"^#+ (.*)$", text, re.MULTILINE)
            }
            for p, text in docs.items()
        }
        for doc, text in docs.items():
            for link in re.findall(r"\]\(([^ )]+)\)", text):
                if "://" in link:
                    continue
                path, _, fragment = link.partition("#")
                target = doc.parent / path if path else doc
                with self.subTest(doc=doc.name, link=link):
                    self.assertTrue(target.exists(), link)
                    if fragment:
                        self.assertIn(fragment, anchors[target.resolve()])
