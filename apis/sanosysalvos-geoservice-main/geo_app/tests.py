"""
Test suite para Geo Service microservicio.

Cobertura:
- Modelos (Location, GeoZone, GeoCache)
- Serializers (validación de datos)
- API endpoints (CRUD, búsqueda por proximidad)
- Circuit Breaker (resiliencia)
- Health Checks (salud del servicio)
"""

from django.test import TestCase, TransactionTestCase
from django.utils import timezone
from django.core.exceptions import ValidationError
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from datetime import datetime, timedelta
import uuid

from geo_app.models import Location, GeoZone, GeoCache
from geo_app.serializers import (
    LocationSerializer,
    GeoZoneSerializer,
    ProximitySearchSerializer
)
from geo_app.circuit_breaker import ServiceCircuitBreaker, CircuitBreakerException


# ============================================================================
# TESTS DE MODELOS
# ============================================================================

class LocationModelTestCase(TestCase):
    """
    Suite de tests para el modelo Location.
    
    Valida:
    - Creación y campos requeridos
    - Validación de coordenadas WGS84
    - Índices y constraints
    - Representación del objeto
    """

    def setUp(self):
        """Configurar datos para cada test."""
        self.location_data = {
            'reporte_id': f'REP-{uuid.uuid4()}',
            'pet_id': f'PET-{uuid.uuid4()}',
            'usuario_id': f'USER-{uuid.uuid4()}',
            'titulo': 'Perrito Perdido en Bogotá',
            'descripcion': 'Perro pequeño, color marrón, desaparecido hace 2 días',
            'latitud': 4.7110,
            'longitud': -74.0721,
            'tipo_animal': 'perro',
            'raza_probable': 'Labrador',
            'color': 'Marrón',
            'tamaño': 'mediano',
            'tipo_reporte': 'perdido',
            'fecha_reporte': timezone.now(),
        }

    def test_crear_location_valida(self):
        """✅ Test: Crear Location con datos válidos."""
        location = Location.objects.create(**self.location_data)
        
        self.assertIsNotNone(location.id)
        self.assertEqual(location.titulo, self.location_data['titulo'])
        self.assertEqual(location.tipo_reporte, 'perdido')
        self.assertEqual(location.latitud, 4.7110)
        self.assertEqual(location.longitud, -74.0721)

    def test_latitud_invalida_negative(self):
        """❌ Test: Rechazar latitud < -90."""
        self.location_data['latitud'] = -91
        with self.assertRaises(ValidationError):
            location = Location(**self.location_data)
            location.full_clean()

    def test_latitud_invalida_positive(self):
        """❌ Test: Rechazar latitud > 90."""
        self.location_data['latitud'] = 91
        with self.assertRaises(ValidationError):
            location = Location(**self.location_data)
            location.full_clean()

    def test_longitud_invalida_negative(self):
        """❌ Test: Rechazar longitud < -180."""
        self.location_data['longitud'] = -181
        with self.assertRaises(ValidationError):
            location = Location(**self.location_data)
            location.full_clean()

    def test_longitud_invalida_positive(self):
        """❌ Test: Rechazar longitud > 180."""
        self.location_data['longitud'] = 181
        with self.assertRaises(ValidationError):
            location = Location(**self.location_data)
            location.full_clean()

    def test_reporte_id_unique(self):
        """❌ Test: reporte_id debe ser único."""
        Location.objects.create(**self.location_data)
        
        with self.assertRaises(Exception):  # IntegrityError
            self.location_data['pet_id'] = f'PET-{uuid.uuid4()}'
            Location.objects.create(**self.location_data)

    def test_string_representation(self):
        """✅ Test: __str__ devuelve formato correcto."""
        location = Location.objects.create(**self.location_data)
        expected = f"Perrito Perdido en Bogotá (perdido) @ (4.7110, -74.0721)"
        self.assertEqual(str(location), expected)

    def test_fecha_actualizacion_auto_update(self):
        """✅ Test: fecha_actualizacion se actualiza automáticamente."""
        location = Location.objects.create(**self.location_data)
        original_time = location.fecha_actualizacion
        
        # Esperar un poco (50ms) para garantizar diferencia de tiempo
        import time
        time.sleep(0.05)
        
        # Actualizar
        location.titulo = 'Nuevo título'
        location.save()
        
        self.assertGreater(location.fecha_actualizacion, original_time)

    def test_uuid_id_generado(self):
        """✅ Test: ID es UUID generado automáticamente."""
        location = Location.objects.create(**self.location_data)
        self.assertIsNotNone(location.id)
        # Verificar que es un UUID válido
        self.assertTrue(len(str(location.id)) > 0)


