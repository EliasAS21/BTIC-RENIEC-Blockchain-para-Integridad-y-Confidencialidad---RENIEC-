# auth.py
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from flask import session, jsonify

def hash_password(password):
    return generate_password_hash(password)

def verificar_password(password, password_hash):
    return check_password_hash(password_hash, password)

def requiere_auth(roles_permitidos):
    def decorador(f):
        @wraps(f)
        def funcion_decorada(*args, **kwargs):
            if 'usuario_id' not in session:
                return jsonify({'error': 'No autenticado'}), 401
            
            if session.get('rol') not in roles_permitidos:
                return jsonify({'error': 'No autorizado'}), 403
            
            return f(*args, **kwargs)
        return funcion_decorada
    return decorador