import os

# --- CONFIGURACIÓN DE SPARK ---
APP_NAME = "SistemaETL_Cine_Disney"
MASTER_NODE = "local[*]"  # Usa todos los núcleos de tu CPU

# --- RUTAS DE DATOS (FILE PATHS) ---
# Definimos las rutas relativas para que funcione en cualquier PC
RAW_DATA_PATH = "data/raw/movie_metadata.csv"

# Rutas de salida (donde se guardarán las tablas procesadas)
OUTPUT_PATH_DIRECTORS = "data/processed/dim_directors"
OUTPUT_PATH_MOVIES = "data/processed/fact_movies"

# --- CONFIGURACIÓN DE LIMPIEZA ---
# Columnas que no nos sirven y queremos borrar para ahorrar memoria
COLUMNAS_A_BORRAR = [
    "movie_imdb_link", 
    "aspect_ratio", 
    "plot_keywords", 
    "facenumber_in_poster"
]