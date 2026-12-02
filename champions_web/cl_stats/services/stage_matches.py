from datetime import datetime, timezone

from cl_stats.models.match import Match
from cl_stats.models.table_rows import MatchRow, StandingRow
from cl_stats.services.standings_calculator import calculate_standings
from data_pipeline.supabase_client import get_supabase_client


LEAGUE_STAGE = "LEAGUE_STAGE"
STAGES = {
    LEAGUE_STAGE: "Fase de grupos",
    "PLAYOFFS": "Play OFF",
    "LAST_16": "Octavos de final",
    "QUARTER_FINALS": "Cuartos de final",
    "SEMI_FINALS": "Semifinales",
    "FINAL": "Final",
}

STATUS_LABELS = {
    "SCHEDULED": "Programado",
    "TIMED": "Programado",
    "IN_PLAY": "En juego",
    "PAUSED": "Descanso",
    "FINISHED": "Finalizado",
    "SUSPENDED": "Suspendido",
    "POSTPONED": "Aplazado",
    "CANCELLED": "Cancelado",
    "AWARDED": "Adjudicado",
}


def get_latest_season() -> str | None:
    response = (
        get_supabase_client().table("matches").select("season")
        .eq("competition_code", "CL")
        .order("season", desc=True).limit(1).execute()
    )
    return response.data[0]["season"] if response.data else None


def get_current_standings(season: str | None = None) -> list[StandingRow]:
    season = season or get_latest_season()
    if not season:
        return []

    response = (
        get_supabase_client().table("matches")
        .select("*")
        .eq("competition_code", "CL")
        .eq("season", season)
        .eq("stage", LEAGUE_STAGE)
        .eq("status", "FINISHED")
        .execute()
    )
    matches = [Match.model_validate(row) for row in (response.data or [])]
    return [
        StandingRow(
            team_id=team.team_id,
            team_name=team.team_name,
            team_crest=team.team_crest,
            played=team.played,
            won=team.won,
            drawn=team.drawn,
            lost=team.lost,
            goals_for=team.goals_for,
            goals_against=team.goals_against,
            goal_difference=team.goal_difference,
            points=team.points,
        )
        for team in calculate_standings(matches)
    ]


def get_stage_matches(season: str, stage: str) -> list[MatchRow]:
    response = (
        get_supabase_client().table("matches")
        .select("utc_date,home_team_name,away_team_name,home_score,away_score,status")
        .eq("competition_code", "CL")
        .eq("season", season).eq("stage", stage)
        .order("utc_date").order("id").execute()
    )
    matches = []
    for row in response.data or []:
        # Supabase también devuelve utc_date sin sufijo de zona horaria.
        kickoff = datetime.fromisoformat(row["utc_date"])
        if kickoff.tzinfo is not None:
            kickoff = kickoff.astimezone(timezone.utc)
        home_score, away_score = row["home_score"], row["away_score"]
        score = "—"
        if home_score is not None and away_score is not None:
            score = f"{home_score} – {away_score}"
        matches.append(MatchRow(
            date=kickoff.strftime("%d/%m/%Y %H:%M"),
            home=row["home_team_name"] or "Por definir",
            away=row["away_team_name"] or "Por definir",
            score=score,
            status=STATUS_LABELS.get(row["status"], row["status"]),
        ))
    return matches
