import os
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window

# --- RUTAS ---
RAW_PATH = "data/raw/movie_metadata.csv"
OUT_MOVIES = "data/processed/fact_movies.csv"
OUT_DIRECTORS = "data/processed/dim_directors.csv"
OUT_ACTORS = "data/processed/dim_actors.csv"
OUT_CAST = "data/processed/bridge_cast.csv"
OUT_GENRES = "data/processed/bridge_genres.csv"

def procesar_datos():
    print("🚀 Iniciando ETL (Arquitectura 5 Tablas)...")
    
    spark = SparkSession.builder \
        .appName("CineStarSchema") \
        .master("local[*]") \
        .config("spark.ui.showConsoleProgress", "false") \
        .getOrCreate()

    if not os.path.exists(RAW_PATH):
        print(f"❌ Error: No existe {RAW_PATH}")
        return

    # 1. EXTRACT
    df_raw = spark.read.csv(RAW_PATH, header=True, inferSchema=True)
    
    # Generamos ID único para cada película desde el inicio para usarlo en los puentes
    df_raw = df_raw.withColumn("movie_id", F.monotonically_increasing_id())

    # ---------------------------------------------------------
    # 2. TRANSFORM: DIMENSIÓN DIRECTORES
    # ---------------------------------------------------------
    print("🔨 Creando Dimensión Directores...")
    df_directors = df_raw.select("director_name", "director_facebook_likes") \
                         .distinct().na.drop(subset=["director_name"])
    
    w_dir = Window.orderBy("director_name")
    df_directors = df_directors.withColumn("director_id", F.dense_rank().over(w_dir))

    # ---------------------------------------------------------
    # 3. TRANSFORM: DIMENSIÓN ACTORES (El Reto Big Data)
    # ---------------------------------------------------------
    print("🔨 Creando Dimensión Actores (Unificando columnas)...")
    # Los actores vienen en 3 columnas (actor_1, actor_2, actor_3). Las unimos verticalmente (Union).
    act1 = df_raw.select(F.col("actor_1_name").alias("name"), F.col("actor_1_facebook_likes").alias("likes"))
    act2 = df_raw.select(F.col("actor_2_name").alias("name"), F.col("actor_2_facebook_likes").alias("likes"))
    act3 = df_raw.select(F.col("actor_3_name").alias("name"), F.col("actor_3_facebook_likes").alias("likes"))
    
    df_actors_union = act1.union(act2).union(act3).distinct().na.drop(subset=["name"])
    
    w_act = Window.orderBy("name")
    df_actors = df_actors_union.withColumn("actor_id", F.dense_rank().over(w_act))

    # ---------------------------------------------------------
    # 4. TRANSFORM: PUENTE REPARTO (Bridge Cast)
    # ---------------------------------------------------------
    print("🔨 Creando Puente Reparto (Relación N:M)...")
    # Necesitamos cruzar la película con sus 3 actores y asignarles su ID
    # Usamos 'stack' para convertir las 3 columnas en filas
    df_cast_temp = df_raw.select(
        "movie_id", 
        "actor_1_name", 
        "actor_2_name", 
        "actor_3_name"
    )
    
    # Expresión SQL compleja para "despivotar"
    stack_expr = "stack(3, 'Actor 1', actor_1_name, 'Actor 2', actor_2_name, 'Actor 3', actor_3_name) as (role_order, actor_name)"
    df_unpivoted = df_cast_temp.select("movie_id", F.expr(stack_expr)).where("actor_name IS NOT NULL")
    
    # Cruzamos con la Dimensión Actores para obtener el actor_id
    df_bridge_cast = df_unpivoted.join(df_actors, df_unpivoted.actor_name == df_actors.name, "inner") \
        .select("movie_id", "actor_id", "role_order")

    # ---------------------------------------------------------
    # 5. TRANSFORM: PUENTE GÉNEROS (Bridge Genres)
    # ---------------------------------------------------------
    print("🔨 Creando Puente Géneros (Explode)...")
    # Separamos "Action|Adventure" en filas distintas
    df_bridge_genres = df_raw.select(
        "movie_id", 
        F.explode(F.split("genres", "\|")).alias("genre_name")
    )

    # ---------------------------------------------------------
    # 6. TRANSFORM: TABLA DE HECHOS (Fact Movies)
    # ---------------------------------------------------------
    print("🔨 Creando Tabla de Hechos...")
    # Unimos con directores para tener la FK
    df_movies = df_raw.join(df_directors, on="director_name", how="left") \
        .select(
            F.col("movie_id"),
            F.col("director_id"), # FK
            F.col("movie_title"),
            F.col("gross"),
            F.col("budget"),
            F.col("imdb_score"),
            F.col("country"),
            F.col("title_year"),
            F.col("content_rating"),
            F.col("duration"),
            F.col("genres") # Mantenemos esta para facilitar el dashboard actual
        )

    # ---------------------------------------------------------
    # 7. LOAD (Guardar 5 archivos CSV)
    # ---------------------------------------------------------
    print("💾 Guardando 5 Tablas en data/processed/...")
    
    df_movies.toPandas().to_csv(OUT_MOVIES, index=False)
    df_directors.toPandas().to_csv(OUT_DIRECTORS, index=False)
    df_actors.toPandas().to_csv(OUT_ACTORS, index=False)
    df_bridge_cast.toPandas().to_csv(OUT_CAST, index=False)
    df_bridge_genres.toPandas().to_csv(OUT_GENRES, index=False)
    
    spark.stop()
    print("✅ ETL Finalizado: Modelo Estrella de 5 Tablas creado.")

if __name__ == "__main__":
    procesar_datos()