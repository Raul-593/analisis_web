import argparse
import logging

from data_pipeline.football_data_client import get_competition_matches
from data_pipeline.supabase_client import upsert_matches
from data_pipeline.transform import PendingTeamError, transform_to_match

logger = logging.getLogger(__name__)


def sync_matches() -> None:
    for competition_code in ("CL", "PL"):
        _sync_competition(competition_code)


def _sync_competition(competition_code: str) -> None:
    """Valida el lote antes de guardar los partidos con equipos confirmados."""
    raw_matches = get_competition_matches(competition_code)
    matches = []
    for raw_match in raw_matches:
        match_id = raw_match.get("id", "sin ID")
        try:
            match = transform_to_match(raw_match, competition_code)
        except PendingTeamError as error:
            logger.warning("%s: partido %s pendiente: %s", competition_code, match_id, error)
            continue
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"{competition_code}: partido {match_id} no válido: {error}") from error
        matches.append(match)

    upsert_matches(matches)
    print(f"{competition_code}: partidos guardados: {len(matches)}. Pendientes: {len(raw_matches) - len(matches)}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Actualiza los partidos en Supabase.")
    parser.add_argument("--competition", choices=("CL", "PL"), help="Actualizar solo esta competición.")
    competition = parser.parse_args().competition
    if competition:
        _sync_competition(competition)
    else:
        sync_matches()
