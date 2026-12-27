"""The vanilla server and SDK observations must agree independently."""

from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import verify_station as station


class StationChecks(unittest.TestCase):
    def test_each_request_checks_its_own_reading_not_a_block_number(self):
        scenario, markers = station.scenario(
            {"dimension": 0, "x": 520, "y": 80, "z": 520}, "test"
        )
        self.assertEqual(len(markers), 14)
        samples = [
            step["label"]
            for step in scenario["steps"]
            if step.get("id") == "mod:station/sample"
        ]
        self.assertEqual(
            samples,
            [
                "Request 1 / SDK: unavailable",
                "Request 2 / SDK: zero",
                "Request 3 / SDK: positive",
                "Request 4 / SDK: unavailable",
                "Request 5 / SDK: positive",
                "Request 6 / SDK: positive",
                "Request 7 / SDK: zero",
            ],
        )

    def test_driver_failure_keeps_only_real_controls_and_still_fails(self):
        expected = ["ECHO_CONTROL_GONE_BEGIN", "ECHO_CONTROL_GONE_END"]
        problem = subprocess.CalledProcessError(1, "driver")

        def fail(*args, game_root):
            log = game_root / "opencode/marrow-e2e-test/stdout.log"
            log.parent.mkdir(parents=True)
            log.write_text(
                "[Render thread/INFO]: [Server] ECHO_CONTROL_GONE_END\n"
                "[Server thread/INFO]: [Not Secure] [Server] ECHO_CONTROL_GONE_BEGIN\n"
                "[Server thread/INFO]: [Server] ECHO_CONTROL_GONE_END\n"
            )
            raise problem

        with tempfile.TemporaryDirectory() as tmp, patch.object(station, "drive", fail):
            work = Path(tmp)
            with self.assertRaises(subprocess.CalledProcessError) as caught:
                station.check_world(
                    None, work, work / "station.clot", work / "scenario.json", expected
                )
            self.assertIs(caught.exception, problem)
            self.assertEqual(
                (work / "vanilla-checks.txt").read_text().splitlines(), expected
            )

    def test_missing_duplicate_or_reordered_controls_cannot_pass(self):
        expected = ["ECHO_CONTROL_DARK_BEGIN", "ECHO_CONTROL_DARK_END"]
        for sequence in ([], expected[:1], expected[::-1], [*expected, expected[1]]):
            with self.subTest(sequence=sequence), tempfile.TemporaryDirectory() as tmp:

                def completed(*args, game_root):
                    log = game_root / "opencode/marrow-e2e-test/stdout.log"
                    log.parent.mkdir(parents=True)
                    log.write_text(
                        "".join(
                            f"[Server thread/INFO]: [Server] {s}\n" for s in sequence
                        )
                    )

                work = Path(tmp)
                with (
                    patch.object(station, "drive", completed),
                    self.assertRaisesRegex(ValueError, "Vanilla"),
                ):
                    station.check_world(
                        None,
                        work,
                        work / "station.clot",
                        work / "scenario.json",
                        expected,
                    )
                self.assertEqual(
                    (work / "vanilla-checks.txt").read_text().splitlines(), sequence
                )
