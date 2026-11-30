import reflex as rx

from cl_stats.models.table_rows import MatchRow
from cl_stats.states.standings_state import StandingsState


def _match_row(match: MatchRow) -> rx.Component:
    return rx.table.row(
        rx.table.cell(match["date"], white_space="nowrap"),
        rx.table.cell(match["home"]),
        rx.table.cell(match["score"], white_space="nowrap", text_align="center"),
        rx.table.cell(match["away"]),
        rx.table.cell(match["status"]),
    )


def matches_table() -> rx.Component:
    return rx.table.root(
        rx.table.header(
            rx.table.row(
                rx.table.column_header_cell("Fecha (UTC)"),
                rx.table.column_header_cell("Local"),
                rx.table.column_header_cell("Marcador"),
                rx.table.column_header_cell("Visitante"),
                rx.table.column_header_cell("Estado"),
            )
        ),
        rx.table.body(rx.foreach(StandingsState.matches, _match_row)),
        style={"& table": {"border_collapse": "separate", "border_spacing": "0 8px"}},
    )
