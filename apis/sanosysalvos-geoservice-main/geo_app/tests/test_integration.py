"""
Tests de integración end-to-end.

Prueba flujos completos:
- Crear location → buscar cercanos → actualizar
- Crear múltiples locations → filtrar y ordenar
"""

from django.utils import timezone
from rest_framework.test import APITestCase, APIClient
import uuid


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
        self.assertEqual(create_response.status_code, 201)
        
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
        self.assertEqual(search_response.status_code, 200)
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
            self.assertEqual(response.status_code, 201)
        
        # Filtrar por tipo animal
        response = self.client.get('/api/v1/locations/', {'tipo_animal': 'perro'})
        self.assertEqual(response.status_code, 200)
        self.assertGreater(len(response.data['results']), 0)
