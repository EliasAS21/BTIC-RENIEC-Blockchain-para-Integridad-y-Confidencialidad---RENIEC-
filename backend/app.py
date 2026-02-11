# app.py
from flask import Flask, request, jsonify, session
from flask_cors import CORS
from datetime import datetime, timedelta
import secrets
from models import db, Usuario, Ciudadano, Entidad, Transaccion, Consentimiento
from blockchain import Blockchain
from auth import verificar_password, hash_password, requiere_auth
from validators import validar_solicitud_acceso, validar_permisos_entidad, marcar_acceso_sospechoso
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(32)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
CORS(app, supports_credentials=True)

blockchain = Blockchain()

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    usuario = Usuario.query.filter_by(email=data['email']).first()
    
    if usuario and verificar_password(data['password'], usuario.password_hash):
        session['usuario_id'] = usuario.id
        session['rol'] = usuario.rol
        return jsonify({
            'success': True,
            'rol': usuario.rol,
            'usuario': {
                'id': usuario.id,
                'nombre': usuario.nombre,
                'email': usuario.email
            }
        })
    
    return jsonify({'success': False, 'mensaje': 'Credenciales inválidas'}), 401

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True})

@app.route('/api/ciudadano/dashboard', methods=['GET'])
@requiere_auth(['ciudadano'])
def dashboard_ciudadano():
    usuario_id = session.get('usuario_id')
    ciudadano = Ciudadano.query.filter_by(usuario_id=usuario_id).first()
    
    fecha_limite = datetime.now() - timedelta(days=30)
    accesos_recientes = Transaccion.query.filter(
        Transaccion.ciudadano_id == ciudadano.id,
        Transaccion.fecha_hora >= fecha_limite
    ).order_by(Transaccion.fecha_hora.desc()).all()
    
    accesos_por_entidad = {}
    for acceso in accesos_recientes:
        entidad_nombre = acceso.entidad.nombre
        accesos_por_entidad[entidad_nombre] = accesos_por_entidad.get(entidad_nombre, 0) + 1
    
    return jsonify({
        'total_accesos': len(accesos_recientes),
        'accesos_por_entidad': accesos_por_entidad,
        'accesos_recientes': [{
            'id': a.id,
            'entidad': a.entidad.nombre,
            'fecha_hora': a.fecha_hora.isoformat(),
            'tipo_dato': a.tipo_dato,
            'finalidad': a.finalidad,
            'hash': a.hash_blockchain,
            'estado': a.estado,
            'sospechoso': a.sospechoso
        } for a in accesos_recientes[:10]]
    })

@app.route('/api/ciudadano/historial', methods=['GET'])
@requiere_auth(['ciudadano'])
def historial_ciudadano():
    usuario_id = session.get('usuario_id')
    ciudadano = Ciudadano.query.filter_by(usuario_id=usuario_id).first()
    
    transacciones = Transaccion.query.filter_by(ciudadano_id=ciudadano.id).order_by(Transaccion.fecha_hora.desc()).all()
    
    return jsonify([{
        'id': t.id,
        'entidad': t.entidad.nombre,
        'fecha_hora': t.fecha_hora.isoformat(),
        'tipo_dato': t.tipo_dato,
        'finalidad': t.finalidad,
        'justificacion': t.justificacion,
        'hash': t.hash_blockchain,
        'estado': t.estado,
        'sospechoso': t.sospechoso,
        'fecha_expiracion': t.fecha_expiracion.isoformat() if t.fecha_expiracion else None
    } for t in transacciones])

@app.route('/api/entidad/perfil', methods=['GET'])
@requiere_auth(['entidad'])
def perfil_entidad():
    usuario_id = session.get('usuario_id')
    entidad = Entidad.query.filter_by(usuario_id=usuario_id).first()
    if not entidad:
        return jsonify({'error': 'Entidad no encontrada'}), 404
    usuario = Usuario.query.get(usuario_id)
    return jsonify({
        'nombre': entidad.nombre,
        'permisos': entidad.permisos.split(',') if entidad.permisos else [],
        'email': usuario.email if usuario else ''
    })

