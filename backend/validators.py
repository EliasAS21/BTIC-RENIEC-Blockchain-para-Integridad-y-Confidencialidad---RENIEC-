# validators.py
from datetime import datetime, time

def validar_solicitud_acceso(data, entidad, ciudadano):
    if not data.get('finalidad') or len(data['finalidad'].strip()) < 10:
        return {
            'valido': False,
            'mensaje': 'La finalidad debe ser específica y tener al menos 10 caracteres'
        }
    
    if not data.get('tipos_dato') or len(data['tipos_dato']) == 0:
        return {
            'valido': False,
            'mensaje': 'Debe especificar al menos un tipo de dato'
        }
    
    if not data.get('justificacion') or len(data['justificacion'].strip()) < 20:
        return {
            'valido': False,
            'mensaje': 'La justificación debe ser detallada (mínimo 20 caracteres)'
        }
    
    return {'valido': True}

def validar_permisos_entidad(tipos_dato_solicitados, entidad):
    permisos = entidad.permisos.split(',')
    
    for tipo in tipos_dato_solicitados:
        if tipo not in permisos:
            return {
                'valido': False,
                'mensaje': f'La entidad no tiene permisos para acceder a: {tipo}'
            }
    
    return {'valido': True}

def marcar_acceso_sospechoso(transaccion):
    hora_actual = datetime.now().time()
    hora_inicio_laboral = time(8, 0)
    hora_fin_laboral = time(18, 0)
    
    if not (hora_inicio_laboral <= hora_actual <= hora_fin_laboral):
        return True
    
    dia_semana = datetime.now().weekday()
    if dia_semana >= 5:
        return True
    
    return False