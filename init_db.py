from sqlalchemy import inspect, text
from app import create_app, db
from app.models import User


def ensure_schema():
    inspector = inspect(db.engine)

    if 'users' not in inspector.get_table_names() or 'time_entries' not in inspector.get_table_names():
        db.create_all()
        return

    user_columns = {col['name'] for col in inspector.get_columns('users')}
    if 'api_token' not in user_columns:
        db.session.execute(text('ALTER TABLE users ADD COLUMN api_token VARCHAR(64)'))
        db.session.execute(text('CREATE UNIQUE INDEX IF NOT EXISTS ix_users_api_token ON users (api_token)'))
        db.session.commit()


def init_database():
    app = create_app()

    with app.app_context():
        ensure_schema()
        print('Datenbank ist bereit.')

        testuser = User.query.filter_by(username='testuser01').first()
        if testuser is None:
            testuser = User(username='testuser01', email='test@example.com')
            testuser.set_password('TpW20262235n+vrgd')
            testuser.generate_api_token()
            db.session.add(testuser)
            db.session.commit()
            print('Testbenutzer wurde erstellt.')
        else:
            if not testuser.api_token:
                testuser.generate_api_token()
                db.session.commit()
            print('Testbenutzer ist bereits vorhanden.')

        print(f'API-Token: {testuser.api_token}')


if __name__ == '__main__':
    init_database()
