# 🎬 Sistema de Analítica de Cine con Big Data

> **Proyecto de Inteligencia de Negocios y Procesamiento de Datos Masivos**

Este proyecto implementa un flujo de trabajo de **Ingeniería de Datos (ETL)** y un **Tablero de Control Interactivo** para el análisis de la industria cinematográfica. Su objetivo es transformar datos crudos y no estructurados en información estratégica para la toma de decisiones de inversión en producciones de cine.

---

## 👨‍💻 Autor
**Diego Bernal Tamayo** Estudiante de Ingeniería de Sistemas  
**Universidad Nacional de Ingeniería (UNI)**

---

## 🚀 Descripción del Proyecto

El sistema aborda la problemática de la dispersión y suciedad de los datos en la industria del entretenimiento. A partir de un dataset crudo (`movie_metadata.csv`), se aplica una arquitectura de Big Data para limpiar, normalizar y visualizar la información.

### 🔑 Metodología Aplicada
Se utilizó el framework **Apache Spark (PySpark)** para el procesamiento de datos debido a su capacidad de escalabilidad y manejo en memoria.

1.  **ETL (Extracción, Transformación y Carga):**
    * **Limpieza:** Tratamiento de valores nulos en métricas financieras (`gross`, `budget`).
    * **Normalización:** Descomposición de columnas multivalor (ej. `Action|Adventure`) y unificación de actores dispersos.
    * **Modelado:** Construcción de un **Esquema en Estrella (Star Schema)** de 5 tablas.

2.  **Arquitectura de Datos (5 Tablas):**
    * `FACT_MOVIES`: Tabla central de hechos (Métricas financieras y calidad).
    * `DIM_DIRECTORS`: Dimensión de directores únicos.
    * `DIM_ACTORS`: Dimensión unificada de actores.
    * `BRIDGE_CAST`: Tabla puente para resolver la relación N:M entre Películas y Actores.
    * `BRIDGE_GENRES`: Tabla puente para normalizar los géneros.

3.  **Visualización:**
    * Dashboard interactivo desarrollado en **Streamlit**.
    * Gráficos dinámicos con **Plotly** para análisis de correlación (Presupuesto vs. Calidad).

---
## 🛠️ Requisitos Previos

Para ejecutar este proyecto localmente, asegúrate de tener instalado:

* **Python 3.8 o superior.**
* **Java JDK 8 o 11:** Obligatorio para que Apache Spark funcione correctamente en el sistema operativo.
    * *Verificar instalación:* Ejecuta `java -version` en tu terminal.

---

## ⚙️ Guía de Instalación y Ejecución

Sigue estos pasos para desplegar el sistema:

### Paso 1: Configuración del Entorno
Abre una terminal en la carpeta raíz del proyecto y ejecuta:

```bash

# 1. Instalar librerías necesarias
pip install -r requirements.txt

# 2. Ejecutar el Procesamiento ETL
python src/etl_spark.py

# 3. Iniciar el Dashboard
streamlit run app.py

--

## 📂 Estructura del Proyecto

```text
proyecto_cine_bigdata/
│
├── .venv/                   # Entorno Virtual (Python)
├── data/
│   ├── raw/                 # AQUÍ debes colocar el archivo 'movie_metadata.csv'
│   └── processed/           # Aquí se generan automáticamente las tablas limpias
│
├── src/
│   ├── __init__.py
│   └── etl_spark.py         # Script de Ingeniería de Datos (Apache Spark)
│
├── app.py                   # Aplicación del Dashboard (Streamlit)
├── requirements.txt         # Lista de dependencias
└── README.md                # Documentación del proyecto