import unittest
from datetime import datetime, timezone

from cl_stats.models.match import Match
from cl_stats.models.standing import TeamStanding
from cl_stats.services.standings_calculator import calculate_standings


def match(
    home: int,
    away: int,
    home_score: int | None,
    away_score: int | None,
    *,
    status: str = "FINISHED",
) -> Match:
    return Match(
        id=home * 100 + away,
        season="2025",
        utc_date=datetime(2025, 10, 1, tzinfo=timezone.utc),
        home_team_id=home,
        home_team_name=f"Equipo {home}",
        away_team_id=away,
        away_team_name=f"Equipo {away}",
        home_score=home_score,
        away_score=away_score,
        status=status,
    )


class StandingsCalculatorTests(unittest.TestCase):
    def test_accumulates_home_and_away_wins_for_the_same_team(self):
        standings = calculate_standings([match(1, 2, 2, 1), match(2, 1, 0, 3)])

        self.assertEqual(standings, [
            TeamStanding(team_id=1, team_name="Equipo 1", played=2, won=2,
                         goals_for=5, goals_against=1, points=6),
            TeamStanding(team_id=2, team_name="Equipo 2", played=2, lost=2,
                         goals_for=1, goals_against=5),
        ])

    def test_scoreless_draw_awards_one_point_to_each_team(self):
        standings = calculate_standings([match(1, 2, 0, 0)])

        self.assertCountEqual(standings, [
            TeamStanding(team_id=1, team_name="Equipo 1", played=1, drawn=1, points=1),
            TeamStanding(team_id=2, team_name="Equipo 2", played=1, drawn=1, points=1),
        ])

    def test_ignores_unfinished_matches_and_incomplete_scores(self):
        for ignored in (
            match(1, 2, 2, 0, status="IN_PLAY"),
            match(1, 2, None, 0),
            match(1, 2, 0, None),
        ):
            with self.subTest(status=ignored.status, score=(ignored.home_score, ignored.away_score)):
                self.assertEqual(calculate_standings([ignored]), [])

    def test_ranking_criteria_in_priority_order(self):
        # En cada caso el equipo 2 debe superar al 1, que aparece primero.
        cases = {
            "puntos antes que diferencia": [
                match(1, 3, 4, 0), match(2, 4, 1, 0), match(2, 5, 0, 0),
            ],
            "diferencia antes que goles a favor": [match(1, 3, 4, 3), match(2, 4, 2, 0)],
            "goles a favor con igual diferencia": [match(1, 3, 1, 0), match(2, 4, 2, 1)],
            "victorias con iguales puntos, diferencia y goles": [
                match(1, 3, 1, 1), match(1, 4, 0, 0), match(1, 5, 0, 0),
                match(2, 3, 1, 0), match(2, 4, 0, 1),
            ],
        }
        for criterion, matches in cases.items():
            with self.subTest(criterion=criterion):
                order = [team.team_id for team in calculate_standings(matches)]
                self.assertLess(order.index(2), order.index(1))
