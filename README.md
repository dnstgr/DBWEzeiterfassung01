# Zeiterfassung

Kleine Zeiterfassungs-Webapp mit Flask und PostgreSQL.

## Was die Anwendung kann

- Registrierung und Login mit Benutzerkonto
- Aufgabenliste mit Start-/Stopp-Timer
- Beschreibung pro Eintrag speichern
- Eintraege loeschen
- Gesamtzeit anzeigen
- CSV-Export
- Einfaches REST-API fuer externe Clients

## Voraussetzungen

- Python 3.9 oder neuer
- PostgreSQL
- Debian-VM

## Installation

### 1. Datenbank vorbereiten

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib

sudo -u postgres psql
CREATE DATABASE zeiterfassung_db;
CREATE USER zeiterfassung_user WITH PASSWORD 'sicheres_passwort';
GRANT ALL PRIVILEGES ON DATABASE zeiterfassung_db TO zeiterfassung_user;
ALTER DATABASE zeiterfassung_db OWNER TO zeiterfassung_user;
\q
```

### 2. Virtuelle Umgebung und Pakete

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Umgebungsvariablen setzen

Datei `.env` im Projektordner anlegen:

```env
SECRET_KEY=dein-geheimer-schluessel
DATABASE_URL=postgresql://zeiterfassung_user:sicheres_passwort@localhost:5432/zeiterfassung_db
```

### 4. Datenbank initialisieren

```bash
python init_db.py
```


### 5. Anwendung starten

Entwicklung:

```bash
python run.py
```

Mit Gunicorn:

```bash
gunicorn wsgi:app --bind 0.0.0.0:8000 --workers 2
```

## API kurz testen

Login und Token holen:

```bash
curl -X POST http://127.0.0.1:8000/api/login   -H "Content-Type: application/json"   -d '{"username":"zeiterfassung_user","password":"sicheres_passwort"}'
```

Zeiteintraege lesen:

```bash
curl http://127.0.0.1:8000/api/time-entries   -H "Authorization: Bearer DEIN_TOKEN"
```
