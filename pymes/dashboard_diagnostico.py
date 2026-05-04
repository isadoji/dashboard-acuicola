import streamlit as st
import pandas as pd
import plotly.express as px
os.environ['PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION'] = 'python'

# === Cargar datos ===
file_path = "BASE_DE_DATOS_DE_PRODUCCION_ANUARIO_2024.xlsx"
df = pd.read_excel(file_path, sheet_name="2024")

# === Sidebar: Filtros ===
st.sidebar.title("Filtros")
estado = st.sidebar.selectbox("Selecciona Estado", ["Todos"] + df["ENTIDAD"].unique().tolist())
especie = st.sidebar.selectbox("Selecciona Especie", ["Todas"] + df["NOMBRE PRINCIPAL ESPECIE"].unique().tolist())
origen = st.sidebar.selectbox("Selecciona Origen", ["Todos"] + df["ORIGEN"].unique().tolist())

# Filtrado dinámico
df_filtrado = df.copy()
if estado != "Todos":
    df_filtrado = df_filtrado[df_filtrado["ENTIDAD"] == estado]
if especie != "Todas":
    df_filtrado = df_filtrado[df_filtrado["NOMBRE PRINCIPAL ESPECIE"] == especie]
if origen != "Todos":
    df_filtrado = df_filtrado[df_filtrado["ORIGEN"] == origen]

# === KPIs ===
produccion_total = df_filtrado["PESO VIVO (KG)"].sum() / 1e6
valor_total = df_filtrado["VALOR (PESOS)"].sum() / 1e9

col1, col2 = st.columns(2)
col1.metric("Producción total", f"{produccion_total:.2f} M ton")
col2.metric("Valor económico", f"${valor_total:.2f} mil M MXN")

# === Gráficas ===
st.subheader("Top 10 especies por volumen")
top_especies = df_filtrado.groupby("NOMBRE PRINCIPAL ESPECIE")["PESO VIVO (KG)"].sum().sort_values(ascending=False).head(10)
fig1 = px.bar(top_especies, x=top_especies.index, y=top_especies.values, labels={"x":"Especie","y":"Toneladas"})
st.plotly_chart(fig1)

st.subheader("Top 10 estados productores")
top_estados = df_filtrado.groupby("ENTIDAD")["PESO VIVO (KG)"].sum().sort_values(ascending=False).head(10)
fig2 = px.bar(top_estados, x=top_estados.index, y=top_estados.values, labels={"x":"Estado","y":"Toneladas"})
st.plotly_chart(fig2)

st.subheader("Origen de la Producción")
fig3 = px.pie(df_filtrado, values="PESO VIVO (KG)", names="ORIGEN")
st.plotly_chart(fig3)

st.subheader("Producción Mensual Nacional 2024")
mensual = df_filtrado.groupby("MES")["PESO VIVO (KG)"].sum().reset_index()
fig4 = px.line(mensual, x="MES", y="PESO VIVO (KG)", markers=True)
st.plotly_chart(fig4)
