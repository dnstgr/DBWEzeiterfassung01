"""Konfigurationsdatei fuer die Flask-Applikation.

Laedt Einstellungen aus Umgebungsvariablen (.env-Datei)
und stellt sie der Applikation zur Verfuegung.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Basis-Konfigurationsklasse."""

    SECRET_KEY = os.environ.get('SECRET_KEY', 'J6EBdDV2Y9Jp72rrc7m7H4tD08sY9mpR')

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'postgresql://testuser01:TpW20262235n+vrgd@localhost:5432/zeiterfassung_db'
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
