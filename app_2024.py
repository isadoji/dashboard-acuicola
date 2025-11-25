import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import pandas as pd

# === Custom Styles ===
BACKGROUND_COLOR = "#6299d0"  # Light blue-gray background
CARD_BACKGROUND = "#E0E9E8"   # White cards
TEXT_COLOR = "#0d0d0e"       # Dark blue text
ACCENT_COLOR = "#3498db"     # Blue accent

# === Cargar datos ===
try:
    file_path = "BASE_DE_DATOS_DE_PRODUCCION_ANUARIO_2024.xlsx"
    df = pd.read_excel(file_path, sheet_name="2024")
    print(f"✓ Datos cargados: {len(df)} registros")
except Exception as e:
    print(f"Error cargando datos: {e}")
    raise

# === Inicializar la app ===
app = dash.Dash(
    __name__,
    title="Producción Acuícola de México en 2024",
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}]
)

# === Layout ===
app.layout = html.Div([
    # Título principal
    html.H1("Producción Acuícola de México en 2024", 
            style={"textAlign": "center", "marginBottom": "30px", "color": TEXT_COLOR}),

    # Container para filtros y resumen (lado a lado)
    html.Div([
        # Panel de filtros (izquierda)
        html.Div([
            html.H3("Filtros", style={"color": TEXT_COLOR, "marginBottom": "20px"}),
            
            html.Label("Selecciona Estados:", style={"fontWeight": "bold", "color": TEXT_COLOR}),
            dcc.Dropdown(
                id="filtro-estado",
                options=[{"label": e, "value": e} for e in sorted(df["ENTIDAD"].unique())],
                value=[],
                multi=True,
                style={"marginBottom": "20px"}
            ),

            html.Label("Especie:", style={"fontWeight": "bold", "color": TEXT_COLOR}),
            dcc.Dropdown(
                id="filtro-especie",
                options=[{"label": "Todas", "value": "Todas"}] +
                        [{"label": e, "value": e} for e in sorted(df["NOMBRE PRINCIPAL ESPECIE"].unique())],
                value="Todas",
                style={"marginBottom": "20px"}
            ),

            html.Label("Origen:", style={"fontWeight": "bold", "color": TEXT_COLOR}),
            dcc.Dropdown(
                id="filtro-origen",
                options=[{"label": "Todos", "value": "Todos"}] +
                        [{"label": o, "value": o} for o in sorted(df["ORIGEN"].unique())],
                value="Todos",
                style={"marginBottom": "20px"}
            )
        ], style={
            "width": "45%",
            "display": "inline-block",
            "verticalAlign": "top",
            "padding": "20px",
            "backgroundColor": CARD_BACKGROUND,
            "borderRadius": "10px",
            "boxShadow": "0 2px 4px rgba(0,0,0,0.1)"
        }),

        # Panel de resumen (derecha)
        html.Div(id="resumen", style={
            "width": "45%",
            "display": "inline-block",
            "verticalAlign": "top",
            "marginLeft": "4%",
            "padding": "20px",
            "backgroundColor": CARD_BACKGROUND,
            "borderRadius": "10px",
            "boxShadow": "0 2px 4px rgba(0,0,0,0.1)",
            "minHeight": "300px"
        }),
    ], style={
        "width": "95%",
        "margin": "auto",
        "marginBottom": "30px"
    }),

    # Container para gráficas
    html.Div([
        # Primera fila de gráficas
        html.Div([
            html.Div([
                dcc.Graph(id="grafico-especies")
            ], style={"width": "48%", "display": "inline-block"}),
            
            html.Div([
                dcc.Graph(id="grafico-estados")
            ], style={"width": "48%", "display": "inline-block", "marginLeft": "4%"})
        ]),
        
        # Segunda fila de gráficas
        html.Div([
            html.Div([
                dcc.Graph(id="grafico-origen")
            ], style={"width": "48%", "display": "inline-block"}),
            
            html.Div([
                dcc.Graph(id="grafico-mensual")
            ], style={"width": "48%", "display": "inline-block", "marginLeft": "4%"})
        ], style={"marginTop": "20px"})
    ], style={
        "width": "95%",
        "margin": "auto",
        "backgroundColor": CARD_BACKGROUND,
        "padding": "20px",
        "borderRadius": "10px",
        "boxShadow": "0 2px 4px rgba(0,0,0,0.1)"
    })
], style={
    "backgroundColor": BACKGROUND_COLOR,
    "minHeight": "100vh",
    "padding": "20px",
    "fontFamily": "Arial, sans-serif"
})

