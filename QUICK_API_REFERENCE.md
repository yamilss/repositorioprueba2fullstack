# Guía Rápida de APIs - Sanos y Salvos

## 🎯 Resumen Ejecutivo

**Proyecto:** Plataforma de rescate de mascotas "Sanos y Salvos"
**Arquitectura:** Microservicios + BFF
**Tecnologías:** Django + Node.js + React
**Estado:** Producción

---

## 🏗️ Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────────┐
│                   FRONTEND (React 18)                       │
│              http://localhost:5174                          │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│              BFF (Node.js + Express)                        │
│         http://localhost:5000 (puerto 5000)                │
│  - Autenticación de usuarios                                │
│  - Gestión de reportes de mascotas                         │
│  - Panel administrativo                                     │
│  - Búsqueda de clínicas                                    │
└─────────────────────────────────────────────────────────────┘
       ↓              ↓              ↓              ↓
┌──────────────┬──────────────┬──────────────┬──────────────┐
│ GeoService   │ UserService  │ AuthService  │ PetService   │
│  (Django)    │   (Django)   │   (Django)   │  (Future)    │
│  :8001       │    :8002     │    :8003     │    :8004     │
│              │              │              │              │
│ • Ubicaciones│ • Usuarios   │ • Auth       │ • Reportes   │
│ • Proximidad │ • Perfiles   │ • Permisos   │ • Mascotas   │
│ • Caching    │ • JWT        │ • Tokens     │ • Matching   │
└──────────────┴──────────────┴──────────────┴──────────────┘
       ↓              ↓              ↓              ↓
    SQLite         SQLite         SQLite         SQLite
```

---

## 📡 Microservicios

### 1️⃣ GeoService (Puerto 8001)
**Responsabilidad:** Gestión de ubicaciones geográficas

| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `/api/ubicaciones` | GET | Listar todas las ubicaciones |
| `/api/ubicaciones` | POST | Crear nueva ubicación |
| `/api/ubicaciones/{id}` | GET | Obtener ubicación específica |
| `/api/ubicaciones/{id}` | PUT | Actualizar ubicación |
| `/api/ubicaciones/{id}` | DELETE | Eliminar ubicación |
| `/api/ubicaciones/buscar_cercanos` | POST | Buscar en radio de proximidad |

**Campos de Ubicación:**
```json
{
  "id": 1,
  "reporte_id": "REP-001",
  "pet_id": "PET-001",
  "usuario_id": "USR-001",
  "latitud": -33.8688,
  "longitud": -74.2093,
  "titulo": "Perro perdido",
  "descripcion": "Perro dorado en zona centro",
  "tipo_reporte": "perdido",
  "tipo_animal": "perro",
  "raza_probable": "Golden Retriever",
  "color": "Dorado",
  "tamaño": "grande",
  "fecha_reporte": "2026-05-12T10:30:00Z"
}
```

**Ejemplo: Búsqueda por Proximidad**
```bash
curl -X POST http://localhost:8001/api/ubicaciones/buscar_cercanos/ \
  -H "Content-Type: application/json" \
  -d '{
    "latitud": -33.8688,
    "longitud": -74.2093,
    "radio_km": 5,
    "tipo_reporte": "ambos",
    "limite": 50
  }'
```

---

### 2️⃣ UserService (Puerto 8002)
**Responsabilidad:** Gestión de usuarios y autenticación

| Endpoint | Método | Autenticación |
|----------|--------|--------------|
| `/users` | GET | Token JWT |
| `/users` | POST | Pública |
| `/users/{id}` | GET | Pública |
| `/users/{id}` | PUT | Token JWT |
| `/users/{id}` | PATCH | Token JWT |
| `/users/{id}` | DELETE | Token JWT |
| `/users/{id}/set_password` | POST | Token JWT |
| `/token` | POST | Pública (credenciales) |
| `/token/refresh` | POST | Token Refresh |

**Campos de Usuario:**
```json
{
  "id": 1,
  "username": "juan_pene",
  "email": "santi@gmail.com",
  "full_name": "juan pene",
  "phone": "+56934243243",
  "address": "Calle Principal 123",
  "city": "Santiago",
  "state": "RM",
  "zip_code": "8340000",
  "is_active": true,
  "is_staff": false,
  "date_joined": "2026-05-01T10:30:00Z",
  "last_login": "2026-05-12T08:15:00Z"
}
```

**Ejemplo: Obtener Token**
```bash
curl -X POST http://localhost:8002/token \
  -H "Content-Type: application/json" \
  -d '{
    "username": "juan_pene",
    "password": "mi_password_seguro"
  }'

# Response:
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

---

### 3️⃣ AuthService (Puerto 8003)
**Responsabilidad:** Autenticación avanzada y permisos

| Endpoint | Descripción |
|----------|-------------|
| `/auth/login` | Iniciar sesión |
| `/auth/logout` | Cerrar sesión |
| `/auth/verify-token` | Verificar token |
| `/auth/permissions` | Obtener permisos de usuario |

---

## 🌐 Backend for Frontend (BFF) - Puerto 5000

**Responsabilidad:** Integración de servicios y optimización para frontend

### Autenticación

```bash
POST /api/auth/login
Content-Type: application/json

{
  "email": "santi@gmail.com",
  "password": "mi_password"
}

Response:
{
  "success": true,
  "token": "jwt-token-ejemplo",
  "user": {
    "id": 1,
    "email": "santi@gmail.com",
    "name": "juan pene",
    "phone": "+56934243243"
  }
}
```

### Reportes de Mascotas

