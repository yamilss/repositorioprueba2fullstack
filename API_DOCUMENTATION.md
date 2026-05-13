# Documentación API - Sanos y Salvos

Este directorio contiene la documentación Swagger/OpenAPI para todas las APIs del proyecto.

## 📋 APIs Disponibles

### 1. **GeoService** - Ubicaciones Geográficas
**Archivo:** `swagger-geoservice.yaml`
**Puerto:** `8001`
**Base URL:** `http://localhost:8001`

Gestiona ubicaciones geográficas de reportes de mascotas perdidas y encontradas.

**Endpoints principales:**
- `GET /api/ubicaciones` - Listar ubicaciones
- `POST /api/ubicaciones` - Crear nueva ubicación
- `GET /api/ubicaciones/{id}` - Obtener ubicación específica
- `POST /api/ubicaciones/buscar_cercanos` - Buscar en área de proximidad

---

### 2. **UserService** - Gestión de Usuarios
**Archivo:** `swagger-userservice.yaml`
**Puerto:** `8002`
**Base URL:** `http://localhost:8002`

Gestiona usuarios, autenticación y perfiles.

**Endpoints principales:**
- `GET /users` - Listar usuarios
- `POST /users` - Crear usuario
- `GET /users/{id}` - Obtener usuario específico
- `PUT /users/{id}` - Actualizar usuario
- `POST /users/{id}/set_password` - Cambiar contraseña
- `POST /token` - Obtener token JWT
- `POST /token/refresh` - Refrescar token

---

### 3. **Backend for Frontend (BFF)** - Integración
**Archivo:** `swagger-bff.yaml`
**Puerto:** `5000`
**Base URL:** `http://localhost:5000`

Capa intermedia que integra todas las APIs y proporciona endpoints optimizados para el frontend.

**Endpoints principales:**
- `/auth/*` - Autenticación
- `/pets/*` - Gestión de reportes de mascotas
- `/clinics/*` - Información de clínicas
- `/admin/*` - Panel administrativo

---

## 🚀 Cómo Ver la Documentación

### Opción 1: Con Swagger UI (Recomendado)
Necesitas instalar `swagger-ui-express` o similar en cada servicio.

```bash
# GeoService
pip install drf-spectacular
python manage.py spectacular --file schema.yaml

# UserService
pip install drf-spectacular

# BFF (Node.js)
npm install swagger-ui-express
```

### Opción 2: Editor Online
Usa https://editor.swagger.io para ver los archivos YAML:
1. Ve a https://editor.swagger.io
2. Arrastra uno de los archivos `.yaml` al editor
3. O copia el contenido del archivo en el editor

### Opción 3: VSCode
Instala la extensión "Swagger Viewer" en VSCode:
1. Busca "Swagger Viewer" en la tienda de extensiones
2. Haz clic derecho en cualquier archivo `.yaml`
3. Selecciona "Preview Swagger"

---

## 🔄 Flujo de Integración

```
Frontend (React)
    ↓
BFF (Node.js - Puerto 5000)
    ↓
    ├─→ GeoService (Django - Puerto 8001)
    ├─→ UserService (Django - Puerto 8002)
    └─→ AuthService (Django - Puerto 8003)
```

---

## 📝 Ejemplos de Uso

### Buscar Mascotas Cercanas

```bash
curl -X POST http://localhost:5000/api/pets \
  -H "Content-Type: application/json" \
  -d '{
    "lat": -33.8688,
    "lng": -74.2093,
    "radius": 10,
    "type": "missing"
  }'
```

### Obtener Detalles del Usuario

```bash
curl http://localhost:8002/users/1/
```

### Buscar Ubicaciones por Proximidad

```bash
curl -X POST http://localhost:8001/api/ubicaciones/buscar_cercanos/ \
  -H "Content-Type: application/json" \
  -d '{
    "latitud": -33.8688,
    "longitud": -74.2093,
    "radio_km": 10
  }'
```

---

## 🔐 Autenticación

### UserService
- Usa **JWT (JSON Web Tokens)**
- Endpoint: `POST /token`
- Response:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### GeoService
- **Abierto** (AllowAny) - No requiere autenticación

### BFF
- Proporciona tokens para frontend
- Maneja sesiones de administrador

---

## 🗂️ Estructura de Carpetas

```
proyecto/
├── apis/
│   ├── sanosysalvos-geoservice-main/
│   │   └── swagger-geoservice.yaml
│   └── microservicios_auth_user-main/
│       └── swagger-userservice.yaml
├── frontend_sanos_y_salvos-main/
│   └── backend/
│       └── swagger-bff.yaml
└── API_DOCUMENTATION.md (este archivo)
```

---

## 📊 Schemas Compartidos

### Location
```json
{
  "id": 1,
  "latitud": -33.8688,
  "longitud": -74.2093,
  "tipo_reporte": "perdido",
  "tipo_animal": "perro",
  "titulo": "Perro perdido en zona centro",
  "fecha_reporte": "2026-05-12T10:30:00Z"
}
```

### User
```json
{
  "id": 1,
  "username": "juan_pene",
  "email": "santi@gmail.com",
  "full_name": "juan pene",
  "phone": "+56934243243",
  "is_active": true
}
```

### PetReport
```json
{
  "id": 1,
  "name": "Perro",
  "type": "perro",
  "breed": "criollito",
  "reportType": "missing",
  "status": "pending",
  "location": {
    "lat": -33.8688,
    "lng": -74.2093,
    "area": "perrofinal"
  },
  "reporter": {
    "name": "juan pene",
    "email": "santi@gmail.com",
    "phone": "+56934243243"
  }
}
```

---

## 🛠️ Desarrollo

### Actualizar Documentación
1. Modifica los endpoints en tu código
2. Actualiza el archivo `.yaml` correspondiente
3. Mantén los schemas sincronizados

### Validar YAML
```bash
# Instala yamllint
pip install yamllint

# Valida sintaxis
yamllint swagger-geoservice.yaml
```

---

## 🤝 Soporte

Para preguntas o cambios en la documentación:
- Email: dev@sanosalavos.com
- Repositorio: [enlace-al-repositorio]
- Issues: [enlace-a-issues]

---

## 📄 Licencia

MIT License - Libre para usar y modificar
