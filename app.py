import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import pandas as pd

# === Cargar datos ===
file_path = "BASE_DE_DATOS_DE_PRODUCCION_ANUARIO_2024.xlsx"
df = pd.read_excel(file_path, sheet_name="2024")

# === Inicializar la app ===
app = dash.Dash(__name__)

# === Layout ===
app.layout = html.Div([
    html.H1("Dashboard Diagnóstico Producción Acuícola 2024", style={"textAlign": "center"}),

    # Filtros
    html.Div([
        html.Label("Estado:"),
        dcc.Dropdown(
            id="filtro-estado",
            options=[{"label": "Todos", "value": "Todos"}] +
                    [{"label": e, "value": e} for e in df["ENTIDAD"].unique()],
            value="Todos"
        ),

        html.Label("Especie:"),
        dcc.Dropdown(
            id="filtro-especie",
            options=[{"label": "Todas", "value": "Todas"}] +
                    [{"label": e, "value": e} for e in df["NOMBRE PRINCIPAL ESPECIE"].unique()],
            value="Todas"
        ),

        html.Label("Origen:"),
        dcc.Dropdown(
            id="filtro-origen",
            options=[{"label": "Todos", "value": "Todos"}] +
                    [{"label": o, "value": o} for o in df["ORIGEN"].unique()],
            value="Todos"
        )
    ], style={"width": "30%", "display": "inline-block", "verticalAlign": "top"}),

    # Gráficas
    html.Div([
        dcc.Graph(id="grafico-especies"),
        dcc.Graph(id="grafico-estados"),
        dcc.Graph(id="grafico-origen"),
        dcc.Graph(id="grafico-mensual")
    ], style={"width": "65%", "display": "inline-block"})
])

# === Callbacks ===
@app.callback(
    [Output("grafico-especies", "figure"),
     Output("grafico-estados", "figure"),
     Output("grafico-origen", "figure"),
     Output("grafico-mensual", "figure")],
    [Input("filtro-estado", "value"),
     Input("filtro-especie", "value"),
     Input("filtro-origen", "value")]
)
def actualizar_dashboard(estado, especie, origen):
    df_filtrado = df.copy()
    if estado != "Todos":
        df_filtrado = df_filtrado[df_filtrado["ENTIDAD"] == estado]
    if especie != "Todas":
        df_filtrado = df_filtrado[df_filtrado["NOMBRE PRINCIPAL ESPECIE"] == especie]
    if origen != "Todos":
        df_filtrado = df_filtrado[df_filtrado["ORIGEN"] == origen]

    # Top especies
    top_especies = df_filtrado.groupby("NOMBRE PRINCIPAL ESPECIE")["PESO VIVO (KG)"].sum().sort_values(ascending=False).head(10)
    fig_especies = px.bar(top_especies, x=top_especies.index, y=top_especies.values, labels={"x":"Especie","y":"Toneladas"}, title="Top 10 Especies")

    # Top estados
    top_estados = df_filtrado.groupby("ENTIDAD")["PESO VIVO (KG)"].sum().sort_values(ascending=False).head(10)
    fig_estados = px.bar(top_estados, x=top_estados.index, y=top_estados.values, labels={"x":"Estado","y":"Toneladas"}, title="Top 10 Estados")

    # Origen
    fig_origen = px.pie(df_filtrado, values="PESO VIVO (KG)", names="ORIGEN", title="Origen Producción 2024")

    # Producción mensual
    mensual = df_filtrado.groupby("MES")["PESO VIVO (KG)"].sum().reset_index()
    fig_mensual = px.line(mensual, x="MES", y="PESO VIVO (KG)", markers=True, title="Producción mensual")

    return fig_especies, fig_estados, fig_origen, fig_mensual

# === Ejecutar servidor ===
if __name__ == "__main__":
    app.run_server(debug=True)
