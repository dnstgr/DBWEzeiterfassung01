"""Blueprint fuer die Hauptseiten der Anwendung.

Einfache Aufgabenliste mit Start/Stop-Timer und CSV-Export.
"""

import csv
import io
from flask import Blueprint, render_template, redirect, url_for, flash, request, Response
from flask_login import login_required, current_user
from datetime import datetime, timezone
from app import db
from app.models import TimeEntry

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
@login_required
def index():
    """Zeigt die Aufgabenliste des aktuellen Benutzers."""
    entries = TimeEntry.query.filter_by(user_id=current_user.id) \
        .order_by(TimeEntry.created_at.desc()).all()

    # Gesamtzeit berechnen
    total_seconds = sum(e.duration_seconds or 0 for e in entries)

    return render_template('index.html', entries=entries, total_seconds=total_seconds)


@main_bp.route('/add', methods=['POST'])
@login_required
def add_entry():
    """Erstellt einen neuen leeren Zeiteintrag."""
    entry = TimeEntry(
        user_id=current_user.id,
        description='',
        status='Idle'
    )
    db.session.add(entry)
    db.session.commit()
    return redirect(url_for('main.index'))


@main_bp.route('/update/<int:entry_id>', methods=['POST'])
@login_required
def update_entry(entry_id):
    """Aktualisiert die Beschreibung eines Zeiteintrags."""
    entry = db.session.get(TimeEntry, entry_id)
    if entry is None or entry.user_id != current_user.id:
        flash('Eintrag nicht gefunden.', 'error')
        return redirect(url_for('main.index'))

    description = request.form.get('description', '').strip()
    entry.description = description
    db.session.commit()
    return redirect(url_for('main.index'))


@main_bp.route('/start/<int:entry_id>', methods=['POST'])
@login_required
def start_entry(entry_id):
    """Startet den Timer fuer einen Eintrag."""
    entry = db.session.get(TimeEntry, entry_id)
    if entry is None or entry.user_id != current_user.id:
        flash('Eintrag nicht gefunden.', 'error')
        return redirect(url_for('main.index'))

    if entry.status == 'InProgress':
        flash('Timer laeuft bereits.', 'error')
        return redirect(url_for('main.index'))

    entry.start_timer()
    db.session.commit()
    return redirect(url_for('main.index'))


@main_bp.route('/stop/<int:entry_id>', methods=['POST'])
@login_required
def stop_entry(entry_id):
    """Stoppt den Timer fuer einen Eintrag."""
    entry = db.session.get(TimeEntry, entry_id)
    if entry is None or entry.user_id != current_user.id:
        flash('Eintrag nicht gefunden.', 'error')
        return redirect(url_for('main.index'))

    if entry.status != 'InProgress':
        flash('Timer laeuft nicht.', 'error')
        return redirect(url_for('main.index'))

    entry.stop_timer()
    db.session.commit()
    return redirect(url_for('main.index'))


@main_bp.route('/delete/<int:entry_id>', methods=['POST'])
@login_required
def delete_entry(entry_id):
    """Loescht einen Zeiteintrag."""
    entry = db.session.get(TimeEntry, entry_id)
    if entry is None or entry.user_id != current_user.id:
        flash('Eintrag nicht gefunden.', 'error')
        return redirect(url_for('main.index'))

    db.session.delete(entry)
    db.session.commit()
    flash('Eintrag geloescht.', 'success')
    return redirect(url_for('main.index'))


@main_bp.route('/export')
@login_required
def export_csv():
    """Exportiert alle Zeiteintraege als CSV-Datei."""
    entries = TimeEntry.query.filter_by(user_id=current_user.id) \
        .order_by(TimeEntry.created_at.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output, delimiter=';')
    writer.writerow(['Beschreibung', 'Status', 'Startzeit', 'Endzeit', 'Dauer (Sekunden)', 'Dauer (hh:mm:ss)'])

    for e in entries:
        duration_str = ''
        if e.duration_seconds:
            h = e.duration_seconds // 3600
            m = (e.duration_seconds % 3600) // 60
            s = e.duration_seconds % 60
            duration_str = f'{h:02d}:{m:02d}:{s:02d}'

        writer.writerow([
            e.description,
            e.status,
            e.start_time.strftime('%d.%m.%Y %H:%M:%S') if e.start_time else '',
            e.end_time.strftime('%d.%m.%Y %H:%M:%S') if e.end_time else '',
            e.duration_seconds or 0,
            duration_str
        ])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=zeiteintraege_export.csv'}
    )
