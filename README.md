# BTIC-RENIEC (Blockchain para Integridad y Confidencialidad - RENIEC)

Aplicativo web educativo que simula una plataforma de control y gestión de accesos a datos personales cumpliendo los 7 principios del RGPD. Incluye frontend en HTML/CSS/JS y backend en Flask con SQLite y una blockchain simulada.

---

## Contenido
- **[Arquitectura y estructura](#arquitectura-y-estructura)**
- **[Instalación y ejecución](#instalación-y-ejecución)**
- **[Usuarios y datos de prueba](#usuarios-y-datos-de-prueba)**
- **[Cómo funciona cada parte](#cómo-funciona-cada-parte)**
- **[Implementación de la blockchain simulada](#implementación-de-la-blockchain-simulada)**
- **[Endoints del API](#endpoints-del-api)**
- **[Validaciones RGPD y funcionales](#validaciones-rgpd-y-funcionales)**
- **[7 Principios RGPD y dónde se implementan](#7-principios-rgpd-y-dónde-se-implementan)**
- **[Notas de seguridad y producción](#notas-de-seguridad-y-producción)**

---

## Arquitectura y estructura
Directorio base del proyecto:
```
btic-reniec/
├── backend/
│   ├── app.py                 # App Flask, rutas y bootstrap de datos
│   ├── models.py              # Modelos SQLAlchemy (Usuario, Ciudadano, Entidad, Transaccion, Consentimiento)
│   ├── blockchain.py          # Simulación simple de blockchain (hashes y verificación)
│   ├── auth.py                # Autenticación (hash de contraseñas, decorador de roles)
│   ├── validators.py          # Validaciones RGPD y de negocio
│   ├── database.db            # SQLite generado al iniciar
│   └── requirements.txt       # Dependencias Python
│
├── frontend/
│   ├── index.html             # Login
│   ├── ciudadano.html         # Panel ciudadano
│   ├── entidad.html           # Panel entidad autorizada
│   ├── auditor.html           # Panel auditor
│   ├── css/
│   │   ├── styles.css         # Estilos globales y componentes base
│   │   ├── dashboard.css      # Estilos de dashboards/tablas
│   │   └── components.css     # Componentes reutilizables (modals, toasts, etc.)
│   └── js/
│       ├── api.js             # Cliente API, sesión y logout
│       ├── main.js            # Lógica de login
│       ├── charts.js          # Gráficos en canvas (sin librerías externas)
│       └── blockchain.js      # Render de la cadena de bloques
│
└── README.md                  # Este documento
```

---

## Instalación y ejecución
Requiere Python 3.8+.

1) Crear entorno virtual (opcional, recomendado)
```
python -m venv .venv
```
2) Actualizar pip del venv
```
./.venv/Scripts/python.exe -m pip install --upgrade pip
```
3) Instalar dependencias del backend
```
./.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
```
4) Iniciar el backend
```
./.venv/Scripts/python.exe backend/app.py
```
Backend en: http://127.0.0.1:5000

5) Abrir el frontend
- Opción simple: abrir `frontend/index.html` en el navegador.
- Si hay problemas de sesión por `file://`, servir estático:
```
python -m http.server 8000
```
Abrir: http://127.0.0.1:8000/frontend/index.html

---

## Usuarios y datos de prueba
- **Ciudadanos**:
  - `juan.perez@mail.com / ciudadano123` (DNI 12345678)
  - `maria.garcia@mail.com / ciudadano123` (DNI 87654321)
- **Entidades**:
  - `bcp@entidad.com / entidad123` (Permisos: nombre,dni,direccion)
  - `sunat@entidad.com / entidad123` (Permisos: nombre,dni,direccion,telefono,email)
  - `telefonica@entidad.com / entidad123` (Permisos: nombre,dni,telefono)
- **Auditor**: 
  - `auditor@reniec.gob.pe / auditor123`

> Los datos de prueba y consentimientos se inicializan en `backend/app.py` dentro de `inicializar_datos()`.

---

## Cómo funciona cada parte

- **Login (`frontend/index.html`, `frontend/js/main.js`, `frontend/js/api.js`)**
  - Envía `email` y `password` a `/api/auth/login`.
  - Guarda en `localStorage` `usuario {id, nombre, email, rol}`.
  - Redirige según rol: ciudadano → `ciudadano.html`, entidad → `entidad.html`, auditor → `auditor.html`.
  - `logout()` cierra sesión en backend y limpia `localStorage`.

- **Panel Ciudadano (`frontend/ciudadano.html`)**
  - Dashboard: `/api/ciudadano/dashboard` (últimos 30 días, accesos por entidad y recientes).
  - Historial: `/api/ciudadano/historial` (incluye estado, hash, expiración para retención).
  - Permisos: `/api/ciudadano/consentimientos` y POST a `/api/ciudadano/consentimiento` para activar/revocar y granularidad de datos.

- **Panel Entidad (`frontend/entidad.html`)**
  - Solicita acceso con DNI, tipos de datos, finalidad y justificación a `/api/entidad/solicitar-acceso`.
  - Respuesta con `estado`, `hash` y si fue marcado como `sospechoso`.
  - Historial de solicitudes en `/api/entidad/historial`.

- **Panel Auditor (`frontend/auditor.html`)**
  - Estadísticas globales: `/api/auditor/estadisticas`.
  - Listado con filtros: `/api/auditor/transacciones`.
  - Verificador blockchain: `/api/auditor/verificar-blockchain` y visualización `/api/blockchain/cadena`.
  - Exportación CSV desde el frontend.

- **Estilos y UI (`frontend/css/*.css`)**
  - `styles.css`: variables, formularios, botones, layout de login, badges, alerts.
  - `dashboard.css`: sidebar, tablas, cards, bloques.
  - `components.css`: modals, tooltips, toasts, skeleton, tabs, indicadores de retención.

---

## Implementación de la blockchain simulada
- **Archivo**: `backend/blockchain.py`
- Cada transacción genera un bloque con:
  - `index`, `timestamp` (ISO), `data` (DNI hasheado en app real; aquí es educativo), `hash_anterior`, `hash`.
- El hash se calcula con `SHA-256` sobre: `hash_anterior + data(serializado) + timestamp`.
- `verificar_cadena()` recorre y valida integridad de enlaces y hashes calculados.
- El backend añade bloques en:
  - `app.py` → en `inicializar_datos()` (histórico) y en `/api/entidad/solicitar-acceso` (nuevas transacciones).

---

## Endpoints del API
- `POST /api/auth/login` → {success, rol, usuario}
- `POST /api/auth/logout` → {success}
- `GET /api/ciudadano/dashboard` → requiere rol `ciudadano`.
- `GET /api/ciudadano/historial` → requiere rol `ciudadano`.
- `GET /api/ciudadano/consentimientos` → requiere rol `ciudadano`.
- `POST /api/ciudadano/consentimiento` → requiere rol `ciudadano`.
- `POST /api/entidad/solicitar-acceso` → requiere rol `entidad`.
- `GET /api/entidad/historial` → requiere rol `entidad`.
- `GET /api/auditor/transacciones` → requiere rol `auditor`.
- `GET /api/auditor/estadisticas` → requiere rol `auditor`.
- `GET /api/auditor/verificar-blockchain` → requiere rol `auditor`.
- `GET /api/entidades` → listado público de entidades y permisos.
- `GET /api/blockchain/cadena` → requiere rol `auditor`.

> El control de acceso por roles se implementa con el decorador `@requiere_auth()` en `backend/auth.py`.

---

## Validaciones RGPD y funcionales
- **Validaciones de solicitud**: `backend/validators.py`
  - `validar_solicitud_acceso`: finalidad (>=10 chars), justificación (>=20 chars), al menos un tipo de dato.
  - `validar_permisos_entidad`: evita que una entidad solicite tipos no permitidos por sus permisos.
  - `marcar_acceso_sospechoso`: fuera de horario laboral (08:00–18:00) o fines de semana.
- **Consentimientos**: `backend/app.py`
  - Verifica consentimiento activo y coincidencia de tipos permitidos con lo solicitado.
- **Retención**: fecha de expiración de transacciones (`+730 días`) y visualización del tiempo restante en el historial del ciudadano.

---

## 7 Principios RGPD y dónde se implementan

- **1. Limitación del almacenamiento**
  - `backend/models.py` → `Transaccion.fecha_expiracion`.
  - `backend/app.py` → asignación automática de expiración (+730 días).
  - `frontend/ciudadano.html` → columna "Retención" y componente `retention-indicator` disponible en `components.css`.

- **2. Integridad y confidencialidad**
  - Blockchain simulada con hashes en `backend/blockchain.py`.
  - Registro inmutable por bloque; validación en `/api/auditor/verificar-blockchain`.
  - Control de acceso basado en roles con `@requiere_auth` en `backend/auth.py`.
  - Hash de contraseñas con `werkzeug.security` en `backend/auth.py`.

- **3. Responsabilidad**
  - Panel de auditoría con filtros y exportación en `frontend/auditor.html`.
  - Trazabilidad por entidad, ciudadano, tipos de dato y hash de transacción.

- **4. Licitud, equidad y transparencia**
  - Historial completo visible al ciudadano en `frontend/ciudadano.html`.
  - Propósito/finalidad visible en todas las vistas y solicitado en formularios.
  - Notificaciones visuales de estados y sospechas (badges/alerts en UI).

- **5. Limitación de la finalidad**
  - `validators.py` valida finalidad obligatoria específica.
  - Backend comprueba que la finalidad se envía y se registra por transacción.

- **6. Minimización de datos**
  - Selección granular de tipos de datos en `frontend/entidad.html`.
  - `validar_permisos_entidad` impide solicitar más de lo permitido.
  - Gestión granular de consentimiento por entidad/tipo en panel ciudadano.

- **7. Exactitud**
  - Historial y datos del ciudadano precargados; posibilidad de auditar inconsistencias.
  - Se deja la extensión de "reportar/corregir" como mejora: agregar endpoint y UI para actualización y trazabilidad de cambios.

> Nota: Esta app es educativa. En producción, cifrar datos sensibles en reposo/ tránsito, usar JWT y/OAuth2, y procesos formales de rectificación (exactitud).

---

## Notas de seguridad y producción
- El frontend usa `localStorage` para simular sesión; en producción usar JWT con expiración y refresh tokens.
- Configurar CORS por origen restringido en `Flask-CORS`.
- Encriptar PII; no exponer DNI en claro. Aquí se deja claro el carácter didáctico.
- Registro y monitoreo de accesos con herramientas SIEM y almacenamiento WORM para auditoría real.

---

## Licencia
Uso educativo/demostrativo. Ajustar a políticas de tu organización antes de despliegue en producción.
