
import os
from dotenv import load_dotenv

load_dotenv()

# CONFIGURACIÓN DE SEGURIDAD
SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError(
        "No se ha configurado SECRET_KEY en el archivo .env"
    )

if len(SECRET_KEY) < 32:
    raise RuntimeError("SECRET_KEY debe tener al menos 32 caracteres")
if SECRET_KEY.lower().startswith("cambia-"):
    raise RuntimeError("Sustituye el valor de ejemplo de SECRET_KEY por un secreto aleatorio")

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 30
