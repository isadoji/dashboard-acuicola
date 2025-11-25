import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import pandas as pd
import requests
import io

# === Estilos ===
BACKGROUND_COLOR = "#cad0d5"
CARD_BACKGROUND = "#E0E9E8"
TEXT_COLOR = "#0d0d0e"
ACCENT_COLOR = "#3498db"

# Lista de años disponibles
ANIOS_DISPONIBLES = ["2022", "2023", "2024"]

# === Función para cargar y normalizar datos de un año ===
def cargar_datos_anio(anio):
    url = f"https://nube.conapesca.gob.mx/sites/cona/dgppe/anuarios/BASE_DE_DATOS_DE_PRODUCCION_ANUARIO_{anio}.xlsx"
    resp = requests.get(url)
    resp.raise_for_status()

    xls = pd.ExcelFile(io.BytesIO(resp.content))
    df = pd.read_excel(xls, sheet_name=xls.sheet_names[0])

    # Normalizar encabezados
    df.columns = df.columns.str.strip().str.upper()

    # Detectar columnas clave
    col_map = {
        "entidad": next((c for c in df.columns if "ENTIDAD" in c), None),
        "especie": next((c for c in df.columns if "ESPECIE" in c), None),
        "origen": next((c for c in df.columns if "ORIGEN" in c), None),
        "peso": next((c for c in df.columns if "PESO" in c), None),
        "mes": next((c for c in df.columns if "MES" in c), None),
    }

    return df, col_map

# === Cargar y unir varios años ===
def cargar_datos_anios(anios):
    dfs = []
    col_ref = None
    for anio in anios:
        df, cols = cargar_datos_anio(anio)
        df["AÑO"] = anio
        dfs.append(df)
        col_ref = cols
    return pd.concat(dfs, ignore_index=True), col_ref

# === Inicializar app ===
app = dash.Dash(
    __name__,
    title="Producción Acuícola de México",
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}]
)

# === Layout ===
app.layout = html.Div([
    # Título principal
    html.H1("Producción Acuícola de México",
            style={"textAlign": "center", "marginBottom": "30px", "color": TEXT_COLOR}),

    # Container principal con dos columnas
    html.Div([
        # Columna izquierda (filtros y resumen)
        html.Div([
            # Panel de filtros
            html.Div([
                html.H3("Filtros", style={"color": TEXT_COLOR, "marginBottom": "20px"}),

                html.Label("Selecciona Años:", style={"fontWeight": "bold", "color": TEXT_COLOR}),
                dcc.Dropdown(
                    id="filtro-anio",
                    options=[{"label": str(a), "value": str(a)} for a in ANIOS_DISPONIBLES],
                    value=["2024"],
                    multi=True,
                    clearable=False,
                    style={"marginBottom": "20px"}
                ),

                html.Label("Selecciona Estados:", style={"fontWeight": "bold", "color": TEXT_COLOR}),
                dcc.Dropdown(id="filtro-estado", multi=True, style={"marginBottom": "20px"}),

                html.Label("Especie:", style={"fontWeight": "bold", "color": TEXT_COLOR}),
                dcc.Dropdown(id="filtro-especie", style={"marginBottom": "20px"}),

                html.Label("Origen:", style={"fontWeight": "bold", "color": TEXT_COLOR}),
                dcc.Dropdown(id="filtro-origen", style={"marginBottom": "20px"})
            ], style={
                "padding": "20px",
                "backgroundColor": CARD_BACKGROUND,
                "borderRadius": "10px",
                "boxShadow": "0 2px 4px rgba(0,0,0,0.1)",
                "marginBottom": "20px"
            }),

            # Panel de resumen
            html.Div(id="resumen", style={
                "padding": "20px",
                "backgroundColor": CARD_BACKGROUND,
                "borderRadius": "10px",
                "boxShadow": "0 2px 4px rgba(0,0,0,0.1)"
            })
        ], style={
            "width": "25%",
            "display": "inline-block",
            "verticalAlign": "top"
        }),

        # Columna derecha (gráficas)
        html.Div([
            # Gráfica de especies
            html.Div([
                dcc.Graph(id="grafico-especies")
            ], style={
                "marginBottom": "20px",
                "backgroundColor": CARD_BACKGROUND,
                "borderRadius": "10px",
                "padding": "15px"
            }),
            
            # Gráfica de estados
            html.Div([
                dcc.Graph(id="grafico-estados")
            ], style={
                "marginBottom": "20px",
                "backgroundColor": CARD_BACKGROUND,
                "borderRadius": "10px",
                "padding": "15px"
            }),
            
            # Gráfica de origen
            html.Div([
                dcc.Graph(id="grafico-origen")
            ], style={
                "marginBottom": "20px",
                "backgroundColor": CARD_BACKGROUND,
                "borderRadius": "10px",
                "padding": "15px"
            }),
            
            # Gráfica mensual
            html.Div([
                dcc.Graph(id="grafico-mensual")
            ], style={
                "backgroundColor": CARD_BACKGROUND,
                "borderRadius": "10px",
                "padding": "15px"
            })
        ], style={
            "width": "73%",
            "display": "inline-block",
            "verticalAlign": "top",
            "marginLeft": "2%"
        })
    ], style={
        "width": "95%",
        "margin": "auto"
    })
], style={
    "backgroundColor": BACKGROUND_COLOR,
    "minHeight": "100vh",
    "padding": "20px",
    "fontFamily": "Arial, sans-serif"
})

