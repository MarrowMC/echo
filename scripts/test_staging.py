"""Exercise both staging paths without invoking Blood, the SDK or the game."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import verify_guide
import verify_pack


SOURCES = ["bells:cue.json", "voyage:channel.json"]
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

    def stage(self, data, case="baseline", existing=None):
        self.work.mkdir()

        def publish(command, **kwargs):
            command[-1].write_bytes(data)
            if existing:
                (self.owner / existing).write_bytes(b"keep")

        with patch("verify_pack.subprocess.run", side_effect=publish):
            verify_pack.stage(self.work, case, Path("echo-index"))

    def guide(self, lessons):
        def publish(command, **kwargs):
            command[-3].write_bytes(catalog() + b"\n")
            command[-1].write_bytes(lessons)

        with (
            patch("verify_guide.subprocess.run", side_effect=publish),
            patch("verify_guide.check_consumer"),
            patch("verify_guide.fuse") as fuse,
        ):
            verify_guide.verify(None, self.work, "pack", False, False)
            self.assertEqual(fuse.call_args.args[3], 7)

    def test_catalog_preserves_bytes_at_limit(self):
        data = catalog().ljust(65536)
        self.assertGreater(len(json.dumps(json.loads(data))), 65536)
        self.stage(data)
        self.assertEqual((self.owner / "catalog.json").read_bytes(), data)

    def test_guide_preserves_both_indexes(self):
        self.guide(LESSONS)
        assets = self.work / "mods/fieldguide/assets"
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

    def test_custom_content_is_one_card_and_two_indexes_without_bundled_samples(self):
        content = verify_pack.ROOT / "examples/starter"
        card = content / "woodshop/logs.json"
        original = card.read_bytes()

        def publish(command, **kwargs):
            self.assertEqual(command[-4], content)
            self.assertEqual(json.loads(command[-5].read_bytes()), [])
            command[-3].write_text(
                '{"format":1,"subjects":[],"sources":["woodshop:logs.json"]}'
            )
            command[-1].write_text('{"format":1,"sources":[]}')

        with (
            patch("verify_guide.subprocess.run", side_effect=publish),
            patch("verify_guide.check_consumer"),
            patch("verify_guide.fuse") as fuse,
        ):
            verify_guide.verify(
                None, self.work, "pack", False, False, inspect=True, content=content
            )
            self.assertEqual(fuse.call_args.args[3], 3)
        assets = self.work / "mods/fieldguide/assets"
        self.assertEqual(
            {p.relative_to(assets).as_posix() for p in assets.rglob("*.json")},
            {
                "fieldguide/catalog.json",
                "fieldguide/lessons.json",
                "woodshop/logs.json",
            },
        )
        self.assertEqual((assets / "woodshop/logs.json").read_bytes(), original)
        self.assertEqual(card.read_bytes(), original)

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
        def publish(command, **kwargs):
            content = command[-4]
            source = content / "woodshop/logs.json"
            starter = verify_pack.ROOT / "examples/starter/woodshop/logs.json"
            self.assertEqual(source.read_bytes(), starter.read_bytes())
            self.assertFalse((source.parent / "guide").exists())
            command[-3].write_bytes(catalog(["woodshop:logs.json"]))
            command[-1].write_text('{"format":1,"sources":[]}')

        with (
            patch("verify_guide.subprocess.run", side_effect=publish),
            patch("verify_guide.check_consumer"),
            patch("verify_guide.fuse") as fuse,
        ):
            verify_guide.verify(None, self.work, "pack", False, False, inspect=True)
            self.assertEqual(fuse.call_args.args[3], 5)
        self.assertTrue(
            (self.work / "mods/fieldguide/assets/woodshop/logs.json").is_file()
        )

    def test_direct_staging_rejects_linked_sources_before_any_copy(self):
        content = self.work / "content"
        harbor = content / "harbor"
        harbor.mkdir(parents=True)
        (harbor / "first.json").write_text("[]")
        outside = self.work / "outside"
        outside.mkdir()
        target = outside / "extra.json"
        target.write_text("[]")
        try:
            (harbor / "linked.json").symlink_to(target)
            (harbor / "guide").symlink_to(outside, target_is_directory=True)
        except OSError as error:
            self.skipTest(f"Creating symlinks is not available: {error}")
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

    def test_wayfinder_is_an_explicit_internal_case_only(self):
        self.assertNotIn("wayfinder", verify_pack.CASES)
        self.assertEqual(
            verify_pack.consumer_source("wayfinder"),
            verify_pack.ROOT / "tests/wayfinder",
        )
        self.assertFalse((verify_pack.ROOT / "examples/wayfinder").exists())
        for case in verify_pack.CASES:
            self.assertEqual(
                verify_pack.consumer_source(case),
                verify_pack.ROOT / "examples/inspector",
            )

    def test_wayfinder_needs_only_echo_and_the_independent_client(self):
        self.work.mkdir()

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

        with patch("verify_pack.subprocess.run", side_effect=publish):
            verify_pack.stage(self.work, "wayfinder", Path("echo-index"))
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
