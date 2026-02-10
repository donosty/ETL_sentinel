import os
import logging
import requests
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

os.makedirs("logs", exist_ok=True)
log_filename = f"logs/extraction_{datetime.now().strftime('%Y%m%d')}.log"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler(log_filename),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

CITIES = [
    {"name": "Mexico City", "lat": 19.4326, "lon": -99.1332},
    {"name": "Bogota", "lat": 4.7110, "lon": -74.0721},
    {"name": "Madrid", "lat": 40.4168, "lon": -3.7038},
    {"name": "Buenos Aires", "lat": -34.6037, "lon": -58.3816}
]

def fetch_weather(city: dict) -> dict:
    """Extrae datos de una ciudad especifica"""
    url = os.getenv("WEATHER_API_URL")
    params = {
        "latitude": city["lat"],
        "longitude": city["lon"],
        "current_weather": "true",
        "hourly": "temperature_2m,relative_humidity_2m"
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        data["custom_city_name"] = city["name"]
        logger.info(f"Datos obtenidos exitosamente para: {city['name']}")
        return data
    except Exception as e:
        logger.error(f"Fallo en la extraccion de {city['name']}: {e}")
        return None
    
def process_to_df(raw_data_list: list) -> pd.DataFrame:
    """Transforma la lista de respuestas JSON en un DataFrame consolidado"""
    processed_records = []
    
    for entry in raw_data_list:
        if not entry: continue
        
        current = entry.get("current_weather", {})
        
        data = {
            "city_name": entry.get("custom_city_name"),
            "temp": current.get("temperature"),
            "humidity": entry.get("hourly", {}).get("relative_humidity_2m", [None])[0],
            "wind_speed": current.get("windspeed"),
            "recorded_at": current.get("time")
        }
        processed_records.append(data)
        
    return pd.DataFrame(processed_records)

def create_csv(df: pd.DataFrame):
    logger.info("Iniciando ciclo de Extracción")
    
    if not df.empty:
        output_path = "data/last_extract.csv"
        os.makedirs("data", exist_ok=True)
        df.to_csv(output_path, index=False)
        logger.info(f"Proceso finalizado {len(df)} registros guardados en {output_path}")
    else:
        logger.warning("El proceso termino sin datos recolectados")
        