# === Callbacks ===
@app.callback(
    [Output("filtro-estado","options"),
     Output("filtro-especie","options"),
     Output("filtro-origen","options")],
    Input("filtro-anio","value")
)
def actualizar_filtros(anios):
    df, cols = cargar_datos_anios(anios)
    estados = [{"label": e, "value": e} for e in sorted(df[cols["entidad"]].dropna().unique())]
    especies = [{"label": "Todas", "value": "Todas"}] + [{"label": e, "value": e} for e in sorted(df[cols["especie"]].dropna().unique())]
    origenes = [{"label": "Todos", "value": "Todos"}] + [{"label": o, "value": o} for o in sorted(df[cols["origen"]].dropna().unique())]
    return estados, especies, origenes

@app.callback(
    [Output("resumen","children"),
     Output("grafico-especies","figure"),
     Output("grafico-estados","figure"),
     Output("grafico-origen","figure"),
     Output("grafico-mensual","figure")],
    [Input("filtro-anio","value"),
     Input("filtro-estado","value"),
     Input("filtro-especie","value"),
     Input("filtro-origen","value")]
)
def actualizar_dashboard(anios, estados, especie, origen):
    df, cols = cargar_datos_anios(anios)
    df_filtrado = df.copy()

    # Aplicar filtros
    if estados:
        df_filtrado = df_filtrado[df_filtrado[cols["entidad"]].isin(estados)]
    if especie and especie != "Todas":
        df_filtrado = df_filtrado[df_filtrado[cols["especie"]] == especie]
    if origen and origen != "Todos":
        df_filtrado = df_filtrado[df_filtrado[cols["origen"]] == origen]

    # === Resumen por año ===
    resumenes = []
    for anio in sorted(anios):
        df_anio = df_filtrado[df_filtrado["AÑO"] == anio]
        produccion = df_anio[cols["peso"]].sum()
        n_estados = df_anio[cols["entidad"]].nunique()
        n_especies = df_anio[cols["especie"]].nunique()
        
        resumen_anio = html.Div([
            html.H4(f"Año {anio}", style={"color": TEXT_COLOR, "marginTop": "15px"}),
            html.Div([
                html.P(f"🔹 Producción: {produccion:,.0f} kg"),
                html.P(f"🔹 Estados activos: {n_estados}"),
                html.P(f"🔹 Especies registradas: {n_especies}")
            ], style={
                "backgroundColor": "#ffffff",
                "padding": "10px",
                "borderRadius": "5px",
                "marginBottom": "10px"
            })
        ])
        resumenes.append(resumen_anio)
    
    resumen = html.Div([
        html.H3("Resumen por Año", style={"color": TEXT_COLOR, "marginBottom": "20px"}),
        html.Div(resumenes)
    ])

    # === Gráfica de especies ===
    especies_grupo = df_filtrado.groupby([cols["especie"], "AÑO"], as_index=False)[cols["peso"]].sum()
    especies_grupo = especies_grupo.sort_values([cols["peso"]], ascending=[False])
    
    fig_especies = px.bar(
        especies_grupo,
        x=cols["especie"],
        y=cols["peso"],
        color="AÑO",
        barmode="group",
        title="Producción por Especie",
        labels={
            cols["especie"]: "Especie",
            cols["peso"]: "Kilogramos",
            "AÑO": "Año"
        },
        category_orders={
            "AÑO": sorted(anios)
        }
    )

    # === Gráfica de estados ===
    estados_comp = df_filtrado.groupby([cols["entidad"], "AÑO"], as_index=False)[cols["peso"]].sum()
    fig_estados = px.bar(
        estados_comp,
        x=cols["entidad"],
        y=cols["peso"],
        color="AÑO",
        barmode="group",
        title="Producción por Estado"
    )

    # === Gráfica de origen ===
    origen_comp = df_filtrado.groupby([cols["origen"], "AÑO"], as_index=False)[cols["peso"]].sum()
    fig_origen = px.bar(
        origen_comp,
        x=cols["origen"],
        y=cols["peso"],
        color="AÑO",
        barmode="group",
        title="Producción por Origen"
    )

    # === Gráfica mensual ===
    mensual_comp = df_filtrado.groupby([cols["mes"], "AÑO"], as_index=False)[cols["peso"]].sum()
    fig_mensual = px.line(
        mensual_comp,
        x=cols["mes"],
        y=cols["peso"],
        color="AÑO",
        markers=True,
        title="Producción Mensual"
    )

    # Aplicar estilo común a todas las gráficas
    for fig in [fig_especies, fig_estados, fig_origen, fig_mensual]:
        fig.update_layout(
            xaxis_tickangle=-45,
            plot_bgcolor=CARD_BACKGROUND,
            paper_bgcolor=CARD_BACKGROUND,
            font=dict(color=TEXT_COLOR),
            height=500,
            margin=dict(l=50, r=50, t=50, b=100)
        )

    return resumen, fig_especies, fig_estados, fig_origen, fig_mensual

# === Ejecutar servidor ===
if __name__ == "__main__":
    app.run_server(debug=True, host="0.0.0.0", port=8051)