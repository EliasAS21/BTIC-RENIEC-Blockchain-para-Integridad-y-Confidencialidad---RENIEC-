# blockchain.py
import hashlib
import json
from datetime import datetime

class Blockchain:
    def __init__(self):
        self.cadena = []
        self.crear_bloque_genesis()
    
    def crear_bloque_genesis(self):
        bloque_genesis = {
            'index': 0,
            'timestamp': datetime.now().isoformat(),
            'data': 'Bloque Genesis - BTIC-RENIEC',
            'hash_anterior': '0',
            'hash': self.calcular_hash('0', 'Bloque Genesis - BTIC-RENIEC', datetime.now().isoformat())
        }
        self.cadena.append(bloque_genesis)
    
    def calcular_hash(self, hash_anterior, data, timestamp):
        contenido = f"{hash_anterior}{json.dumps(data, sort_keys=True)}{timestamp}"
        return hashlib.sha256(contenido.encode()).hexdigest()
    
    def obtener_ultimo_hash(self):
        if len(self.cadena) > 0:
            return self.cadena[-1]['hash']
        return '0'
    
    def agregar_bloque(self, data):
        hash_anterior = self.obtener_ultimo_hash()
        timestamp = datetime.now().isoformat()
        nuevo_hash = self.calcular_hash(hash_anterior, data, timestamp)
        
        nuevo_bloque = {
            'index': len(self.cadena),
            'timestamp': timestamp,
            'data': data,
            'hash_anterior': hash_anterior,
            'hash': nuevo_hash
        }
        
        self.cadena.append(nuevo_bloque)
        return nuevo_hash
    
    def verificar_cadena(self):
        for i in range(1, len(self.cadena)):
            bloque_actual = self.cadena[i]
            bloque_anterior = self.cadena[i-1]
            
            if bloque_actual['hash_anterior'] != bloque_anterior['hash']:
                return False
            
            hash_calculado = self.calcular_hash(
                bloque_actual['hash_anterior'],
                bloque_actual['data'],
                bloque_actual['timestamp']
            )
            
            if bloque_actual['hash'] != hash_calculado:
                return False
        
        return True