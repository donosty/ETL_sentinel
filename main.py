import logging
from src.extract.extract_weather import fetch_weather, process_to_df, create_csv, CITIES
from src.load.db_manager import DBManager
from src.transform.transform_weather import WeatherTransformer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)


def run_pipeline():
    """Ejecuta el pipeline ETL completo: Extract → Load (staging) → Transform → Load (core)"""
    logger.info("Iniciando Pipeline ETL")

    # ── 1. EXTRACT: Obtener datos de la API ──
    all_raw_data = []
    for city in CITIES:
        data = fetch_weather(city)
        if data:
            all_raw_data.append(data)

    df = process_to_df(all_raw_data)
    create_csv(df)

    if df.empty:
        logger.error("No hay datos para procesar. Abortando pipeline.")
        return

    # ── 2. LOAD a staging: Conexión y carga ──
    db = DBManager()

    if not db.test_connection():
        logger.error("Fallo en la conexión a la base de datos. Abortando pipeline.")
        return

    db.save_to_staging(df, "raw_weather")
    logger.info("Fase de carga a staging completada")

    # ── 3. TRANSFORM + LOAD a core ──
    transformer = WeatherTransformer(db)
    transformer.update_dimensions()
    transformer.load_fact_table()

    logger.info("Pipeline ETL: Ejecución completada exitosamente")


if __name__ == "__main__":
    run_pipeline()