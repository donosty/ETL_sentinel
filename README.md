# ETL 2.5

Proyecto ETL en Python para extraer datos meteorologicos actuales desde una API configurable, normalizarlos y cargarlos en un modelo analitico sobre PostgreSQL.

El pipeline toma como referencia varias ciudades fijas, obtiene temperatura, humedad, velocidad del viento y marca temporal, guarda un extracto local en CSV y luego carga la informacion en dos capas: `staging` para los datos crudos y `core` para el modelo final.

## Que hace

- Consulta una API meteorologica para las ciudades configuradas en el codigo: Mexico City, Bogota, Madrid y Buenos Aires.
- Extrae los campos de clima actual y humedad horaria.
- Convierte las respuestas a un `DataFrame` de pandas.
- Guarda el ultimo extracto en `data/last_extract.csv`.
- Inserta los datos en `staging.raw_weather`.
- Asegura que las ciudades existan en `core.dim_location`.
- Construye y carga `core.fact_weather`.
- Limpia la tabla de staging al finalizar la carga al core.

## Flujo ETL

```mermaid
flowchart LR
	A[API meteorologica] --> B[Extract]
	B --> C[data/last_extract.csv]
	B --> D[staging.raw_weather]
	D --> E[core.dim_location]
	D --> F[core.fact_weather]
```

## Tecnologias utilizadas

- Python 3.11+.
- pandas para transformacion y manipulacion de datos.
- requests para consumir la API meteorologica.
- SQLAlchemy y psycopg2-binary para la conexion con PostgreSQL.
- python-dotenv para cargar variables de entorno.
- PostgreSQL 16 como motor de base de datos.
- Docker y Docker Compose para orquestar la base de datos y el ETL.

## Estructura del proyecto

- `main.py`: punto de entrada que orquesta el pipeline completo.
- `src/extract/extract_weather.py`: extraccion, normalizacion y exportacion a CSV.
- `src/load/db_manager.py`: conexion a PostgreSQL y carga a staging.
- `src/transform/transform_weather.py`: actualizacion de dimensiones y carga de la tabla de hechos.
- `sql/init.sql`: creacion de esquemas, usuarios, permisos y tablas iniciales.
- `docker-compose.yml`: definicion de los servicios de base de datos y ETL.
- `scripts/`: scripts auxiliares de espera y arranque.

## Variables de entorno

El proyecto espera estas variables en el archivo `.env` o en el entorno de ejecucion:

```env
WEATHER_API_URL=https://tu-api-meteorologica
DB_USER=postgres
DB_PASS=password123
DB_HOST=atlas_db
DB_PORT=5432
DB_NAME=warehouse
```

Si ejecutas todo con Docker Compose, la base de datos queda accesible desde el contenedor ETL usando `DB_HOST=atlas_db` y `DB_PORT=5432`. El puerto expuesto en tu maquina para PostgreSQL es `5433`.

## Ejecucion

1. Crea un archivo `.env` con las variables anteriores.
2. Levanta los servicios con `docker compose up --build`.
3. El contenedor ETL esperara a que PostgreSQL este listo y luego ejecutara `main.py`.

## Salidas generadas

- `data/last_extract.csv`: ultimo extracto local generado por el pipeline.
- `logs/extraction_YYYYMMDD.log`: log diario de la fase de extraccion.
- `staging.raw_weather`: tabla temporal con los datos crudos.
- `core.dim_location` y `core.fact_weather`: modelo final cargado en PostgreSQL.

## Modelo de datos

- `staging.raw_weather`: almacena los datos tal como llegan desde la API, con ciudad, temperatura, humedad, velocidad del viento y fecha de captura.
- `core.dim_location`: dimension de ubicaciones utilizada para identificar cada ciudad.
- `core.fact_weather`: tabla de hechos con las medidas meteorologicas y la referencia a la dimension de ubicacion.
