import unittest

from pydantic import ValidationError

from app.schemas.strategy import StrategyRequest
from app.services.strategy_optimizer import TRACKS, list_tracks, optimize_strategy


class StrategyOptimizerTests(unittest.TestCase):
    def test_all_track_presets_are_exposed(self):
        tracks = list_tracks()
        self.assertEqual(len(tracks), len(TRACKS))
        self.assertTrue(all(track.length_km > 2 for track in tracks))

    def test_dynamic_programming_respects_finish_reserve(self):
        request = StrategyRequest()
        result = optimize_strategy(request)

        self.assertGreaterEqual(result.battery.finish_soc, request.target_finish_soc)
        self.assertGreaterEqual(result.summary.energy_margin_kwh, -0.1)
        self.assertEqual(len(result.lap_plan), request.laps)
        self.assertGreater(len(result.lift_and_coast_points), 0)
        self.assertGreater(result.summary.total_recovered_kwh, 0)

    def test_heuristic_returns_complete_lap_plan(self):
        request = StrategyRequest(
            track_id="monaco",
            laps=12,
            attack_mode_laps=2,
            algorithm="heuristic",
        )
        result = optimize_strategy(request)

        self.assertEqual(result.track.id, "monaco")
        self.assertEqual(len(result.lap_plan), 12)
        self.assertEqual(result.lap_plan[-1].mode, "attack")
        self.assertGreater(result.battery.energy_throughput_kwh, 0)

    def test_invalid_energy_window_is_rejected(self):
        with self.assertRaises(ValidationError):
            StrategyRequest(start_soc=0.1, target_finish_soc=0.15)


if __name__ == "__main__":
    unittest.main()
