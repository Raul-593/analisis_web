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
    icon, _ = _STAGE_DETAILS[stage]
    selected = StandingsState.selected_stage == stage
    return rx.el.button(
        rx.icon(icon, size=18, aria_hidden=True),
        rx.el.span(label),
        type="button",
        on_click=StandingsState.select_stage(stage),
        aria_pressed=selected,
        class_name="stage-option",
    )


def stage_selector() -> rx.Component:
    return rx.el.nav(
        *[_stage_option(stage, label) for stage, label in STAGES.items()],
        aria_label="Etapas de la Champions League",
        class_name="stage-selector",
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
    descriptions = {stage: details[1] for stage, details in _STAGE_DETAILS.items()}
    return rx.box(
        rx.el.a("Saltar a los resultados", href="#resultados", class_name="skip-link"),
        rx.el.header(
            rx.el.p("Champions League", translate="no", class_name="competition"),
            rx.heading("Pitch Metrics", as_="h1", size="8", translate="no"),
            class_name="dashboard-header",
        ),
        rx.box(
            stage_selector(),
            rx.el.main(
                rx.heading(rx.cond(is_league, "Tabla de posiciones", stage_name), as_="h2", size="6"),
                rx.text(rx.Var.create(descriptions)[StandingsState.selected_stage], class_name="stage-description"),
                rx.cond(
                    StandingsState.is_loading,
                    rx.text("Cargando…", role="status"),
                    rx.cond(
                        StandingsState.error_message != "",
                        rx.text(StandingsState.error_message, role="alert", color=rx.color("red", 11)),
                        rx.cond(is_league, league_content, knockout_content),
                    ),
                ),
                id="resultados",
                tab_index=-1,
                class_name="results",
            ),
            class_name="dashboard-layout",
        ),
        on_mount=StandingsState.select_stage(LEAGUE_STAGE),
        class_name="dashboard",
    )
