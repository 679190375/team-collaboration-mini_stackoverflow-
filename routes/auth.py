from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token
from extensions import db
from models.user import User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')

    if not username or not email or not password:
        return jsonify({'error': 'username, email and password required'}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'username exists'}), 409

    hashed = generate_password_hash(password, method='pbkdf2:sha256')
    user = User(username=username, email=email, password=hashed)
    db.session.add(user)
    db.session.commit()

    access_token = create_access_token(identity=user.id)
    return jsonify({'message': 'registered', 'user': user.to_dict(), 'access_token': access_token}), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'username and password required'}), 400

    user = User.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.password, password):
        return jsonify({'error': 'invalid credentials'}), 401

    access_token = create_access_token(identity=user.id)
    return jsonify({'message': 'logged_in', 'user': user.to_dict(), 'access_token': access_token})


@auth_bp.route('/logout', methods=['POST'])
def logout():
    # With JWT there is no server-side session to clear by default.
    return jsonify({'message': 'logout endpoint (client should discard token)'}), 200
