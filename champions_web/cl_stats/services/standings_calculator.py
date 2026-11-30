from cl_stats.models.match import Match
from cl_stats.models.standing import TeamStanding


def _get_or_create(
    standings: dict[int, TeamStanding],
    team_id: int,
    team_name: str,
    team_crest: str | None,
) -> TeamStanding:
    if team_id not in standings:
        standings[team_id] = TeamStanding(
            team_id=team_id,
            team_name=team_name,
            team_crest=team_crest,
        )
    return standings[team_id]


def calculate_standings(matches: list[Match]) -> list[TeamStanding]:
    """Calcula la clasificación a partir de partidos finalizados con marcador completo."""
    standings: dict[int, TeamStanding] = {}

    for match in matches:
        if match.status != "FINISHED" or match.home_score is None or match.away_score is None:
            continue

        home_standing = _get_or_create(
            standings=standings,
            team_id=match.home_team_id,
            team_name=match.home_team_name,
            team_crest=match.home_team_crest,
        )
        away_standing = _get_or_create(
            standings=standings,
            team_id=match.away_team_id,
            team_name=match.away_team_name,
            team_crest=match.away_team_crest,
        )

        home_standing.played += 1
        away_standing.played += 1

        home_standing.goals_for += match.home_score
        home_standing.goals_against += match.away_score

        away_standing.goals_for += match.away_score
        away_standing.goals_against += match.home_score

        if match.home_score > match.away_score:
            home_standing.won += 1
            home_standing.points += 3
            away_standing.lost += 1

        elif match.away_score > match.home_score:
            away_standing.won += 1
            away_standing.points += 3
            home_standing.lost += 1

        else:
            home_standing.drawn += 1
            home_standing.points += 1

            away_standing.drawn += 1
            away_standing.points += 1

    return sorted(
        standings.values(),
        key=lambda team: (
            team.points,
            team.goal_difference,
            team.goals_for,
            team.won,
        ),
        reverse=True,
    )