@app.route('/api/ciudadano/consentimientos', methods=['GET'])
@requiere_auth(['ciudadano'])
def obtener_consentimientos():
    usuario_id = session.get('usuario_id')
    ciudadano = Ciudadano.query.filter_by(usuario_id=usuario_id).first()
    
    consentimientos = Consentimiento.query.filter_by(ciudadano_id=ciudadano.id).all()
    
    return jsonify([{
        'id': c.id,
        'entidad': c.entidad.nombre,
        'entidad_id': c.entidad_id,
        'tipos_dato_permitidos': c.tipos_dato_permitidos.split(','),
        'activo': c.activo,
        'fecha_otorgamiento': c.fecha_otorgamiento.isoformat()
    } for c in consentimientos])

@app.route('/api/ciudadano/consentimiento', methods=['POST'])
@requiere_auth(['ciudadano'])
def gestionar_consentimiento():
    data = request.json
    usuario_id = session.get('usuario_id')
    ciudadano = Ciudadano.query.filter_by(usuario_id=usuario_id).first()
    
    consentimiento = Consentimiento.query.filter_by(
        ciudadano_id=ciudadano.id,
        entidad_id=data['entidad_id']
    ).first()
    
    if consentimiento:
        consentimiento.activo = data['activo']
        if 'tipos_dato_permitidos' in data:
            consentimiento.tipos_dato_permitidos = ','.join(data['tipos_dato_permitidos'])
    else:
        consentimiento = Consentimiento(
            ciudadano_id=ciudadano.id,
            entidad_id=data['entidad_id'],
            tipos_dato_permitidos=','.join(data['tipos_dato_permitidos']),
            activo=data['activo']
        )
        db.session.add(consentimiento)
    
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/ciudadano/perfil', methods=['GET'])
@requiere_auth(['ciudadano'])
def perfil_ciudadano():
    usuario_id = session.get('usuario_id')
    ciudadano = Ciudadano.query.filter_by(usuario_id=usuario_id).first()
    if not ciudadano:
        return jsonify({'error': 'Ciudadano no encontrado'}), 404
    return jsonify({
        'nombre': ciudadano.nombre,
        'dni': ciudadano.dni,
        'direccion': ciudadano.direccion,
        'telefono': ciudadano.telefono,
        'email': Usuario.query.get(ciudadano.usuario_id).email
    })

@app.route('/api/entidad/solicitar-acceso', methods=['POST'])
@requiere_auth(['entidad'])
def solicitar_acceso():
    data = request.json
    usuario_id = session.get('usuario_id')
    entidad = Entidad.query.filter_by(usuario_id=usuario_id).first()
    
    ciudadano = Ciudadano.query.filter_by(dni=data['dni_ciudadano']).first()
    if not ciudadano:
        return jsonify({'success': False, 'mensaje': 'Ciudadano no encontrado'}), 404
    
    validacion = validar_solicitud_acceso(data, entidad, ciudadano)
    if not validacion['valido']:
        return jsonify({'success': False, 'mensaje': validacion['mensaje']}), 400
    
    validacion_permisos = validar_permisos_entidad(data['tipos_dato'], entidad)
    if not validacion_permisos['valido']:
        return jsonify({'success': False, 'mensaje': validacion_permisos['mensaje']}), 403
    
    consentimiento = Consentimiento.query.filter_by(
        ciudadano_id=ciudadano.id,
        entidad_id=entidad.id,
        activo=True
    ).first()
    
    if not consentimiento:
        estado = 'rechazado'
        mensaje_estado = 'Sin consentimiento del ciudadano'
    else:
        tipos_permitidos = consentimiento.tipos_dato_permitidos.split(',')
        if all(tipo in tipos_permitidos for tipo in data['tipos_dato']):
            estado = 'aprobado'
            mensaje_estado = 'Acceso aprobado'
        else:
            estado = 'rechazado'
            mensaje_estado = 'Datos solicitados no autorizados'
    
    transaccion = Transaccion(
        ciudadano_id=ciudadano.id,
        entidad_id=entidad.id,
        tipo_dato=','.join(data['tipos_dato']),
        finalidad=data['finalidad'],
        justificacion=data['justificacion'],
        estado=estado,
        fecha_expiracion=datetime.now() + timedelta(days=730)
    )
    
    sospechoso = marcar_acceso_sospechoso(transaccion)
    transaccion.sospechoso = sospechoso
    
    hash_anterior = blockchain.obtener_ultimo_hash()
    hash_nuevo = blockchain.agregar_bloque({
        'ciudadano_dni': ciudadano.dni,
        'entidad': entidad.nombre,
        'tipo_dato': ','.join(data['tipos_dato']),
        'finalidad': data['finalidad'],
        'timestamp': datetime.now().isoformat()
    })
    
    transaccion.hash_blockchain = hash_nuevo
    
    db.session.add(transaccion)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'estado': estado,
        'mensaje': mensaje_estado,
        'hash': hash_nuevo,
        'sospechoso': sospechoso
    })

