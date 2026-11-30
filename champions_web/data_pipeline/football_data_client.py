import requests

from data_pipeline.config import require_env

BASE_URL = "https://api.football-data.org/v4"
REQUEST_TIMEOUT_SECONDS = 15


def get_champions_league_matches() -> list[dict]:
    """Descarga los partidos de la Champions League."""
    url = f"{BASE_URL}/competitions/CL/matches"
    headers = {"X-Auth-Token": require_env("FOOTBALL_DATA_API_KEY")}
    response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS)
    response.raise_for_status()

    matches = response.json()["matches"]
    if not isinstance(matches, list) or not all(isinstance(match, dict) for match in matches):
        raise ValueError("Football-Data no devolvió una lista de partidos válida")
    return matches
