# models.py
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Usuario(db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    rol = db.Column(db.String(20), nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.now)

class Ciudadano(db.Model):
    __tablename__ = 'ciudadanos'
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    dni = db.Column(db.String(8), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    direccion = db.Column(db.String(200))
    telefono = db.Column(db.String(20))
    
    usuario = db.relationship('Usuario', backref='ciudadano')

class Entidad(db.Model):
    __tablename__ = 'entidades'
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    permisos = db.Column(db.String(200))
    
    usuario = db.relationship('Usuario', backref='entidad')

class Transaccion(db.Model):
    __tablename__ = 'transacciones'
    id = db.Column(db.Integer, primary_key=True)
    ciudadano_id = db.Column(db.Integer, db.ForeignKey('ciudadanos.id'), nullable=False)
    entidad_id = db.Column(db.Integer, db.ForeignKey('entidades.id'), nullable=False)
    tipo_dato = db.Column(db.String(200), nullable=False)
    finalidad = db.Column(db.String(200), nullable=False)
    justificacion = db.Column(db.Text)
    fecha_hora = db.Column(db.DateTime, default=datetime.now)
    fecha_expiracion = db.Column(db.DateTime)
    hash_blockchain = db.Column(db.String(64))
    estado = db.Column(db.String(20), default='pendiente')
    sospechoso = db.Column(db.Boolean, default=False)
    
    ciudadano = db.relationship('Ciudadano', backref='transacciones')
    entidad = db.relationship('Entidad', backref='transacciones')

class Consentimiento(db.Model):
    __tablename__ = 'consentimientos'
    id = db.Column(db.Integer, primary_key=True)
    ciudadano_id = db.Column(db.Integer, db.ForeignKey('ciudadanos.id'), nullable=False)
    entidad_id = db.Column(db.Integer, db.ForeignKey('entidades.id'), nullable=False)
    tipos_dato_permitidos = db.Column(db.String(200))
    activo = db.Column(db.Boolean, default=True)
    fecha_otorgamiento = db.Column(db.DateTime, default=datetime.now)
    
    ciudadano = db.relationship('Ciudadano', backref='consentimientos')
    entidad = db.relationship('Entidad', backref='consentimientos')