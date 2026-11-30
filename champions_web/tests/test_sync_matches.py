import os
import unittest
from unittest.mock import patch

from requests.exceptions import Timeout

from data_pipeline.football_data_client import get_champions_league_matches
from data_pipeline.supabase_client import get_supabase_client, upsert_matches
from data_pipeline.sync_matches import sync_matches


def finished_match() -> dict:
    return {
        "id": 91,
        "utcDate": "2025-11-05T20:00:00Z",
        "season": {"startDate": "2025-09-16"},
        "status": "FINISHED",
        "homeTeam": {"id": 1, "name": "Local"},
        "awayTeam": {"id": 2, "name": "Visitante"},
        "score": {"fullTime": {"home": 0, "away": 2}},
    }


class SyncMatchesTests(unittest.TestCase):
    @patch("data_pipeline.sync_matches.upsert_matches")
    @patch("data_pipeline.sync_matches.get_champions_league_matches")
    def test_pending_opponent_does_not_block_results(self, fetch, save):
        pending = {**finished_match(), "id": 92, "status": "SCHEDULED", "awayTeam": None, "score": None}
        fetch.return_value = [pending, finished_match()]

        with self.assertLogs("data_pipeline.sync_matches", level="WARNING") as logs:
            sync_matches()

        self.assertIn("92", logs.output[0])
        save.assert_called_once()
        saved, = save.call_args.args
        self.assertEqual([(m.id, m.home_score, m.away_score) for m in saved], [(91, 0, 2)])

        # En la siguiente descarga el proveedor ya conoce al visitante.
        pending["awayTeam"] = {"id": 3, "name": "Otro visitante"}
        sync_matches()
        saved, = save.call_args.args
        self.assertEqual([m.id for m in saved], [92, 91])
        self.assertIsNone(saved[0].home_score)

    @patch("data_pipeline.sync_matches.upsert_matches")
    @patch("data_pipeline.sync_matches.get_champions_league_matches")
    def test_invalid_finished_match_identifies_record_before_any_write(self, fetch, save):
        invalid = {**finished_match(), "id": 93, "homeTeam": {"id": None, "name": None}}
        fetch.return_value = [finished_match(), invalid]
        with self.assertRaisesRegex(ValueError, "93.*homeTeam"):
            sync_matches()
        save.assert_not_called()

    @patch.dict(os.environ, {"PYTHON_DOTENV_DISABLED": "1", "FOOTBALL_DATA_API_KEY": "test"}, clear=True)
    @patch("data_pipeline.sync_matches.upsert_matches")
    @patch("data_pipeline.football_data_client.requests.get", side_effect=Timeout)
    def test_download_timeout_stops_sync(self, request, save):
        with self.assertRaises(Timeout):
            sync_matches()
        self.assertGreater(request.call_args.kwargs["timeout"], 0)
        self.assertEqual(request.call_args.kwargs["headers"]["X-Auth-Token"], "test")
        save.assert_not_called()

    @patch.dict(os.environ, {"PYTHON_DOTENV_DISABLED": "1"}, clear=True)
    @patch("data_pipeline.football_data_client.requests.get")
    def test_missing_api_key_fails_before_request(self, request):
        with self.assertRaisesRegex(RuntimeError, "FOOTBALL_DATA_API_KEY"):
            get_champions_league_matches()
        request.assert_not_called()

    @patch.dict(os.environ, {"PYTHON_DOTENV_DISABLED": "1"}, clear=True)
    @patch("data_pipeline.supabase_client.create_client")
    def test_database_client_only_needs_supabase_settings(self, create_client):
        get_supabase_client.cache_clear()
        self.addCleanup(get_supabase_client.cache_clear)
        upsert_matches([])
        with self.assertRaisesRegex(RuntimeError, "SUPABASE_URL"):
            get_supabase_client()
        os.environ["SUPABASE_URL"] = "https://example.invalid"
        with self.assertRaisesRegex(RuntimeError, "SUPABASE_KEY"):
            get_supabase_client()
        os.environ["SUPABASE_KEY"] = "test"
        self.assertIs(get_supabase_client(), get_supabase_client())
        create_client.assert_called_once_with("https://example.invalid", "test")
