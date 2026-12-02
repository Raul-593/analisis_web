import unittest
from unittest.mock import patch

import httpx
from postgrest import SyncPostgrestClient

from cl_stats.services.stage_matches import get_current_standings, get_latest_season, get_stage_matches


class ChampionsQueryTests(unittest.TestCase):
    def test_all_dashboard_queries_filter_champions(self):
        seasons = [("CL", "2025"), ("PL", "2025"), ("PL", "2026")]

        def respond(request):
            params = request.url.params
            self.assertEqual(params.get("competition_code"), "eq.CL")
            if params["select"] == "season":
                latest = max(season for code, season in seasons if f"eq.{code}" == params["competition_code"])
                return httpx.Response(200, json=[{"season": latest}])
            self.assertEqual(params["season"], "eq.2025")
            return httpx.Response(200, json=[])

        with httpx.Client(transport=httpx.MockTransport(respond)) as http:
            db = SyncPostgrestClient("https://example.invalid", http_client=http)
            with patch("cl_stats.services.stage_matches.get_supabase_client", return_value=db):
                season = get_latest_season()
                self.assertEqual(season, "2025")
                self.assertEqual(get_current_standings(season), [])
                self.assertEqual(get_stage_matches(season, "FINAL"), [])
