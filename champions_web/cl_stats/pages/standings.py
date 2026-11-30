import reflex as rx

from cl_stats.components.matches_table import matches_table
from cl_stats.components.standings_table import standings_table
from cl_stats.services.stage_matches import LEAGUE_STAGE, STAGES
from cl_stats.states.standings_state import StandingsState


_STAGE_DETAILS = {
    LEAGUE_STAGE: ("table", "Consulta la clasificación de los equipos por puntos y diferencia de goles."),
    "PLAYOFFS": ("shuffle", "Sigue los cruces que deciden el pase a octavos de final."),
    "LAST_16": ("git-branch", "Consulta los partidos de los dieciséis equipos que siguen en competición."),
    "QUARTER_FINALS": ("flag", "Sigue los cuatro cruces por un puesto en semifinales."),
    "SEMI_FINALS": ("medal", "Descubre qué dos equipos se disputarán el título."),
    "FINAL": ("trophy", "Consulta el partido que decide el campeón de la Champions League."),
}


def _stage_option(stage: str, label: str) -> rx.Component:
    icon, description = _STAGE_DETAILS[stage]
    selected = StandingsState.selected_stage == stage
    return rx.el.button(
        rx.flex(
            rx.icon(icon, size=16, aria_hidden=True),
            align="center",
            justify="center",
            width="30px",
            height="30px",
            flex_shrink="0",
            border_radius="8px",
            background_color=rx.color("gray", 3),
        ),
        rx.el.span(
            rx.el.span(label, line_height="30px", font_weight=rx.cond(selected, "600", "400")),
            rx.cond(
                selected,
                rx.el.span(description, line_height="1.5", color=rx.color("gray", 11)),
            ),
            display="flex",
            flex_direction="column",
            gap="6px",
        ),
        type="button",
        on_click=StandingsState.select_stage(stage),
        aria_pressed=selected,
        display="flex",
        align_items="flex-start",
        gap="16px",
        width="100%",
        padding=rx.breakpoints(initial="12px", sm="20px"),
        text_align="left",
        font_family="inherit",
        font_size="1rem",
        cursor="pointer",
        color=rx.cond(selected, rx.color("gray", 12), rx.color("gray", 11)),
        background_color=rx.cond(selected, rx.color("gray", 2), "transparent"),
        border="1px solid",
        border_color=rx.cond(selected, rx.color("gray", 4), "transparent"),
        border_radius="16px",
        _hover={"background_color": rx.color("gray", 2)},
        _focus_visible={"outline": f"2px solid {rx.color('gray', 10)}", "outline_offset": "2px"},
    )


def stage_selector() -> rx.Component:
    return rx.el.nav(
        *[_stage_option(stage, label) for stage, label in STAGES.items()],
        aria_label="Etapas de la Champions League",
        display="grid",
        grid_template_columns=rx.breakpoints(initial="repeat(2, minmax(0, 1fr))", sm="1fr"),
        align_content="start",
        align_items="start",
        gap="12px",
    )


def standings_page() -> rx.Component:
    is_league = StandingsState.selected_stage == LEAGUE_STAGE
    stage_name = rx.Var.create(STAGES)[StandingsState.selected_stage]
    league_content = rx.cond(
        StandingsState.standings.length() > 0,
        standings_table(),
        rx.text("Aún no hay resultados para calcular la clasificación."),
    )
    knockout_content = rx.cond(
        StandingsState.matches.length() > 0,
        matches_table(),
        rx.text("Aún no hay partidos publicados para esta etapa."),
    )
    return rx.el.main(
        stage_selector(),
        rx.box(
            rx.heading(
                rx.cond(is_league, "Tabla de posiciones", stage_name),
                margin_bottom="1em",
            ),
            rx.cond(
                StandingsState.is_loading,
                rx.text("Cargando..."),
                rx.cond(
                    StandingsState.error_message != "",
                    rx.text(StandingsState.error_message, color="red"),
                    rx.cond(is_league, league_content, knockout_content),
                ),
            ),
            min_width="0",
            overflow_x="auto",
        ),
        on_mount=StandingsState.select_stage(LEAGUE_STAGE),
        display="grid",
        grid_template_columns=rx.breakpoints(initial="minmax(0, 1fr)", sm="32% minmax(0, 1fr)"),
        column_gap="48px",
        row_gap="32px",
        padding=["1em", "2em"],
        max_width="1200px",
        margin="0 auto",
    )
