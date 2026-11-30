import os

from dotenv import load_dotenv


def require_env(name: str) -> str:
    """Lee una variable obligatoria cuando la operación la necesita."""
    load_dotenv()
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Falta la variable de entorno {name}")
    return value
