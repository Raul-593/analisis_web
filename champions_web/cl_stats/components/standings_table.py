import reflex as rx

from cl_stats.models.table_rows import StandingRow
from cl_stats.states.standings_state import StandingsState


_STAT_COLUMNS = (
    ("PJ", "played"),
    ("PG", "won"),
    ("PE", "drawn"),
    ("PP", "lost"),
    ("GF", "goals_for"),
    ("GC", "goals_against"),
    ("DF", "goal_difference"),
    ("Puntos", "points"),
)
_STAT_CELL_PROPS = {"text_align": "center", "width": "1%", "white_space": "nowrap"}


def _position_border(index: rx.Var[int]) -> rx.Var[str]:
    return rx.cond(
        index < 8,
        "4px solid #22c55e",
        rx.cond(
            index < 24,
            "4px solid #eab308",
            "4px solid transparent",
        ),
    )


def _standings_row(standing: StandingRow, index: rx.Var[int]) -> rx.Component:
    return rx.table.row(
        rx.table.cell(index + 1, width="1%", white_space="nowrap"),
        rx.table.cell(
            rx.hstack(
                rx.cond(
                    standing["team_crest"],
                    rx.image(src=standing["team_crest"], width="20px", height="20px", alt=""),
                ),
                rx.text(standing["team_name"]),
            )
        ),
        *(rx.table.cell(standing[field], **_STAT_CELL_PROPS) for _, field in _STAT_COLUMNS),
        style={"border_left": _position_border(index)},
    )


def standings_table() -> rx.Component:
    return rx.table.root(
        rx.table.header(
            rx.table.row(
                rx.table.column_header_cell("Pos", width="1%", white_space="nowrap"),
                rx.table.column_header_cell("Equipo"),
                *(
                    rx.table.column_header_cell(label, **_STAT_CELL_PROPS)
                    for label, _ in _STAT_COLUMNS
                ),
            ),
        ),
        rx.table.body(rx.foreach(StandingsState.standings, _standings_row)),
    )
