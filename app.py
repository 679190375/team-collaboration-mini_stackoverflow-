from flask import Flask
from config import configure_app
from extensions import db


def create_app():
    app = Flask(__name__, static_folder='../static', template_folder='../templates')
    configure_app(app)

    # Initialize extensions
    db.init_app(app)
    from extensions import jwt
    jwt.init_app(app)

    # Register blueprints
    from routes.auth import auth_bp
    from routes.qa import qa_bp

    # Register API blueprints under logical prefixes
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(qa_bp, url_prefix='/api/qa')

    # Create tables
    with app.app_context():
        db.create_all()

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=False)