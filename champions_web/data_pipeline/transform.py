from cl_stats.models.match import Match


class PendingTeamError(ValueError):
    """Un partido programado aún no tiene ambos participantes confirmados."""


def _get_team(data: dict, side: str) -> dict:
    team = data.get(side)
    if team is not None and not isinstance(team, dict):
        raise ValueError(f"Formato de equipo no válido en {side}")
    if team is None or team.get("id") is None or not team.get("name"):
        message = f"Falta el identificador o el nombre de {side}"
        if data["status"] in ("SCHEDULED", "TIMED"):
            raise PendingTeamError(message)
        raise ValueError(message)
    return team


def transform_to_match(data: dict, competition_code: str = "CL") -> Match:
    competition = data.get("competition")
    if competition is not None:
        if not isinstance(competition, dict):
            raise ValueError("Formato de competición no válido")
        if competition.get("code", competition_code) != competition_code:
            raise ValueError(f"El código de competición no coincide con {competition_code}")
    home_team = _get_team(data, "homeTeam")
    away_team = _get_team(data, "awayTeam")
    score = data.get("score")
    if score is not None and not isinstance(score, dict):
        raise ValueError("Formato de marcador no válido en score")
    full_time = score.get("fullTime") if score else None
    if full_time is None:
        full_time = {}
    elif not isinstance(full_time, dict):
        raise ValueError("Formato de marcador no válido en fullTime")
    start_date = data["season"]["startDate"]
    
    match_data = {
        "id": data["id"],
        "competition_code": competition_code,
        "utc_date": data["utcDate"],
        "status": data["status"],
        "matchday": data.get("matchday"),
        "stage": data.get("stage"),
        "group_name": data.get("group"),
        "season": start_date[:4],
        "home_team_id": home_team["id"],
        "home_team_name": home_team["name"],
        "home_team_short_name": home_team.get("shortName"),
        "home_team_tla": home_team.get("tla"),
        "home_team_crest": home_team.get("crest"),
        "away_team_id": away_team["id"],
        "away_team_name": away_team["name"],
        "away_team_short_name": away_team.get("shortName"),
        "away_team_tla": away_team.get("tla"),
        "away_team_crest": away_team.get("crest"),
        "home_score": full_time.get("home"),
        "away_score": full_time.get("away"),
        "last_updated": data.get("lastUpdated")
    }
    return Match.model_validate(match_data)
