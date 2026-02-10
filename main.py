import logging
from src.extract.extract_weather import fetch_weather, proccess_to_df, create_csv,CITIES
from src.load.db_manager import DBManager
from src.transform.transform_weather import WeatherTransformer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

def run_pipeline():
    logger.info("Iniciando Pipeline")
    
    #Extraccion 
    all_raw_data = []
    for city in CITIES:
        data = fetch_weather(city)
        if data:
            all_raw_data.append(data)
            
    df = proccess_to_df(all_raw_data)
    
    create_csv(df)
    
    if df.empty:
        logger.error("No hay datos para procesar")
        return
    
    #Carga a staging
    db = DBManager()
    
    if db.test_connection():
        #Cargamos a la tabla 'raw_weather' en el esquema 'staging'
        db.save_to_staging(df, "raw_weather")
        logger.info("Pipeline finalizado exitosamente: Fase de carga completada")
    else:
        logger.error("Fallo en la conexion a la base de datos en el proceso de carga a staging")
        
    #Transformacion y carga a core
    if db.test_connection():
        db.save_to_staging(df, "raw_weather")
        
        transformer = WeatherTransformer(db)
        transformer.update_dimensions()
        transformer.load_fact_table()
        
        logger.info("Pipe line: Ejecucion Completa")
    else:
        logger.error("Fallo en la conexion a la base de datos en el proceso Transform")
        
if __name__ == "__main__":
    run_pipeline()