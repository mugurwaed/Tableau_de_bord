import dash
from dash import dcc, html, Input, Output, State
import plotly.express as px
import pandas as pd

# Charger dataset gapminder
df = px.data.gapminder()

# La colonne iso_alpha existe déjà dans gapminder → on l'utilise directement
# Vérification (optionnel) :
# print(df.head())

# Créer l’application Dash
app = dash.Dash(__name__, suppress_callback_exceptions=True)
app.title = "Tableau de bord statistique"

# ------------------- HEADER & FOOTER -------------------

navbar = html.Div([
    dcc.Link("🌍 PIB", href="/", className="nav-link"),
    dcc.Link("👥 Population", href="/population", className="nav-link"),
    dcc.Link("❤️ Espérance de vie", href="/lifeexp", className="nav-link"),
    dcc.Link("📑 Comparaison", href="/compare", className="nav-link"),
], className="navbar")

footer = html.Div("© 2025 - Tableau de bord statistique | Réalisé par MUGURWA Edouard",
                  className="footer")

app.layout = html.Div([
    html.Div([
        html.H1("📊 Tableau de bord interactif des indicateurs statistiques",
                className="main-title"),
        navbar
    ], className="header"),  
    
    dcc.Location(id="url"),
    html.Div(id="page-content", className="page-container"),
    footer
])

# ------------------- PAGES -------------------

def layout_pib():
    latest_year = df["year"].max()
    dff_map = df[df["year"] == latest_year]
    fig_map = px.choropleth(
        dff_map, 
        locations="iso_alpha",   # ✅ utilisation des codes ISO-3
        color="gdpPercap", 
        hover_name="country",
        color_continuous_scale="plasma",
        title=f"🗺️ Carte mondiale du PIB par habitant ({latest_year})"
    )
    return html.Div([
        html.H2("📊 PIB par habitant", className="title"),
        dcc.Dropdown(
            id='pib-country',
            options=[{'label': c, 'value': c} for c in df['country'].unique()],
            value='France',
            className="dropdown"
        ),
        dcc.RangeSlider(
            id='pib-years',
            min=df["year"].min(),
            max=df["year"].max(),
            value=[1970, 2000],
            marks={str(y): str(y) for y in range(1952, 2010, 8)},
            step=1
        ),
        dcc.Graph(id="pib-graph"),
        html.Div(id="pib-ind"),
        html.Button("⬇️ Exporter en CSV", id="export-pib", className="button"),
        dcc.Download(id="download-pib"),
        dcc.Graph(figure=fig_map, className="graph")
    ])

def layout_population():
    return html.Div([
        html.H2("👥 Population", className="title"),
        dcc.Dropdown(
            id='pop-country',
            options=[{'label': c, 'value': c} for c in df['country'].unique()],
            value='India',
            className="dropdown"
        ),
        dcc.RangeSlider(
            id='pop-years',
            min=df["year"].min(),
            max=df["year"].max(),
            value=[1960, 2000],
            marks={str(y): str(y) for y in range(1952, 2010, 8)},
            step=1
        ),
        dcc.Graph(id="pop-graph"),
        html.Div(id="pop-ind"),
        html.Button("⬇️ Exporter en CSV", id="export-pop", className="button"),
        dcc.Download(id="download-pop")
    ])

def layout_lifeexp():
    return html.Div([
        html.H2("❤️ Espérance de vie", className="title"),
        dcc.Dropdown(
            id='life-country',
            options=[{'label': c, 'value': c} for c in df['country'].unique()],
            value='Japan',
            className="dropdown"
        ),
        dcc.RangeSlider(
            id='life-years',
            min=df["year"].min(),
            max=df["year"].max(),
            value=[1960, 2000],
            marks={str(y): str(y) for y in range(1952, 2010, 8)},
            step=1
        ),
        dcc.Graph(id="life-graph"),
        html.Div(id="life-ind"),
        html.Button("⬇️ Exporter en CSV", id="export-life", className="button"),
        dcc.Download(id="download-life")
    ])

