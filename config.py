
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Required database settings
required_variables = [
    "DB_HOST",
    "DB_USER",
    "DB_PASSWORD",
    "DB_NAME"
]

# Check for missing environment variables
missing_variables = [
    variable
    for variable in required_variables
    if not os.getenv(variable)
]

if missing_variables:
    raise ValueError(
        "Missing database environment variables: "
        + ", ".join(missing_variables)
    )

# Database configuration
DB_CONFIG = {
    "host": os.getenv("DB_HOST"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME")
}
