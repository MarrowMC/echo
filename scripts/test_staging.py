"""Exercise both staging paths without invoking Blood, the SDK or the game."""

from contextlib import nullcontext
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

import verify_guide
import verify_pack


SOURCES = ["bells:cue.json", "voyage:channel.json"]
EMPTY_LESSONS = b'{"format":1,"sources":[]}'
LESSONS = b'{"format":1, "sources":["harbor:guide/signal.json"]}\r\n'


def catalog(sources=SOURCES):
    subjects = [
        {"id": f"port:s{i}" + "港é" * 36, "kind": "sea:route", "version": 1}
        for i in range(170)
    ]
    index = {"format": 1, "subjects": subjects, "sources": sources}
    return json.dumps(index, ensure_ascii=False, separators=(",", ":")).encode()


class StagingTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name) / "work"
        self.assets = self.work / "mods/inspector/assets"
        self.owner = self.assets / "inspector"

    def make_link(self, link, target):
        try:
            link.symlink_to(target, target_is_directory=target.is_dir())
        except OSError as error:
            self.skipTest(f"Creating symlinks is not available: {error}")

    def stage(self, data, case="baseline", existing=None):
        def publish(command, **kwargs):
            command[-1].write_bytes(data)
            if existing:
                (self.owner / existing).write_bytes(b"keep")

        with (
            patch("verify_pack.subprocess.run", side_effect=publish),
            patch("verify_pack.check_consumer"),
            patch("verify_pack.fuse"),
        ):
            verify_pack.verify(None, self.work, case, "pack", Path("echo-index"), set())

    def test_unknown_case_does_not_stage_baseline(self):
        with self.assertRaises(ValueError):
            self.stage(catalog(), "setting")
        self.assertFalse((self.work / "mods").exists())

    def test_guide_rejects_wrong_or_ambiguous_hook_before_indexing(self):
        root = self.work.parent / "source"
        for folder in ("packages/echo", "examples/fieldguide"):
            verify_pack.copy_sources(verify_pack.ROOT / folder, root / folder)
        package = root / "examples/fieldguide/package.blood"
        original = package.read_text()
        hook = '"examples/fieldguide/inspection_entry.blood"'
        for name, replacement in {
            "wrong": '"tests/fieldguide/inspection_entry.blood"',
            "ambiguous": hook + ', "examples/fieldguide/session_entry.blood"',
        }.items():
            package.write_text(original.replace(hook, replacement))
            with (
                self.subTest(name=name),
                patch("verify_pack.ROOT", root),
                self.assertRaises(ValueError),
            ):
                verify_guide.guide_binding(False, inspect=True).stage(self.work / name)

    def guide(self, lessons, *, sources=SOURCES, content=None, inspect=False):
        def publish(command, **kwargs):
            subjects, selected, index, flag, pages = command[-5:]
            self.assertEqual(flag, "--guide")
            if content is not None:
                self.assertEqual(selected, content)
                self.assertEqual(json.loads(subjects.read_bytes()), [])
            index.write_bytes(catalog(sources) + b"\n")
            pages.write_bytes(lessons)

        with (
            patch("verify_guide.subprocess.run", side_effect=publish),
            patch("verify_guide.check_consumer"),
            patch("verify_guide.fuse") as fuse,
        ):
            verify_guide.verify(
                None, self.work, "pack", False, False, inspect=inspect, content=content
            )
        assets = self.work / "mods/fieldguide/assets"
        self.assertEqual(fuse.call_args.args[3], len(list(assets.rglob("*.json"))))
        expected = {"Input", "Hud", "Assets"}
        if inspect:
            expected.add("WorldRead")
        self.assertEqual(fuse.call_args.kwargs["grants"], {"fieldguide": expected})
        self.assertEqual(fuse.call_args.kwargs["tables"], {"mcnt": 2, "mloc2": 6})
        return assets

    def test_catalog_preserves_bytes_at_limit(self):
        data = catalog().ljust(65536)
        self.assertGreater(len(json.dumps(json.loads(data))), 65536)
        self.stage(data)
        self.assertEqual((self.owner / "catalog.json").read_bytes(), data)

    def test_guide_preserves_both_indexes(self):
        assets = self.guide(LESSONS)
        self.assertEqual(
            (assets / "fieldguide/catalog.json").read_bytes(), catalog() + b"\n"
        )
        self.assertEqual((assets / "fieldguide/lessons.json").read_bytes(), LESSONS)
        self.assertTrue((assets / "harbor/guide/signal.json").is_file())

    def test_reordered_only_changes_staged_sources(self):
        self.stage(catalog(), "reordered")
        self.assertEqual((self.work / "index.json").read_bytes(), catalog())
        self.assertEqual(
            (self.owner / "catalog.json").read_bytes(), catalog(SOURCES[::-1])
        )

    def test_reload_variants_are_compact_utf8(self):
        self.stage(catalog() + b"\n", "reload")
        for name, sources in {
            "tides": [*SOURCES, "tides:call.json"],
            "broken": [*SOURCES, "inspector:invalid.json"],
            "incomplete": SOURCES[:1],
            "quiet": SOURCES[1:],
        }.items():
            self.assertEqual(
                (self.owner / f"{name}.json").read_bytes(), catalog(sources)
            )
        self.assertEqual((self.owner / "catalog.json").read_bytes(), catalog() + b"\n")

    def test_oversize_guide_does_not_stage_catalog(self):
        with self.assertRaises(ValueError):
            self.guide(LESSONS.ljust(65537))
        self.assertFalse((self.work / "mods/fieldguide/assets/bells").exists())

    def test_oversize_catalog_is_not_compacted_to_fit(self):
        with self.assertRaises(ValueError):
            self.stage(catalog().ljust(65537), "reordered")
        self.assertFalse((self.assets / "bells").exists())

    def test_reload_overflow_before_copying(self):
        data = catalog()
        data = data.replace(b"port:s0", b"x" * (65536 - len(data) + 7), 1)
        with self.assertRaises(ValueError):
            self.stage(data, "reload")
        self.assertFalse((self.assets / "bells").exists())
        self.assertFalse((self.assets / "tides").exists())
        self.assertFalse((self.owner / "invalid.json").exists())

    def test_existing_index_is_not_replaced(self):
        with self.assertRaises(FileExistsError):
            self.stage(catalog(), existing="catalog.json")
        self.assertEqual((self.owner / "catalog.json").read_bytes(), b"keep")
        self.assertFalse((self.assets / "bells").exists())

    def test_reload_conflict_before_copying(self):
        with self.assertRaises(FileExistsError):
            self.stage(catalog(), "reload", existing="quiet.json")
        self.assertEqual((self.owner / "quiet.json").read_bytes(), b"keep")
        self.assertFalse((self.owner / "catalog.json").exists())
        self.assertFalse((self.assets / "tides").exists())

    def test_guide_does_not_ship_without_native_bindings_and_labels(self):
        pack = self.work / "guide.clot"
        client = self.work / "mods/fieldguide"
        client.mkdir(parents=True)
        (client / "marrow.blood").touch()
        info = {
            "mods": [{"id": "fieldguide", "caps": "[Hud,Input,Assets]"}],
            "mod_count": 1,
            "assets": 6,
            "mcnt": 2,
            "mloc2": 6,
        }
        grants = verify_guide.guide_binding(False).grants
        verify_pack.check_contents(pack, info, 6, grants, verify_guide.GUIDE_TABLES)
        for field in ("mcnt", "mloc2"):
            with self.subTest(field=field), self.assertRaisesRegex(RuntimeError, field):
                verify_pack.check_contents(
                    pack, {**info, field: 0}, 6, grants, verify_guide.GUIDE_TABLES
                )

    def test_custom_content_is_one_card_and_two_indexes_without_bundled_samples(self):
        content = verify_pack.ROOT / "examples/starter"
        card = content / "woodshop/logs.json"
        original = card.read_bytes()

        assets = self.guide(
            EMPTY_LESSONS, sources=["woodshop:logs.json"], content=content, inspect=True
        )
        self.assertEqual(
            {p.relative_to(assets).as_posix() for p in assets.rglob("*.json")},
            {
                "fieldguide/catalog.json",
                "fieldguide/lessons.json",
                "fieldguide/lang/en_us.json",
                "fieldguide/lang/es_es.json",
                "woodshop/logs.json",
            },
        )
        self.assertEqual((assets / "woodshop/logs.json").read_bytes(), original)
        self.assertEqual(card.read_bytes(), original)

    def test_single_file_build_keeps_its_publisher_and_ignores_siblings(self):
        folder = self.work.parent / "drafts" / "mill"
        folder.mkdir(parents=True)
        card = folder / "press.json"
        card.write_text(
            '{"block":"mill:press","detail":{"label":"Tip","text":"Sneak"}}'
        )
        (folder / "unfinished.json").write_text("{")

        assets = self.guide(EMPTY_LESSONS, sources=["mill:press.json"], content=card)
        shipped = assets / "mill"
        self.assertEqual(list(shipped.iterdir()), [shipped / card.name])
        self.assertEqual((shipped / card.name).read_bytes(), card.read_bytes())

    def test_an_invalid_card_stops_before_installing_the_consumer_sdk(self):
        card = verify_pack.ROOT / "examples/starter/woodshop/logs.json"
        with (
            patch("verify_guide.subprocess.run", side_effect=ValueError("bad card")),
            patch("verify_guide.check_consumer") as check_consumer,
            patch("verify_guide.fuse") as fuse,
        ):
            with self.assertRaisesRegex(ValueError, "bad card"):
                verify_guide.verify(None, self.work, "pack", False, False, content=card)
        check_consumer.assert_not_called()
        fuse.assert_not_called()

    def test_single_file_index_cannot_pull_in_a_neighbor(self):
        source = self.work.parent / "mill"
        source.mkdir()
        for name in ("press.json", "draft.json"):
            (source / name).write_text("{}")
        with self.assertRaisesRegex(ValueError, "selected file"):
            verify_pack.stage_indexes(
                source / "press.json",
                self.assets,
                "fieldguide",
                catalog(["mill:draft.json"]),
            )
        self.assertFalse(self.assets.exists())

    def test_junctions_are_not_treated_as_ordinary_publisher_directories(self):
        content = self.work.parent / "content"
        publisher = content / "mill"
        publisher.mkdir(parents=True)
        card = publisher / "press.json"
        card.write_text("{}")
        # Exercise the Windows path even on hosts without junction support.
        with patch.object(
            Path, "is_junction", lambda path: path == publisher, create=True
        ):
            with self.assertRaisesRegex(ValueError, "content folder"):
                verify_guide.checked_content(card, self.work)
            with self.assertRaisesRegex(ValueError, "unlinked"):
                verify_guide.checked_content(publisher, self.work)
            with self.assertRaisesRegex(ValueError, "linked source"):
                verify_pack.stage_indexes(
                    content, self.assets, "inspector", catalog(["mill:press.json"])
                )
            self.assertFalse(self.assets.exists())
            with self.assertRaisesRegex(ValueError, "linked source"):
                verify_pack.copy_sources(publisher, self.work)
            copy = verify_pack.copy_sources(content, self.work)
            self.assertFalse((copy / "mill").exists())

    def test_single_file_build_rejects_outputs_inside_the_publisher(self):
        card = self.work.parent / "press.json"
        card.write_text("{}")
        with self.assertRaisesRegex(ValueError, "outside your content"):
            verify_guide.verify(None, self.work, "pack", False, False, content=card)
        self.assertFalse(self.work.exists())

    def test_single_file_build_rejects_linked_files_and_publishers(self):
        source = self.work.parent / "mill"
        source.mkdir()
        card = source / "press.json"
        card.write_text("{}")
        link = source / "link.json"
        alias = source.parent / "alias"
        self.make_link(link, card)
        self.make_link(alias, source)
        for path in (link, alias / card.name):
            with self.subTest(path=path), self.assertRaises(ValueError):
                verify_guide.verify(None, self.work, "pack", False, False, content=path)
            self.assertFalse(self.work.exists())

    def test_custom_packs_do_not_run_fixture_scenarios_or_write_into_content(self):
        source = self.work.parent / "input"
        source.mkdir()
        for mode, extended, out in [
            ("live", False, self.work),
            ("prepare", False, self.work),
            ("pack", True, self.work),
            ("pack", False, source / "output"),
        ]:
            with self.subTest(mode=mode, extended=extended, out=out):
                with self.assertRaises(ValueError):
                    verify_guide.verify(
                        None, out, mode, extended, False, content=source
                    )
                self.assertFalse(out.exists())

    def test_inspection_uses_the_single_file_starter_without_a_guide_sidecar(self):
        assets = self.guide(EMPTY_LESSONS, sources=["woodshop:logs.json"], inspect=True)
        starter = verify_pack.ROOT / "examples/starter/woodshop/logs.json"
        self.assertEqual(
            (assets / "woodshop/logs.json").read_bytes(), starter.read_bytes()
        )
        self.assertFalse((self.work / "content/woodshop/guide").exists())

    def test_all_sources_are_validated_before_any_variant_files_are_copied(self):
        content = self.work / "input"
        for name in ("harbor/one.json", "tides/call.json"):
            path = content / name
            path.parent.mkdir(parents=True)
            path.write_text("[]")
        for index, (case, name) in enumerate(
            [
                ("reload", "tides:call.json"),
                ("settings", "tides:call.json"),
                ("baseline", "harbor:./one.json"),
                ("baseline", "harbor:folder//one.json"),
                ("baseline", "harbor:folder\\one.json"),
            ]
        ):
            assets = self.work / f"out-{index}"
            owner = assets / "inspector"
            owner.mkdir(parents=True)
            with self.subTest(case=case, name=name), self.assertRaises(ValueError):
                verify_pack.stage_indexes(
                    content, assets, "inspector", catalog([name]), case=case
                )
            self.assertEqual(list(assets.iterdir()), [owner])
            self.assertEqual(list(owner.iterdir()), [])

    def test_direct_staging_rejects_linked_sources_before_any_copy(self):
        content = self.work / "content"
        harbor = content / "harbor"
        harbor.mkdir(parents=True)
        (harbor / "first.json").write_text("[]")
        outside = self.work / "outside"
        outside.mkdir()
        target = outside / "extra.json"
        target.write_text("[]")
        self.make_link(harbor / "linked.json", target)
        self.make_link(harbor / "guide", outside)
        sources = ("harbor:linked.json", "harbor:guide/extra.json")
        for case, linked in enumerate(sources):
            assets = self.assets / str(case)
            (assets / "inspector").mkdir(parents=True)
            with self.subTest(linked=linked):
                with self.assertRaisesRegex(ValueError, "link"):
                    verify_pack.stage_indexes(
                        content,
                        assets,
                        "inspector",
                        catalog(["harbor:first.json"]),
                        lessons=catalog([linked]),
                    )
                self.assertEqual(list(assets.rglob("*.json")), [])

    def test_owner_conflict_before_copying(self):
        with self.assertRaises(ValueError):
            self.stage(catalog([*SOURCES, "inspector:catalog.json"]))
        self.assertFalse((self.assets / "bells").exists())

    def test_sdk_package_paths_follow_the_mod_not_the_output_directory(self):
        runtime = verify_pack.Runtime(self.work, {}, self.work / "marrow")
        verify_pack.copy_sources(
            verify_pack.ROOT / "packages/echo", self.work / "packages/echo"
        )
        for mod in ("fieldguide", "station", "inspector", "wayfinder"):
            with self.subTest(mod=mod), patch("verify_pack.subprocess.run") as run:
                internal = mod == "wayfinder"
                expected = Path("tests" if internal else "examples") / mod
                staged = self.work / ("examples" if internal else "tests") / mod
                verify_pack.copy_sources(verify_pack.ROOT / expected, staged)
                with patch("verify_pack.ROOT", self.work):
                    verify_pack.check_consumer(runtime, staged)
                self.assertEqual(run.call_args.args[0][-1], expected)

    def test_combined_matrix_keeps_both_consumers_and_builds_the_indexer_once(self):
        def publish(out, case, indexer, client):
            (out / "index.json").write_bytes(catalog())

        for include in (False, True):
            args = ["verify_pack.py", "--prepare"]
            if include:
                args.append("--include-wayfinder")
            with (
                self.subTest(include=include),
                patch.dict(os.environ, {"MARROW_SDK": str(self.work)}),
                patch.object(sys, "argv", args),
                patch(
                    "versions.load_runtime", return_value=nullcontext(Mock(mc="test"))
                ) as runtime,
                patch("verify_pack.check_consumer") as consumer,
                patch("verify_pack.subprocess.run") as build,
                patch("verify_pack.stage_content", side_effect=publish) as check,
                patch("verify_pack.fuse"),
                patch("verify_pack.prepare"),
            ):
                verify_pack.main()
                runtime.assert_called_once()
                build.assert_called_once()
                self.assertIn("echo_index.main", build.call_args.args[0])
                expected = [*verify_pack.CASES]
                if include:
                    expected.append("wayfinder")
                self.assertEqual(
                    [call.args[1] for call in check.call_args_list], expected
                )
                self.assertEqual(
                    {call.args[2] for call in check.call_args_list},
                    {build.call_args.args[0][-1]},
                )
                self.assertCountEqual(
                    [call.args[1].name for call in consumer.call_args_list],
                    ["inspector", "wayfinder"] if include else ["inspector"],
                )

    def test_settings_sdk_check_selects_the_same_entry_as_the_mod(self):
        def record_entry(runtime, source):
            manifest = (source / "marrow.blood").read_text()
            sources = (source / "package.blood").read_text()
            self.assertIn(".Save", manifest)
            self.assertIn("/session_entry.blood", sources)
            self.assertNotIn("/settings_entry.blood", sources)

        with (
            patch.dict(os.environ, {"MARROW_SDK": str(self.work)}),
            patch.object(
                sys, "argv", ["verify_pack.py", "--case", "settings", "--prepare"]
            ),
            patch("versions.load_runtime", return_value=nullcontext(Mock(mc="test"))),
            patch("verify_pack.subprocess.run"),
            patch("verify_pack.check_consumer", side_effect=record_entry) as check,
            patch("verify_pack.stage_content") as stage,
            patch("verify_pack.fuse"),
            patch("verify_pack.prepare"),
        ):
            verify_pack.main()
            check.assert_called_once()
            self.assertEqual(check.call_args.args[1], stage.call_args.args[3])

    def test_settings_client_is_opt_in_and_only_it_gets_save(self):
        self.assertNotIn("settings", verify_pack.CASES)
        for case in ("baseline", "settings"):
            with self.subTest(case=case):

                def publish(command, **kwargs):
                    command[-1].write_bytes(catalog())

                with (
                    patch("verify_pack.subprocess.run", side_effect=publish),
                    patch("verify_pack.fuse") as fuse,
                    patch("verify_pack.check_consumer"),
                ):
                    verify_pack.verify(
                        None, self.work / case, case, "pack", Path("indexer"), set()
                    )
                mod = self.work / case / "mods/inspector"
                manifest = (mod / "marrow.blood").read_text()
                package = (mod / "package.blood").read_text()
                caps = fuse.call_args.kwargs["grants"]["inspector"]
                saved = case == "settings"
                self.assertEqual(
                    caps, {"Hud", "Assets", "Save"} if saved else {"Hud", "Assets"}
                )
                self.assertNotIn("WorldWrite", manifest)
                self.assertEqual(".Save" in manifest, saved)
                self.assertEqual("/session_entry.blood" in package, saved)
                self.assertEqual("/settings_entry.blood" in package, not saved)
                self.assertEqual((mod / "assets/inspector/tides.json").exists(), saved)

    def test_settings_relaunch_requires_the_new_catalog_without_sending_another_edit(
        self,
    ):
        scenario = verify_pack.scenario_for("settings", "test")
        self.assertTrue(scenario["relaunch"]["reuse_game_dir"])
        self.assertTrue(
            any(s.get("key") == "inspector.edit" for s in scenario["steps"])
        )
        replay = scenario["reload_steps"]
        self.assertNotIn("config", [s["type"] for s in replay if "type" in s])
        self.assertIn(
            "tides:call / voyage:channel#jetty / voyage:channel",
            [s.get("label") for s in replay],
        )

    def test_wayfinder_is_an_explicit_internal_case_only(self):
        self.assertNotIn("wayfinder", verify_pack.CASES)
        binding = verify_pack.case_binding("wayfinder")
        self.assertEqual(
            verify_pack.consumer_path(binding.name), Path("tests/wayfinder")
        )
        self.assertEqual(binding.grants, {"wayfinder": {"Hud", "Assets", "WorldRead"}})
        self.assertFalse((verify_pack.ROOT / "examples/wayfinder").exists())
        for case in verify_pack.CASES:
            self.assertEqual(
                verify_pack.consumer_path(verify_pack.case_binding(case).name),
                Path("examples/inspector"),
            )

    def test_wayfinder_needs_only_echo_and_the_independent_client(self):
        def publish(command, **kwargs):
            content = command[-2]
            sources = sorted(
                f"{p.parent.name}:{p.name}" for p in content.glob("*/*.json")
            )
            self.assertEqual(
                sources,
                ["ferries:marks.json", "pilots:marks.json", "voyage:channel.json"],
            )
            command[-1].write_bytes(catalog(sources))

        with (
            patch("verify_pack.subprocess.run", side_effect=publish),
            patch("verify_pack.check_consumer"),
            patch("verify_pack.fuse"),
        ):
            verify_pack.verify(
                None, self.work, "wayfinder", "pack", Path("echo-index"), set()
            )
        self.assertEqual(
            sorted(p.name for p in (self.work / "mods").iterdir()),
            ["echo", "wayfinder"],
        )
        assets = self.work / "mods/wayfinder/assets"
        self.assertEqual(
            (assets / "wayfinder/catalog.json").read_bytes(),
            (self.work / "index.json").read_bytes(),
        )
        self.assertEqual(
            (assets / "voyage/channel.json").read_bytes(),
            (verify_pack.ROOT / "examples/content/voyage/channel.json").read_bytes(),
        )
        self.assertEqual(len(list(assets.rglob("*.json"))), 4)