def layout_compare():
    return html.Div([
        html.H2("📑 Comparaison de deux pays", className="title"),
        dcc.Dropdown(
            id="compare-countries",
            options=[{"label": c, "value": c} for c in df["country"].unique()],
            value=["France", "Germany"],
            multi=True,
            className="dropdown"
        ),
        dcc.Dropdown(
            id="compare-variable",
            options=[
                {"label": "PIB par habitant", "value": "gdpPercap"},
                {"label": "Population", "value": "pop"},
                {"label": "Espérance de vie", "value": "lifeExp"}
            ],
            value="gdpPercap",
            className="dropdown"
        ),
        dcc.Graph(id="compare-graph")
    ])

# ------------------- CALLBACKS -------------------

@app.callback(Output("page-content", "children"), Input("url", "pathname"))
def display_page(pathname):
    if pathname == "/population":
        return layout_population()
    elif pathname == "/lifeexp":
        return layout_lifeexp()
    elif pathname == "/compare":
        return layout_compare()
    else:
        return layout_pib()

# PIB
@app.callback(
    Output("pib-graph", "figure"),
    Output("pib-ind", "children"),
    Input("pib-country", "value"),
    Input("pib-years", "value")
)
def update_pib(country, years):
    dff = df[(df['country'] == country) & (df["year"].between(years[0], years[1]))]
    fig = px.line(dff, x="year", y="gdpPercap",
                  title=f"Évolution du PIB par habitant - {country}",
                  markers=True, template="plotly_dark")
    ind = html.Div(f"PIB moyen ({years[0]}-{years[1]}) : {dff['gdpPercap'].mean():,.0f} $/habitant",
                   className="card")
    return fig, ind

@app.callback(
    Output("download-pib", "data"),
    Input("export-pib", "n_clicks"),
    State("pib-country", "value"),
    prevent_initial_call=True
)
def export_pib(n_clicks, country):
    dff = df[df["country"] == country]
    return dcc.send_data_frame(dff.to_csv, f"{country}_PIB.csv")

# Population
@app.callback(
    Output("pop-graph", "figure"),
    Output("pop-ind", "children"),
    Input("pop-country", "value"),
    Input("pop-years", "value")
)
def update_pop(country, years):
    dff = df[(df['country'] == country) & (df["year"].between(years[0], years[1]))]
    fig = px.area(dff, x="year", y="pop",
                  title=f"Évolution de la population - {country}",
                  template="plotly_dark")
    ind = html.Div(f"Population max ({years[0]}-{years[1]}) : {dff['pop'].max():,}",
                   className="card")
    return fig, ind

@app.callback(
    Output("download-pop", "data"),
    Input("export-pop", "n_clicks"),
    State("pop-country", "value"),
    prevent_initial_call=True
)
def export_pop(n_clicks, country):
    dff = df[df["country"] == country]
    return dcc.send_data_frame(dff.to_csv, f"{country}_Population.csv")

# Life Expectancy
@app.callback(
    Output("life-graph", "figure"),
    Output("life-ind", "children"),
    Input("life-country", "value"),
    Input("life-years", "value")
)
def update_life(country, years):
    dff = df[(df['country'] == country) & (df["year"].between(years[0], years[1]))]
    fig = px.line(dff, x="year", y="lifeExp",
                  title=f"Évolution de l’espérance de vie - {country}",
                  markers=True, template="plotly_dark")
    ind = html.Div(f"Espérance de vie moyenne ({years[0]}-{years[1]}) : {dff['lifeExp'].mean():.1f} ans",
                   className="card")
    return fig, ind

@app.callback(
    Output("download-life", "data"),
    Input("export-life", "n_clicks"),
    State("life-country", "value"),
    prevent_initial_call=True
)
def export_life(n_clicks, country):
    dff = df[df["country"] == country]
    return dcc.send_data_frame(dff.to_csv, f"{country}_LifeExp.csv")

# Comparaison
@app.callback(
    Output("compare-graph", "figure"),
    Input("compare-countries", "value"),
    Input("compare-variable", "value")
)
def update_compare(countries, variable):
    dff = df[df["country"].isin(countries)]
    fig = px.line(dff, x="year", y=variable, color="country",
                  title=f"Comparaison : {variable}",
                  markers=True)
    return fig

# ------------------- LANCER APP -------------------
if __name__ == "__main__":
    app.run(debug=True)
