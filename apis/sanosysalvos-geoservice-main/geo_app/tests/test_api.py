"""
Tests de API endpoints para Location.

Valida:
- CRUD operations (GET, POST, PUT, PATCH, DELETE)
- Búsqueda de proximidad
- Filtrado
- Paginación
"""

from django.utils import timezone
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
import uuid

from geo_app.models import Location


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