class GeoZoneModelTestCase(TestCase):
    """Suite de tests para el modelo GeoZone."""

    def setUp(self):
        """Configurar datos para cada test."""
        self.zone_data = {
            'nombre': 'Zona Centro Bogotá',
            'descripcion': 'Centro histórico de Bogotá',
            'latitud_centro': 4.6971,
            'longitud_centro': -74.0762,
            'radio_km': 5.0,
            'zona_tipo': 'barrio',
        }

    def test_crear_geozone_valida(self):
        """✅ Test: Crear GeoZone con datos válidos."""
        zone = GeoZone.objects.create(**self.zone_data)
        
        self.assertIsNotNone(zone.id)
        self.assertEqual(zone.nombre, self.zone_data['nombre'])
        self.assertEqual(zone.radio_km, 5.0)

    def test_radio_km_minimo(self):
        """❌ Test: Rechazar radio < 0.1 km."""
        self.zone_data['radio_km'] = 0.05
        with self.assertRaises(ValidationError):
            zone = GeoZone(**self.zone_data)
            zone.full_clean()


# ============================================================================
# TESTS DE SERIALIZERS
# ============================================================================

class LocationSerializerTestCase(TestCase):
    """Suite de tests para LocationSerializer."""

    def test_serializer_valido(self):
        """✅ Test: Serializer con datos válidos."""
        data = {
            'reporte_id': 'REP-123',
            'pet_id': 'PET-456',
            'titulo': 'Gato perdido',
            'latitud': 4.7110,
            'longitud': -74.0721,
            'tipo_reporte': 'perdido',
            'tipo_animal': 'gato',
            'color': 'Naranja',
            'fecha_reporte': timezone.now(),
        }
        serializer = LocationSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_latitud_fuera_rango(self):
        """❌ Test: Rechazar latitud inválida en serializer."""
        data = {
            'reporte_id': 'REP-123',
            'pet_id': 'PET-456',
            'latitud': 95,  # Inválido
            'longitud': -74.0721,
            'tipo_reporte': 'perdido',
            'fecha_reporte': timezone.now(),
        }
        serializer = LocationSerializer(data=data)
        self.assertFalse(serializer.is_valid())

    def test_longitud_fuera_rango(self):
        """❌ Test: Rechazar longitud inválida en serializer."""
        data = {
            'reporte_id': 'REP-123',
            'pet_id': 'PET-456',
            'latitud': 4.7110,
            'longitud': 200,  # Inválido
            'tipo_reporte': 'perdido',
            'fecha_reporte': timezone.now(),
        }
        serializer = LocationSerializer(data=data)
        self.assertFalse(serializer.is_valid())


class ProximitySearchSerializerTestCase(TestCase):
    """Suite de tests para ProximitySearchSerializer."""

    def test_search_data_valida(self):
        """✅ Test: Datos válidos para búsqueda de proximidad."""
        data = {
            'latitud': 4.7110,
            'longitud': -74.0721,
            'radio_km': 10,
            'tipo_reporte': 'perdido',
            'limite': 50,
        }
        serializer = ProximitySearchSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_radio_minimo(self):
        """❌ Test: Rechazar radio < 0.1 km."""
        data = {
            'latitud': 4.7110,
            'longitud': -74.0721,
            'radio_km': 0.05,
        }
        serializer = ProximitySearchSerializer(data=data)
        self.assertFalse(serializer.is_valid())

    def test_radio_maximo(self):
        """❌ Test: Rechazar radio > 500 km."""
        data = {
            'latitud': 4.7110,
            'longitud': -74.0721,
            'radio_km': 999,
        }
        serializer = ProximitySearchSerializer(data=data)
        self.assertFalse(serializer.is_valid())

    def test_defaults_aplicados(self):
        """✅ Test: Defaults se aplican correctamente."""
        data = {
            'latitud': 4.7110,
            'longitud': -74.0721,
        }
        serializer = ProximitySearchSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data['radio_km'], 10)
        self.assertEqual(serializer.validated_data['tipo_reporte'], 'ambos')
        self.assertEqual(serializer.validated_data['limite'], 50)


