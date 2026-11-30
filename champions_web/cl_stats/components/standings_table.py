import reflex as rx

from cl_stats.models.table_rows import StandingRow
from cl_stats.states.standings_state import StandingsState


_STAT_COLUMNS = (
    ("Puntos", "points"),
    ("PJ", "played"),
    ("PG", "won"),
    ("PE", "drawn"),
    ("PP", "lost"),
    ("GF", "goals_for"),
    ("GC", "goals_against"),
    ("DF", "goal_difference"),
)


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
    return rx.el.tr(
        rx.el.td(index + 1, border_left=_position_border(index)),
        rx.el.th(
            rx.hstack(
                rx.cond(
                    standing["team_crest"],
                    rx.el.img(src=standing["team_crest"], width=20, height=20, alt="", loading="lazy"),
                ),
                rx.el.span(standing["team_name"]),
                align="center",
            ),
            scope="row",
        ),
        *(rx.el.td(standing[field]) for _, field in _STAT_COLUMNS),
    )


def standings_table() -> rx.Component:
    return rx.box(
        rx.text("Desplaza la tabla para ver todas las estadísticas.", class_name="scroll-hint"),
        rx.box(
            rx.el.table(
                rx.el.thead(
                    rx.el.tr(
                        *(rx.el.th(label, scope="col") for label in ("Pos", "Equipo")),
                        *(rx.el.th(label, scope="col") for label, _ in _STAT_COLUMNS),
                    ),
                ),
                rx.el.tbody(rx.foreach(StandingsState.standings, _standings_row)),
                aria_label="Clasificación de equipos",
                class_name="data-table standings",
            ),
            role="region",
            aria_label="Tabla de posiciones desplazable",
            tab_index=0,
            class_name="table-scroll",
        ),
    )
