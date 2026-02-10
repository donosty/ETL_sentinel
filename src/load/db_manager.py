import os
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)
load_dotenv()

class DBManager:
    def __init__(self):
        self.connection_url = URL.create(
            drivername="postgresql",
            username=os.getenv("DB_USER"),
            password=os.getenv("DB_PASS"),
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            database=os.getenv("DB_NAME")
        )
        
        self.engine = create_engine(self.connection_url)
        
    def test_connection(self):
        try:
            with self.engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            logger.info("Conexion a PorsgreSQL establecida exitosamente")
            return True
        except Exception as e:
            logger.error(f"Error al conectar a la BS: {e}")
            return False
        
    def save_to_staging(self, df, table_name):
        try:
            df.to_sql(
                name=table_name,
                con=self.engine,
                schema="staging",
                if_exists="append",
                index=False
            )
            logger.info(f"Carga exitosa en staging.{table_name} ({len(df)} filas)")
        except Exception as e:
            logger.error(f"Error al cargar en staging: {e}")