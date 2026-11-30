import reflex as rx
from cl_stats.pages.standings import standings_page


app = rx.App(
    html_lang="es",
    stylesheets=["/dashboard.css"],
    head_components=[rx.el.link(rel="icon", href="/logo.ico", type="image/x-icon")],
)
app.add_page(standings_page, route="/", title="Pitch Metrics", image="/logo.ico")
