import requests

from data_pipeline.config import require_env

BASE_URL = "https://api.football-data.org/v4"
REQUEST_TIMEOUT_SECONDS = 15


def get_competition_matches(competition_code: str) -> list[dict]:
    """Descarga los partidos de la competición indicada."""
    url = f"{BASE_URL}/competitions/{competition_code}/matches"
    headers = {"X-Auth-Token": require_env("FOOTBALL_DATA_API_KEY")}
    response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS)
    response.raise_for_status()

    matches = response.json()["matches"]
    if not isinstance(matches, list) or not all(isinstance(match, dict) for match in matches):
        raise ValueError("Football-Data no devolvió una lista de partidos válida")
    return matches


def get_champions_league_matches() -> list[dict]:
    return get_competition_matches("CL")