# === Callbacks ===
@app.callback(
    [Output("resumen", "children"),
     Output("grafico-especies", "figure"),
     Output("grafico-estados", "figure"),
     Output("grafico-origen", "figure"),
     Output("grafico-mensual", "figure")],
    [Input("filtro-estado", "value"),
     Input("filtro-especie", "value"),
     Input("filtro-origen", "value")]
)
def actualizar_dashboard(estados, especie, origen):
    # Crear copia segura del DataFrame
    df_filtrado = df.copy()

    # Aplicar filtros
    if estados:
        df_filtrado = df_filtrado[df_filtrado["ENTIDAD"].isin(estados)]
    if especie != "Todas":
        df_filtrado = df_filtrado[df_filtrado["NOMBRE PRINCIPAL ESPECIE"] == especie]
    if origen != "Todos":
        df_filtrado = df_filtrado[df_filtrado["ORIGEN"] == origen]

    # === Resumen de estadísticas ===
    if not df_filtrado.empty:
        # Cálculos con agrupación segura
        produccion_total = df_filtrado["PESO VIVO (KG)"].sum()
        grupo_estados = df_filtrado.groupby(["ENTIDAD"], as_index=False)["PESO VIVO (KG)"].sum()
        produccion_promedio = grupo_estados["PESO VIVO (KG)"].mean()
        
        mayor_estado = grupo_estados.loc[grupo_estados["PESO VIVO (KG)"].idxmax(), "ENTIDAD"]
        mayor_valor = grupo_estados["PESO VIVO (KG)"].max()
        menor_estado = grupo_estados.loc[grupo_estados["PESO VIVO (KG)"].idxmin(), "ENTIDAD"]
        menor_valor = grupo_estados["PESO VIVO (KG)"].min()

        resumen = html.Div([
            html.H3("Resumen de Producción", style={"color": TEXT_COLOR}),
            html.Div([
                html.P(f"🔹 Producción total: {produccion_total:,.0f} kg"),
                html.P(f"🔹 Producción promedio: {produccion_promedio:,.0f} kg"),
                html.P(f"🔹 Mayor producción: {mayor_estado} ({mayor_valor:,.0f} kg)"),
                html.P(f"🔹 Menor producción: {menor_estado} ({menor_valor:,.0f} kg)")
            ], style={
                "backgroundColor": CARD_BACKGROUND,
                "padding": "15px",
                "borderRadius": "5px",
                "lineHeight": "1.5",
                "color": TEXT_COLOR
            })
        ])
    else:
        resumen = html.Div([
            html.H3("No hay datos disponibles",
                   style={"color": "#dc3545"})
        ])

    # === Gráficas ===
    # Top especies
    especies_grupo = df_filtrado.groupby(["NOMBRE PRINCIPAL ESPECIE"], as_index=False)["PESO VIVO (KG)"].sum()
    top_especies = especies_grupo.nlargest(10, "PESO VIVO (KG)")
    fig_especies = px.bar(
        top_especies,
        x="NOMBRE PRINCIPAL ESPECIE",
        y="PESO VIVO (KG)",
        labels={"NOMBRE PRINCIPAL ESPECIE": "Especie", "PESO VIVO (KG)": "Toneladas"},
        title="Top 10 Especies",
        color_discrete_sequence=[ACCENT_COLOR]
    )

    # Estados
    fig_estados = px.bar(
        grupo_estados,
        x="ENTIDAD",
        y="PESO VIVO (KG)",
        labels={"ENTIDAD": "Estado", "PESO VIVO (KG)": "Toneladas"},
        title="Producción por Estado",
        color_discrete_sequence=[ACCENT_COLOR]
    )

    # Origen
    origen_grupo = df_filtrado.groupby(["ENTIDAD", "ORIGEN"], as_index=False)["PESO VIVO (KG)"].sum()
    fig_origen = px.bar(
        origen_grupo,
        y="ENTIDAD",
        x="PESO VIVO (KG)",
        color="ORIGEN",
        orientation="h",
        barmode="stack",
        title="Origen de Producción por Estado"
    )

    # Mensual
    mensual_grupo = df_filtrado.groupby(["MES", "ENTIDAD"], as_index=False)["PESO VIVO (KG)"].sum()
    fig_mensual = px.line(
        mensual_grupo,
        x="MES",
        y="PESO VIVO (KG)",
        color="ENTIDAD",
        markers=True,
        title="Producción Mensual Comparativa"
    )

    # Aplicar estilo común a todas las gráficas
    for fig in [fig_especies, fig_estados, fig_origen, fig_mensual]:
        fig.update_layout(
            plot_bgcolor=CARD_BACKGROUND,
            paper_bgcolor=CARD_BACKGROUND,
            font=dict(color=TEXT_COLOR),
            margin=dict(l=50, r=50, t=50, b=50)
        )

    return resumen, fig_especies, fig_estados, fig_origen, fig_mensual

# === Ejecutar servidor ===
if __name__ == "__main__":
    app.run_server(debug=True, host="0.0.0.0", port=8051)