@app.route('/api/entidad/historial', methods=['GET'])
@requiere_auth(['entidad'])
def historial_entidad():
    usuario_id = session.get('usuario_id')
    entidad = Entidad.query.filter_by(usuario_id=usuario_id).first()
    
    transacciones = Transaccion.query.filter_by(entidad_id=entidad.id).order_by(Transaccion.fecha_hora.desc()).all()
    
    return jsonify([{
        'id': t.id,
        'ciudadano_dni': t.ciudadano.dni,
        'fecha_hora': t.fecha_hora.isoformat(),
        'tipo_dato': t.tipo_dato,
        'finalidad': t.finalidad,
        'estado': t.estado,
        'hash': t.hash_blockchain
    } for t in transacciones])

@app.route('/api/auditor/transacciones', methods=['GET'])
@requiere_auth(['auditor'])
def listar_transacciones():
    filtros = request.args
    query = Transaccion.query
    
    if 'fecha_desde' in filtros:
        query = query.filter(Transaccion.fecha_hora >= datetime.fromisoformat(filtros['fecha_desde']))
    if 'fecha_hasta' in filtros:
        query = query.filter(Transaccion.fecha_hora <= datetime.fromisoformat(filtros['fecha_hasta']))
    if 'entidad_id' in filtros:
        query = query.filter(Transaccion.entidad_id == int(filtros['entidad_id']))
    if 'estado' in filtros:
        query = query.filter(Transaccion.estado == filtros['estado'])
    if 'sospechoso' in filtros:
        query = query.filter(Transaccion.sospechoso == (filtros['sospechoso'] == 'true'))
    
    transacciones = query.order_by(Transaccion.fecha_hora.desc()).all()
    
    return jsonify([{
        'id': t.id,
        'ciudadano_dni': t.ciudadano.dni,
        'ciudadano_nombre': t.ciudadano.nombre,
        'entidad': t.entidad.nombre,
        'fecha_hora': t.fecha_hora.isoformat(),
        'tipo_dato': t.tipo_dato,
        'finalidad': t.finalidad,
        'estado': t.estado,
        'sospechoso': t.sospechoso,
        'hash': t.hash_blockchain
    } for t in transacciones])

@app.route('/api/auditor/estadisticas', methods=['GET'])
@requiere_auth(['auditor'])
def estadisticas_globales():
    total_transacciones = Transaccion.query.count()
    transacciones_aprobadas = Transaccion.query.filter_by(estado='aprobado').count()
    transacciones_rechazadas = Transaccion.query.filter_by(estado='rechazado').count()
    transacciones_sospechosas = Transaccion.query.filter_by(sospechoso=True).count()
    
    entidades = Entidad.query.all()
    accesos_por_entidad = {}
    for entidad in entidades:
        count = Transaccion.query.filter_by(entidad_id=entidad.id).count()
        accesos_por_entidad[entidad.nombre] = count
    
    return jsonify({
        'total_transacciones': total_transacciones,
        'aprobadas': transacciones_aprobadas,
        'rechazadas': transacciones_rechazadas,
        'sospechosas': transacciones_sospechosas,
        'accesos_por_entidad': accesos_por_entidad
    })

@app.route('/api/auditor/verificar-blockchain', methods=['GET'])
@requiere_auth(['auditor'])
def verificar_blockchain():
    es_valido = blockchain.verificar_cadena()
    return jsonify({
        'valido': es_valido,
        'total_bloques': len(blockchain.cadena)
    })

@app.route('/api/entidades', methods=['GET'])
def listar_entidades():
    entidades = Entidad.query.all()
    return jsonify([{
        'id': e.id,
        'nombre': e.nombre,
        'permisos': e.permisos.split(',')
    } for e in entidades])

@app.route('/api/ciudadanos', methods=['GET'])
@requiere_auth(['entidad'])
def listar_ciudadanos():
    ciudadanos = Ciudadano.query.all()
    return jsonify([{
        'dni': c.dni,
        'nombre': c.nombre
    } for c in ciudadanos])

