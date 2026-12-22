import os
from dotenv import load_dotenv

load_dotenv()

def get_env_data(variable_name):
    """Return an environment variable or raise an error if missing."""
    value = os.getenv(variable_name)
    if not value:
        raise ValueError(
            f"Required environment variable {variable_name} not found"
        )
    return value

SOURCE_DB_CONFIG = {
    "host": get_env_data("SOURCE_DB_HOST"),
    "port": int(get_env_data("SOURCE_DB_PORT")),
    "database": get_env_data("SOURCE_DB_NAME"),
    "user": get_env_data("SOURCE_DB_USER"),
    "password": get_env_data("SOURCE_DB_PASSWORD")
}

WAREHOUSE_DB_CONFIG = {
    "host": get_env_data("WAREHOUSE_DB_HOST"),
    "port": int(get_env_data("WAREHOUSE_DB_PORT")),
    "database": get_env_data("WAREHOUSE_DB_NAME"),
    "user": get_env_data("WAREHOUSE_DB_USER"),
    "password": get_env_data("WAREHOUSE_DB_PASSWORD")
}