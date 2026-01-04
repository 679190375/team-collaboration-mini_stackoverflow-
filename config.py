import os
from dotenv import load_dotenv


def configure_app(app):
    # Load .env
    load_dotenv()

    # Database configuration
    database_url = os.environ.get('DATABASE_URL')
    if database_url:
        if database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)
        app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    else:
        db_user = os.getenv('DB_USER', 'postgres')
        db_password = os.getenv('DB_PASSWORD', '')
        db_host = os.getenv('DB_HOST', 'localhost')
        db_port = os.getenv('DB_PORT', '5432')
        db_name = os.getenv('DB_NAME', 'mini-stack')
        app.config['SQLALCHEMY_DATABASE_URI'] = (
            f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
        )

    # Secret key
    secret_key = os.environ.get('SECRET_KEY')
    if not secret_key:
        import secrets
        secret_key = secrets.token_hex(32)
    app.config['SECRET_KEY'] = secret_key
    # JWT configuration (use separate key or fall back to SECRET_KEY)
    app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', secret_key)
    # Optionally configure token expiry via env (in seconds)
    jwt_expires = os.getenv('JWT_ACCESS_EXPIRES')
    if jwt_expires:
        try:
            app.config['JWT_ACCESS_TOKEN_EXPIRES'] = int(jwt_expires)
        except ValueError:
            pass
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
