from functools import cache

from supabase import Client, create_client

from cl_stats.models.match import Match
from data_pipeline.config import require_env


@cache
def get_supabase_client() -> Client:
    return create_client(require_env("SUPABASE_URL"), require_env("SUPABASE_KEY"))


def upsert_matches(matches: list[Match]) -> None:
    if not matches:
        return
    
    matches_data = [
        match.model_dump(mode="json")
        for match in matches
    ]
    
    response = get_supabase_client().table("matches").upsert(matches_data).execute()
    
    if getattr(response, "error", None):
        raise RuntimeError(
            f"Error al guardar los partidos: {response.error}"
        )