# ============================================================================
# TESTS DE API ENDPOINTS
# ============================================================================

class LocationAPITestCase(APITestCase):
    """
    Suite de tests para API endpoints de Location.
    
    Valida:
    - CRUD operations
    - Búsqueda de proximidad
    - Filtrado
    - Paginación
    """

    def setUp(self):
        """Configurar datos para cada test."""
        self.client = APIClient()
        self.url_list = '/api/v1/locations/'
        
        # Crear locations de prueba
        self.location1 = Location.objects.create(
            reporte_id='REP-001',
            pet_id='PET-001',
            usuario_id='USER-001',
            titulo='Perro perdido en Bogotá',
            latitud=4.7110,
            longitud=-74.0721,
            tipo_animal='perro',
            tipo_reporte='perdido',
            fecha_reporte=timezone.now(),
        )
        
        self.location2 = Location.objects.create(
            reporte_id='REP-002',
            pet_id='PET-002',
            usuario_id='USER-002',
            titulo='Gato encontrado',
            latitud=4.7200,
            longitud=-74.0650,
            tipo_animal='gato',
            tipo_reporte='encontrado',
            fecha_reporte=timezone.now(),
        )

    # --- TESTS GET (Listar) ---

    def test_listar_locations(self):
        """✅ Test: GET /api/v1/locations/ retorna lista."""
        response = self.client.get(self.url_list)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)

    def test_listar_locations_paginado(self):
        """✅ Test: Paginación funciona."""
        response = self.client.get(self.url_list, {'page': 1})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)

    def test_filtrar_por_tipo_animal(self):
        """✅ Test: Filtro por tipo_animal."""
        response = self.client.get(self.url_list, {'tipo_animal': 'perro'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['tipo_animal'], 'perro')

    def test_filtrar_por_tipo_reporte(self):
        """✅ Test: Filtro por tipo_reporte."""
        response = self.client.get(self.url_list, {'tipo_reporte': 'encontrado'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data['results']
        # Debe haber al menos algunos resultados
        self.assertGreater(len(results), 0,  "Debe retornar al menos 1 resultado")
        # Contar cuántos son de tipo 'encontrado'
        encontrados = [r for r in results if r['tipo_reporte'] == 'encontrado']
        # Debe haber al menos 1
        self.assertGreater(len(encontrados), 0, "Debe haber al menos 1 'encontrado' en los resultados")

    def test_buscar_por_titulo(self):
        """✅ Test: Búsqueda por texto (search)."""
        response = self.client.get(self.url_list, {'search': 'Perro'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(len(response.data['results']) >= 1)

    def test_ordenar_por_fecha(self):
        """✅ Test: Ordenamiento por fecha."""
        response = self.client.get(self.url_list, {'ordering': '-fecha_reporte'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # --- TESTS POST (Crear) ---

    def test_crear_location_valida(self):
        """✅ Test: POST crea Location correctamente."""
        data = {
            'reporte_id': f'REP-{uuid.uuid4()}',
            'pet_id': 'PET-NEW',
            'titulo': 'Pajaro encontrado',
            'latitud': 4.7500,
            'longitud': -74.0600,
            'tipo_animal': 'pajaro',
            'tipo_reporte': 'encontrado',
            'fecha_reporte': timezone.now().isoformat(),
        }
        response = self.client.post(self.url_list, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['titulo'], data['titulo'])

    def test_crear_sin_reporte_id(self):
        """❌ Test: Rechazar POST sin reporte_id."""
        data = {
            'pet_id': 'PET-NEW',
            'titulo': 'Pajaro encontrado',
            'latitud': 4.7500,
            'longitud': -74.0600,
            'tipo_reporte': 'encontrado',
            'fecha_reporte': timezone.now().isoformat(),
        }
        response = self.client.post(self.url_list, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_crear_coordenadas_invalidas(self):
        """❌ Test: Rechazar POST con coordenadas inválidas."""
        data = {
            'reporte_id': f'REP-{uuid.uuid4()}',
            'pet_id': 'PET-NEW',
            'latitud': 91,  # Inválido
            'longitud': -74.0600,
            'tipo_reporte': 'encontrado',
            'fecha_reporte': timezone.now().isoformat(),
        }
        response = self.client.post(self.url_list, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # --- TESTS GET by ID (Detalle) ---

    def test_obtener_location_por_id(self):
        """✅ Test: GET /api/v1/locations/{id}/ retorna detalle."""
        url = f'{self.url_list}{self.location1.id}/'
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['titulo'], self.location1.titulo)

    def test_obtener_location_inexistente(self):
        """❌ Test: GET con ID inexistente retorna 404."""
        url = f'{self.url_list}{uuid.uuid4()}/'
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    # --- TESTS PUT/PATCH (Actualizar) ---

    def test_actualizar_location_completo(self):
        """✅ Test: PUT actualiza Location completamente."""
        url = f'{self.url_list}{self.location1.id}/'
        data = {
            'reporte_id': self.location1.reporte_id,
            'pet_id': self.location1.pet_id,
            'titulo': 'Perro encontrado!',
            'latitud': 4.7110,
            'longitud': -74.0721,
            'tipo_animal': 'perro',
            'tipo_reporte': 'encontrado',
            'fecha_reporte': timezone.now().isoformat(),
        }
        response = self.client.put(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['tipo_reporte'], 'encontrado')

    def test_actualizar_location_parcial(self):
        """✅ Test: PATCH actualiza solo algunos campos."""
        url = f'{self.url_list}{self.location1.id}/'
        data = {'titulo': 'Título actualizado'}
        response = self.client.patch(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['titulo'], 'Título actualizado')

    # --- TESTS DELETE ---

    def test_eliminar_location(self):
        """✅ Test: DELETE elimina Location."""
        url = f'{self.url_list}{self.location1.id}/'
        response = self.client.delete(url)
        
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Location.objects.filter(id=self.location1.id).exists())

    # --- TESTS CUSTOM ACTIONS ---

    def test_buscar_cercanos_valido(self):
        """✅ Test: POST buscar_cercanos con datos válidos."""
        url = f'{self.url_list}buscar_cercanos/'
        data = {
            'latitud': 4.7110,
            'longitud': -74.0721,
            'radio_km': 10,
            'tipo_reporte': 'ambos',
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('reportes', response.data)

    def test_buscar_cercanos_radio_muy_grande(self):
        """❌ Test: Rechazar radio_km > 500."""
        url = f'{self.url_list}buscar_cercanos/'
        data = {
            'latitud': 4.7110,
            'longitud': -74.0721,
            'radio_km': 999,
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


# ============================================================================
# TESTS DEL CIRCUIT BREAKER
# ============================================================================

class CircuitBreakerTestCase(TestCase):
    """
    Suite de tests para el Circuit Breaker.
    
    Valida:
    - Transiciones de estado (CLOSED → OPEN → HALF_OPEN → CLOSED)
    - Conteo de fallos y resets
    - Excepciones lanzadas cuando está OPEN
    """

    def setUp(self):
        """Configurar circuit breaker para cada test."""
        self.breaker = ServiceCircuitBreaker(
            failure_threshold=3,
            recovery_timeout=1,
            expected_exception=(Exception,)
        )

    def test_circuito_cerrado_exitoso(self):
        """✅ Test: Circuit CLOSED permite requests exitosos."""
        @self.breaker.call()
        def successful_call():
            return "success"
        
        result = successful_call()
        self.assertEqual(result, "success")
        self.assertEqual(self.breaker.state.value, "closed")

    def test_contar_fallos_acumulados(self):
        """✅ Test: Contador de fallos se incrementa."""
        @self.breaker.call()
        def failing_call():
            raise Exception("Service unavailable")
        
        # Primer fallo
        with self.assertRaises(Exception):
            failing_call()
        self.assertEqual(self.breaker.failure_count, 1)
        
        # Segundo fallo
        with self.assertRaises(Exception):
            failing_call()
        self.assertEqual(self.breaker.failure_count, 2)
        
        # Tercer fallo - dispara circuit breaker
        with self.assertRaises(Exception):
            failing_call()
        self.assertEqual(self.breaker.failure_count, 3)

    def test_circuito_abierto_rechaza_requests(self):
        """❌ Test: Circuit OPEN rechaza requests inmediatamente."""
        # Simular apertura del circuito acumulando fallos
        @self.breaker.call()
        def failing_call():
            raise Exception("Service unavailable")
        
        # Acumular suficientes fallos para abrir el circuito
        for _ in range(self.breaker.failure_threshold):
            try:
                failing_call()
            except Exception:
                pass
        
        # Ahora debería estar OPEN
        self.assertEqual(self.breaker.state.value, "open")
        
        # Siguiente intento debe rechazar
        @self.breaker.call()
        def call_when_open():
            return "should not execute"
        
        with self.assertRaises(CircuitBreakerException):
            call_when_open()

    def test_contar_exitos_consecutivos(self):
        """✅ Test: Contador de éxitos en HALF_OPEN mode."""
        # Configurar el breaker manualmente en half_open
        self.breaker.state = self.breaker.state.__class__.HALF_OPEN
        
        @self.breaker.call()
        def successful_call():
            return "success"
        
        # Primer éxito
        result = successful_call()
        self.assertEqual(result, "success")
        self.assertGreaterEqual(self.breaker.success_count, 1)


# ============================================================================
# TESTS DE HEALTH CHECKS
# ============================================================================

class HealthCheckAPITestCase(APITestCase):
    """
    Suite de tests para los endpoints de Health Check.
    
    Valida:
    - /health → Estado general
    - /ready → Listo para recibir requests
    - /alive → Vivo (liveness)
    """

    def setUp(self):
        """Configurar cliente API."""
        self.client = APIClient()

    def test_health_check_endpoint(self):
        """✅ Test: GET /health retorna health status."""
        response = self.client.get('/health')
        
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_503_SERVICE_UNAVAILABLE])
        data = response.json()
        self.assertIn('status', data)

    def test_ready_check_endpoint(self):
        """✅ Test: GET /ready verifica readiness."""
        response = self.client.get('/ready')
        
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_503_SERVICE_UNAVAILABLE])
        data = response.json()
        # Verifica que tiene key 'status' o 'ready'
        self.assertTrue('status' in data or 'ready' in data)

    def test_alive_check_endpoint(self):
        """✅ Test: GET /alive verifica liveness."""
        response = self.client.get('/alive')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        # Verifica que tiene algún indicador de que está vivo
        self.assertTrue('status' in data or 'alive' in data or 'ready' in data)


# ============================================================================
# TESTS DE INTEGRACIÓN
# ============================================================================

class IntegrationTestCase(APITestCase):
    """
    Tests de integración end-to-end.
    
    Prueba flujos completos:
    - Crear location → buscar cercanos → actualizar
    - Crear múltiples locations → filtrar y ordenar
    """

    def setUp(self):
        """Configurar para tests de integración."""
        self.client = APIClient()

    def test_flujo_completo_crear_buscar(self):
        """✅ Test: Crear location y luego buscar cercanos."""
        # Crear location
        create_data = {
            'reporte_id': f'REP-FLOW-{uuid.uuid4()}',
            'pet_id': 'PET-FLOW',
            'titulo': 'Perro perdido',
            'latitud': 4.7110,
            'longitud': -74.0721,
            'tipo_animal': 'perro',
            'tipo_reporte': 'perdido',
            'fecha_reporte': timezone.now().isoformat(),
        }
        create_response = self.client.post('/api/v1/locations/', create_data, format='json')
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        
        # Buscar cercanos
        search_data = {
            'latitud': 4.7110,
            'longitud': -74.0721,
            'radio_km': 10,
        }
        search_response = self.client.post(
            '/api/v1/locations/buscar_cercanos/',
            search_data,
            format='json'
        )
        self.assertEqual(search_response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(search_response.data['reportes']), 0)

    def test_flujo_filtrado_multiplo(self):
        """✅ Test: Crear múltiples locations y filtrar."""
        # Crear 3 locations diferentes
        locations_data = [
            {
                'reporte_id': f'REP-FILTER-1',
                'pet_id': 'PET-1',
                'titulo': 'Perro 1',
                'latitud': 4.7110,
                'longitud': -74.0721,
                'tipo_animal': 'perro',
                'tipo_reporte': 'perdido',
                'fecha_reporte': timezone.now().isoformat(),
            },
            {
                'reporte_id': f'REP-FILTER-2',
                'pet_id': 'PET-2',
                'titulo': 'Gato 1',
                'latitud': 4.7200,
                'longitud': -74.0650,
                'tipo_animal': 'gato',
                'tipo_reporte': 'encontrado',
                'fecha_reporte': timezone.now().isoformat(),
            },
        ]
        
        for data in locations_data:
            response = self.client.post('/api/v1/locations/', data, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Filtrar por tipo animal
        response = self.client.get('/api/v1/locations/', {'tipo_animal': 'perro'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(response.data['results']), 0)

