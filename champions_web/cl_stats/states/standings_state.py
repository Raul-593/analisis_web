import logging

import reflex as rx

from cl_stats.models.table_rows import MatchRow, StandingRow
from cl_stats.services.stage_matches import (
    LEAGUE_STAGE,
    STAGES,
    get_current_standings,
    get_latest_season,
    get_stage_matches,
)

class StandingsState(rx.State):
    selected_stage: str = LEAGUE_STAGE
    _season: str | None = None
    standings: list[StandingRow] = []
    matches: list[MatchRow] = []
    is_loading: bool = True
    error_message: str = ""
    
    @rx.event
    def select_stage(self, stage: str):
        if stage not in STAGES:
            return
        self.selected_stage = stage
        self.is_loading = True
        self.error_message = ""
        self.standings = []
        self.matches = []
        yield

        try:
            self._season = self._season or get_latest_season()
            if self._season:
                if stage == LEAGUE_STAGE:
                    self.standings = get_current_standings(self._season)
                else:
                    self.matches = get_stage_matches(self._season, stage)
        except Exception:
            logging.getLogger(__name__).exception("Error al cargar la etapa %s", stage)
            self.error_message = "No se pudo cargar la etapa. Vuelve a seleccionarla para reintentar."
        finally:
            self.is_loading = False
