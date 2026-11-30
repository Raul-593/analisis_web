import logging

from data_pipeline.football_data_client import get_champions_league_matches
from data_pipeline.supabase_client import upsert_matches
from data_pipeline.transform import PendingTeamError, transform_to_match

logger = logging.getLogger(__name__)


def sync_matches() -> None:
    """Valida el lote antes de guardar los partidos con equipos confirmados."""
    raw_matches = get_champions_league_matches()
    matches = []
    for raw_match in raw_matches:
        match_id = raw_match.get("id", "sin ID")
        try:
            match = transform_to_match(raw_match)
        except PendingTeamError as error:
            logger.warning("Partido %s pendiente: %s", match_id, error)
            continue
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"Partido {match_id} no válido: {error}") from error
        matches.append(match)

    upsert_matches(matches)
    print(f"Partidos guardados: {len(matches)}. Pendientes: {len(raw_matches) - len(matches)}.")


if __name__ == "__main__":
    sync_matches()
