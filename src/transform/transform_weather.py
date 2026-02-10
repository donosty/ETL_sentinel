import pandas as pd
from sqlalchemy import text
import logging

logger = logging.getLogger(__name__)

class WeatherTransformer:
    def __init__(self, db_manager):
        self.db = db_manager
        
    def update_dimensions(self):
        """Asegura que las ciudades de staging existan en core.dim_location"""
        query = text("""
                        INSERT INTO core.dim_location (city_name)
                        SELECT DISTINCT city_name FROM staging.raw_weather
                        ON CONFLICT (city_name) DO NOTHING;
                     """)
        try:
            with self.db.engine.begin() as conn:
                conn.execute(query)
            logger.info("Dimension core.dim_location actualizada")
        except Exception as e:
            logger.error(f"Error actualizando las dimensiones: {e}")
            
    def load_fact_table(self):
        """Transforma datos de staging y los inserta en la tabla de hechos"""
        try:
            #Leer datos de staging y de la dimension
            df_staging = pd.read_sql("SELECT * FROM staging.raw_weather", self.db.engine) 
            df_dims = pd.read_sql("SELECT location_key, city_name FROM core.dim_location", self.db.engine)
            
            #Transformacion del ID de la ciudad, cruzamos los datos crudos con la dimension para obtener el location_key
            df_fact = df_staging.merge(df_dims, on="city_name")
            
            #Limpieza y renombrado
            df_fact = df_fact[[
                'location_key', 'temp', 'humidity', 'wind_speed', 'recorded_at'
                ]].rename(columns={
                    'temp': 'temp_celsius',
                    'humidity': 'humidity_pct',
                    'wind_speed': 'wind_kph',
                    'recorded_at': 'timestamp_tz'
                })
                
            #Cargar a Core (Fact Table)
            df_fact.to_sql(
                name="fact_weather",
                con=self.db.engine,
                schema="core",
                if_exists="append",
                index=False
            )
            
            #Una vez procesado, se vacía staging para la siguiente carga
            with self.db.engine.begin() as conn:
                conn.execute(text("TRUNCATE TABLE staging.raw_weather;"))
                
            logger.info(f"Carga a core.fact_weather completada ({len(df_fact)} registros)")
            
        except Exception as e:
            logger.error(f"Error en la transformación/carga a Core: {e}")