@app.route('/api/ciudadanos/<dni>', methods=['GET'])
@requiere_auth(['entidad'])
def detalle_ciudadano(dni):
    c = Ciudadano.query.filter_by(dni=dni).first()
    if not c:
        return jsonify({'error': 'Ciudadano no encontrado'}), 404
    u = Usuario.query.get(c.usuario_id)
    return jsonify({
        'dni': c.dni,
        'nombre': c.nombre,
        'direccion': c.direccion,
        'telefono': c.telefono,
        'email': u.email if u else ''
    })

@app.route('/api/blockchain/cadena', methods=['GET'])
@requiere_auth(['auditor'])
def obtener_cadena():
    return jsonify(blockchain.cadena)

def inicializar_datos():
    with app.app_context():
        db.create_all()
        
        if Usuario.query.count() > 0:
            return
        
        usuarios_data = [
            {'email': 'juan.perez@mail.com', 'password': 'ciudadano123', 'nombre': 'Juan Pérez López', 'rol': 'ciudadano'},
            {'email': 'maria.garcia@mail.com', 'password': 'ciudadano123', 'nombre': 'María García Torres', 'rol': 'ciudadano'},
            {'email': 'bcp@entidad.com', 'password': 'entidad123', 'nombre': 'Banco de Crédito del Perú', 'rol': 'entidad'},
            {'email': 'sunat@entidad.com', 'password': 'entidad123', 'nombre': 'SUNAT', 'rol': 'entidad'},
            {'email': 'telefonica@entidad.com', 'password': 'entidad123', 'nombre': 'Telefónica', 'rol': 'entidad'},
            {'email': 'auditor@reniec.gob.pe', 'password': 'auditor123', 'nombre': 'Auditor RENIEC', 'rol': 'auditor'}
        ]
        
        for data in usuarios_data:
            usuario = Usuario(
                email=data['email'],
                password_hash=hash_password(data['password']),
                nombre=data['nombre'],
                rol=data['rol']
            )
            db.session.add(usuario)
        
        db.session.commit()
        
        ciudadanos_data = [
            {'dni': '12345678', 'nombre': 'Juan Pérez López', 'direccion': 'Av. Arequipa 123, Lima', 'telefono': '999888777', 'email': 'juan.perez@mail.com'},
            {'dni': '87654321', 'nombre': 'María García Torres', 'direccion': 'Jr. Junín 456, Lima', 'telefono': '988777666', 'email': 'maria.garcia@mail.com'}
        ]
        
        for data in ciudadanos_data:
            usuario = Usuario.query.filter_by(email=data['email']).first()
            ciudadano = Ciudadano(
                usuario_id=usuario.id,
                dni=data['dni'],
                nombre=data['nombre'],
                direccion=data['direccion'],
                telefono=data['telefono']
            )
            db.session.add(ciudadano)
        
        db.session.commit()
        
        entidades_data = [
            {'nombre': 'Banco de Crédito del Perú', 'permisos': 'nombre,dni,direccion', 'email': 'bcp@entidad.com'},
            {'nombre': 'SUNAT', 'permisos': 'nombre,dni,direccion,telefono,email', 'email': 'sunat@entidad.com'},
            {'nombre': 'Telefónica', 'permisos': 'nombre,dni,telefono', 'email': 'telefonica@entidad.com'}
        ]
        
        for data in entidades_data:
            usuario = Usuario.query.filter_by(email=data['email']).first()
            entidad = Entidad(
                usuario_id=usuario.id,
                nombre=data['nombre'],
                permisos=data['permisos']
            )
            db.session.add(entidad)
        
        db.session.commit()
        
        ciudadano1 = Ciudadano.query.filter_by(dni='12345678').first()
        ciudadano2 = Ciudadano.query.filter_by(dni='87654321').first()
        entidad_bcp = Entidad.query.filter_by(nombre='Banco de Crédito del Perú').first()
        entidad_sunat = Entidad.query.filter_by(nombre='SUNAT').first()
        entidad_telefonica = Entidad.query.filter_by(nombre='Telefónica').first()
        
        consentimientos = [
            Consentimiento(ciudadano_id=ciudadano1.id, entidad_id=entidad_bcp.id, tipos_dato_permitidos='nombre,dni,direccion', activo=True),
            Consentimiento(ciudadano_id=ciudadano1.id, entidad_id=entidad_sunat.id, tipos_dato_permitidos='nombre,dni,direccion,telefono', activo=True),
            Consentimiento(ciudadano_id=ciudadano2.id, entidad_id=entidad_telefonica.id, tipos_dato_permitidos='nombre,dni,telefono', activo=True)
        ]
        
        for consentimiento in consentimientos:
            db.session.add(consentimiento)
        
        db.session.commit()
        
        transacciones_data = [
            {'ciudadano': ciudadano1, 'entidad': entidad_bcp, 'tipo_dato': 'nombre,dni,direccion', 'finalidad': 'Apertura de cuenta', 'justificacion': 'Validación de identidad', 'estado': 'aprobado', 'dias_atras': 5},
            {'ciudadano': ciudadano1, 'entidad': entidad_sunat, 'tipo_dato': 'nombre,dni', 'finalidad': 'Verificación tributaria', 'justificacion': 'Auditoría fiscal', 'estado': 'aprobado', 'dias_atras': 10},
            {'ciudadano': ciudadano1, 'entidad': entidad_bcp, 'tipo_dato': 'direccion', 'finalidad': 'Actualización de datos', 'justificacion': 'Envío de correspondencia', 'estado': 'aprobado', 'dias_atras': 15},
            {'ciudadano': ciudadano2, 'entidad': entidad_telefonica, 'tipo_dato': 'nombre,dni,telefono', 'finalidad': 'Contratación de servicio', 'justificacion': 'Verificación de identidad', 'estado': 'aprobado', 'dias_atras': 3},
            {'ciudadano': ciudadano1, 'entidad': entidad_sunat, 'tipo_dato': 'nombre,dni,direccion,telefono', 'finalidad': 'Fiscalización', 'justificacion': 'Proceso de auditoría', 'estado': 'aprobado', 'dias_atras': 20},
            {'ciudadano': ciudadano2, 'entidad': entidad_bcp, 'tipo_dato': 'nombre,dni', 'finalidad': 'Consulta crediticia', 'justificacion': 'Evaluación de crédito', 'estado': 'rechazado', 'dias_atras': 7},
            {'ciudadano': ciudadano1, 'entidad': entidad_telefonica, 'tipo_dato': 'nombre,telefono', 'finalidad': 'Actualización de plan', 'justificacion': 'Cambio de tarifa', 'estado': 'rechazado', 'dias_atras': 12},
            {'ciudadano': ciudadano2, 'entidad': entidad_sunat, 'tipo_dato': 'nombre,dni', 'finalidad': 'Verificación de RUC', 'justificacion': 'Consulta de contribuyente', 'estado': 'rechazado', 'dias_atras': 25},
            {'ciudadano': ciudadano1, 'entidad': entidad_bcp, 'tipo_dato': 'nombre,dni', 'finalidad': 'Verificación de identidad', 'justificacion': 'Transacción bancaria', 'estado': 'aprobado', 'dias_atras': 2},
            {'ciudadano': ciudadano2, 'entidad': entidad_telefonica, 'tipo_dato': 'telefono', 'finalidad': 'Soporte técnico', 'justificacion': 'Resolución de incidencia', 'estado': 'aprobado', 'dias_atras': 8}
        ]
        
        for data in transacciones_data:
            fecha = datetime.now() - timedelta(days=data['dias_atras'])
            transaccion = Transaccion(
                ciudadano_id=data['ciudadano'].id,
                entidad_id=data['entidad'].id,
                tipo_dato=data['tipo_dato'],
                finalidad=data['finalidad'],
                justificacion=data['justificacion'],
                estado=data['estado'],
                fecha_hora=fecha,
                fecha_expiracion=fecha + timedelta(days=730),
                sospechoso=False
            )
            
            hash_blockchain = blockchain.agregar_bloque({
                'ciudadano_dni': data['ciudadano'].dni,
                'entidad': data['entidad'].nombre,
                'tipo_dato': data['tipo_dato'],
                'finalidad': data['finalidad'],
                'timestamp': fecha.isoformat()
            })
            transaccion.hash_blockchain = hash_blockchain
            
            db.session.add(transaccion)
        
        db.session.commit()

if __name__ == '__main__':
    inicializar_datos()
    app.run(debug=True, port=5000)