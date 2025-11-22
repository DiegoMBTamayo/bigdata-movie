import streamlit as st
import pandas as pd
import plotly.express as px
import os

# Configuración de página
st.set_page_config(page_title="Analítica de Cine", layout="wide")

# Rutas
FILE_DIRECTORS = "data/processed/dim_directors.csv"
FILE_MOVIES = "data/processed/fact_movies.csv"

@st.cache_data
def cargar_datos():
    if not os.path.exists(FILE_DIRECTORS) or not os.path.exists(FILE_MOVIES):
        return None
    try:
        directores = pd.read_csv(FILE_DIRECTORS)
        peliculas = pd.read_csv(FILE_MOVIES)
        
        # Limpieza
        peliculas['title_year'] = peliculas['title_year'].fillna(0).astype(int)
        peliculas['genres'] = peliculas['genres'].fillna("Sin Género")
        
        # Filtrar películas con taquilla válida (mayor a 0)
        peliculas = peliculas[peliculas['gross'] > 0]
        
        # Join
        return pd.merge(peliculas, directores, on="director_id", how="inner")
    except Exception as e:
        st.error(f"Error cargando datos: {e}")
        return None

df = cargar_datos()

if df is None:
    st.error("⚠️ Faltan datos. Ejecuta 'python src/etl_spark.py'")
    st.stop()

# --- LOGICA GÉNEROS ---
lista_generos_sucios = df['genres'].unique().tolist()
generos_unicos = set()
for cadena in lista_generos_sucios:
    partes = cadena.split('|')
    for genero in partes:
        generos_unicos.add(genero)
lista_generos_ordenada = sorted(list(generos_unicos))

# --- BARRA LATERAL (FILTROS) ---
st.sidebar.header("🔍 Panel de Filtros")

# 1. FILTRO PAÍS
paises_disponibles = ["Todos"] + sorted([str(p) for p in df['country'].unique() if pd.notna(p)])
pais_selec = st.sidebar.selectbox("1. País", paises_disponibles, key="pais_filter")

# 2. FILTRO AÑO (RANGO)
# Obtenemos el rango de años disponibles
anios_disponibles = sorted([a for a in df['title_year'].unique() if a > 0])
anio_min = min(anios_disponibles)
anio_max = max(anios_disponibles)

# Slider de rango: Por defecto selecciona los 3 años más recientes
anio_selec_min, anio_selec_max = st.sidebar.slider(
    "2. Rango de Años",
    min_value=anio_min,
    max_value=anio_max,
    value=(anio_max - 2, anio_max),  # Por defecto: últimos 3 años
    step=1
)

# 3. FILTRO GÉNERO
generos_selec = st.sidebar.multiselect("3. Géneros", lista_generos_ordenada, key="generos_filter")

# --- APLICAR FILTROS ---
df_filtrado = df.copy()

if pais_selec != "Todos":
    df_filtrado = df_filtrado[df_filtrado['country'] == pais_selec]

# Lógica de Rango de Años
df_filtrado = df_filtrado[(df_filtrado['title_year'] >= anio_selec_min) & (df_filtrado['title_year'] <= anio_selec_max)]

# Lógica de Géneros
if generos_selec:
    patron = '|'.join(generos_selec)
    df_filtrado = df_filtrado[df_filtrado['genres'].str.contains(patron, regex=True)]

# --- DASHBOARD ---
st.title("🎬 Tablero de Control: Industria del Cine")

# KPIs
k1, k2, k3, k4 = st.columns(4)

# Métricas seguras
presupuesto_prom = df_filtrado['budget'].mean() if not df_filtrado.empty else 0
ingreso_prom = df_filtrado['gross'].mean() if not df_filtrado.empty else 0
imdb_prom = df_filtrado['imdb_score'].mean() if not df_filtrado.empty else 0

k1.metric("Total de Películas Filtradas", len(df_filtrado))
k2.metric("Presupuesto Promedio", f"${presupuesto_prom/1e6:.1f} M")
k3.metric("Taquilla Promedio", f"${ingreso_prom/1e6:.1f} M")
# Explicamos que este es el promedio de la selección
k4.metric("Calidad Promedio (Selección)", f"{imdb_prom:.1f}/10", help="Promedio IMDb de todas las películas seleccionadas.")

st.divider()

# SI NO HAY DATOS
if df_filtrado.empty:
    st.warning("⚠️ No hay películas que coincidan con estos filtros exactos.")
    st.stop()

# GRÁFICOS
c1, c2 = st.columns(2)

with c1:
    st.subheader("💎 Análisis Detallado: Calidad vs Presupuesto")
    st.caption("Cada punto es una película. Pasa el mouse para ver su nota individual.")
    
    # Filtrar datos válidos para el gráfico (sin NaN en gross)
    df_grafico = df_filtrado.dropna(subset=['gross', 'budget', 'imdb_score'])
    
    if not df_grafico.empty:
        fig_scat = px.scatter(
            df_grafico, 
            x="budget", 
            y="imdb_score", 
            color="content_rating", 
            hover_data=["movie_title", "title_year", "imdb_score"],
            labels={"budget": "Presupuesto ($)", "imdb_score": "Calificación IMDb", "content_rating": "Clasificación"},
            size="gross"
        )
        st.plotly_chart(fig_scat, use_container_width=True)
    else:
        st.warning("No hay datos válidos para mostrar el gráfico de dispersión.")

with c2:
    st.subheader("🏆 Mejores Directores (En este período)")
    top_dir = df_filtrado.groupby("director_name")['gross'].sum().sort_values(ascending=False).head(10)
    st.bar_chart(top_dir)

# TABLA DE DETALLE (Aquí se ve lo que pedías: Nota por película)
st.subheader("📋 Listado de Películas y sus Calificaciones")
st.markdown("Aquí puedes ver la calificación específica de cada película filtrada.")

# Mostramos una tabla limpia
tabla_visual = df_filtrado[['movie_title', 'director_name', 'title_year', 'genres', 'imdb_score', 'gross']].sort_values(by='imdb_score', ascending=False)
tabla_visual.columns = ['Película', 'Director', 'Año', 'Géneros', 'Calificación IMDb', 'Taquilla ($)']

# Formateamos columnas para que se vean bonitas
st.dataframe(
    tabla_visual.style.format({"Taquilla ($)": "${:,.0f}", "Calificación IMDb": "{:.1f}"}),
    use_container_width=True,
    hide_index=True
)