"""Einfache API-Endpunkte fuer externe Clients.

Die API ist bewusst klein gehalten. Sie ermoeglicht eine Anmeldung ohne Browser
und den lesenden Zugriff auf Zeiteintraege per Token.
"""

from flask import Blueprint, jsonify, request
from app.models import User, TimeEntry
from datetime import timezone

api_bp = Blueprint('api', __name__, url_prefix='/api')


def get_token_from_request():
    """Liest ein Bearer-Token aus dem Authorization-Header."""
    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return None
    return auth_header[7:].strip()


def get_api_user():
    """Sucht den Benutzer anhand des API-Tokens."""
    token = get_token_from_request()
    if not token:
        return None
    return User.query.filter_by(api_token=token).first()


@api_bp.route('/login', methods=['POST'])
def api_login():
    """Authentifiziert einen Benutzer und gibt ein API-Token zurueck."""
    data = request.get_json(silent=True) or {}
    username = str(data.get('username', '')).strip()
    password = str(data.get('password', ''))

    if not username or not password:
        return jsonify({'error': 'Benutzername und Passwort sind erforderlich.'}), 400

    user = User.query.filter_by(username=username).first()
    if user is None or not user.check_password(password):
        return jsonify({'error': 'Anmeldung fehlgeschlagen.'}), 401

    if not user.api_token:
        user.generate_api_token()
        from app import db
        db.session.commit()

    return jsonify({
        'token': user.api_token,
        'token_type': 'Bearer',
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
        }
    })


@api_bp.route('/time-entries', methods=['GET'])
def api_time_entries():
    """Liefert alle Zeiteintraege des angemeldeten Benutzers als JSON."""
    user = get_api_user()
    if user is None:
        return jsonify({'error': 'Gueltiges Bearer-Token erforderlich.'}), 401

    entries = TimeEntry.query.filter_by(user_id=user.id).order_by(TimeEntry.created_at.desc()).all()
    result = []
    for entry in entries:
        result.append({
            'id': entry.id,
            'description': entry.description,
            'status': entry.status,
            'start_time': entry.start_time.astimezone(timezone.utc).isoformat() if entry.start_time else None,
            'end_time': entry.end_time.astimezone(timezone.utc).isoformat() if entry.end_time else None,
            'duration_seconds': entry.duration_seconds or 0,
            'created_at': entry.created_at.astimezone(timezone.utc).isoformat() if entry.created_at else None,
        })

    return jsonify({
        'count': len(result),
        'items': result,
    })