```bash
GET /api/pets?type=missing&status=pending&search=perro

Response:
{
  "success": true,
  "count": 5,
  "data": [
    {
      "id": 1,
      "name": "Perro",
      "type": "perro",
      "breed": "criollito",
      "age": "No especificado",
      "color": "cafezoide",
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
      },
      "reportDate": "2026-05-12T10:30:00Z"
    }
  ]
}
```

### Búsqueda de Clínicas

```bash
GET /api/clinics?lat=-33.8688&lng=-74.2093&radius=10

Response:
{
  "success": true,
  "count": 3,
  "data": [
    {
      "id": 1,
      "name": "Clínica Veterinaria Centro",
      "type": "Clínica General",
      "address": "Calle Principal 123",
      "phone": "+1-555-0001",
      "email": "centro@clinica.com",
      "location": {
        "lat": -33.8700,
        "lng": -74.2050
      },
      "rating": 4.8,
      "distance": 1.2,
      "emergency": true
    }
  ]
}
```

### Panel Administrativo

```bash
GET /api/admin/dashboard

Response:
{
  "success": true,
  "data": {
    "totalPending": 1,
    "totalMissing": 0,
    "totalFound": 4,
    "totalRecovered": 0,
    "reportsThisMonth": {
      "missing": 0,
      "found": 3,
      "recovered": 0
    },
    "recentActivity": [
      {
        "id": 1,
        "type": "found",
        "petName": "Perro",
        "reporter": "juan pene",
        "date": "2026-05-12T10:30:00Z",
        "status": "pending"
      }
    ]
  }
}
```

---

## 🔐 Seguridad

### Autenticación JWT
- **Algoritmo:** HS256
- **Tipo de Token:** Bearer
- **Ubicación:** Header `Authorization: Bearer <token>`
- **Expiración:** 1 hora (access), 7 días (refresh)

### Permisos
- **Admin:** Acceso completo
- **Usuario Registrado:** Crear reportes, ver perfil
- **Anónimo:** Solo lectura de reportes

### CORS
- Frontend: `http://localhost:5174`
- Admin: `http://localhost:5174/#admin`

---

## 📊 Flujos Principales

### 1. Reportar Mascota Perdida/Encontrada

```
1. Usuario se registra en UserService
2. Frontend crea reporte vía BFF
3. BFF valida datos y crea ubicación en GeoService
4. Reporte entra en estado "pending"
5. Admin aprueba/rechaza en panel
6. Si aprobado, se notifica a clínicas cercanas
7. Usuario ve su mascota en mapa de búsqueda
```

### 2. Buscar Mascota Cercana

```
1. Usuario abre mapa de búsqueda
2. Comparte ubicación (lat/lng)
3. Frontend llama GET /api/pets/missing?lat=...&lng=...
4. BFF consulta GeoService (buscar_cercanos)
5. Retorna reportes en radio de 10km
6. Usuario ve opciones y puede contactar reportante
```

### 3. Panel Administrativo

```
1. Admin inicia sesión
2. Ve dashboard con estadísticas
3. Revisa reportes pendientes
4. Puede aprobar, rechazar o marcar como recuperado
5. Sistema notifica a reportante de cambios
```

---

## 🚀 Ejemplos de Integración

### Buscar Mascotas Cercanas

**Frontend:**
```javascript
const searchNearby = async (lat, lng) => {
  const response = await fetch('http://localhost:5000/api/pets/missing', {
    method: 'GET',
    headers: { 'Authorization': `Bearer ${token}` }
  });
  return response.json();
};
```

**cURL:**
```bash
curl "http://localhost:5000/api/pets/missing?lat=-33.8688&lng=-74.2093" \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..."
```

### Crear Ubicación desde Reporte

**Flujo:**
1. Usuario crea reporte en modal
2. Frontend captura `lat/lng` del mapa
3. Backend crea en GeoService:

```bash
POST http://localhost:8001/api/ubicaciones/
{
  "reporte_id": "REP-12345",
  "pet_id": "PET-67890",
  "usuario_id": "USR-11111",
  "latitud": -33.8688,
  "longitud": -74.2093,
  "tipo_reporte": "encontrado",
  "tipo_animal": "perro",
  "titulo": "Perro encontrado zona centro"
}
```

---

## 📈 Métricas de Rendimiento

| API | Endpoint | Tiempo Promedio |
|-----|----------|-----------------|
| GeoService | buscar_cercanos | 150ms |
| UserService | GET /users/{id} | 50ms |
| BFF | /api/pets | 200ms |
| BFF | /api/admin/dashboard | 300ms |

---

## 🐛 Errores Comunes

| Error | Causa | Solución |
|-------|-------|----------|
| 404 - User not found | Usuario no existe | Crear usuario primero |
| 401 - Invalid token | Token expirado | Refrescar token |
| 400 - Invalid coordinates | Latitud/longitud fuera de rango | Verificar coordenadas WGS84 |
| 503 - Service unavailable | Microservicio caído | Reiniciar servicio |

---

## 📚 Referencias

- **OpenAPI Spec:** Ver `swagger-*.yaml` en cada carpeta
- **Base de Datos:** SQLite (desarrollo), PostgreSQL (producción)
- **Documentación Frontend:** Ver `README.md` en carpeta frontend
- **Documentación Backend:** Ver `README.md` en carpeta backend

---

## ✅ Checklist de Desarrollo

- [ ] Localizar Swagger YAML correcto
- [ ] Validar JSON/YAML sintaxis
- [ ] Probar endpoint con cURL o Postman
- [ ] Verificar respuesta matches schema
- [ ] Validar códigos de error
- [ ] Documentar cambios en YAML
- [ ] Actualizar versión en `info.version`

---

**Última actualización:** 12/05/2026
**Versión:** 1.0.0
**Maintainer:** Equipo Desarrollo
