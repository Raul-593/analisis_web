import reflex as rx

from cl_stats.models.table_rows import MatchRow
from cl_stats.states.standings_state import StandingsState


def _match_row(match: MatchRow) -> rx.Component:
    return rx.el.tr(
        rx.el.td(match["date"], rx.el.span(" UTC", class_name="mobile-zone"), class_name="match-date", role="cell"),
        rx.el.td(match["home"], class_name="match-home", role="cell"),
        rx.el.td(match["score"], class_name="match-score", role="cell"),
        rx.el.td(match["away"], class_name="match-away", role="cell"),
        rx.el.td(match["status"], class_name="match-status", role="cell"),
        role="row",
    )


def matches_table() -> rx.Component:
    return rx.el.table(
        rx.el.thead(
            rx.el.tr(
                *(
                    rx.el.th(label, scope="col", role="columnheader")
                    for label in ("Fecha (UTC)", "Local", "Marcador", "Visitante", "Estado")
                ),
                role="row",
            ),
            role="rowgroup",
        ),
        rx.el.tbody(rx.foreach(StandingsState.matches, _match_row), role="rowgroup"),
        role="table",
        aria_label="Partidos de la etapa",
        class_name="data-table matches",
    )
