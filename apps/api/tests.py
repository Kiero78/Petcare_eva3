from datetime import date, time, timedelta
from decimal import Decimal
from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status

from apps.usuarios.models import PerfilUsuario
from apps.clientes.models import Especie, Raza, Tutor, Mascota
from apps.citas.models import Cita
from apps.fichas.models import FichaClinica, AtencionClinica


class PetCareAPITestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

        # 1. Crear usuarios y roles
        self.admin_user = User.objects.create_superuser(
            username='admin_test',
            email='admin@test.cl',
            password='Password123!',
            first_name='Admin',
            last_name='Sistema'
        )
        PerfilUsuario.objects.create(
            user=self.admin_user,
            rol='ADMIN',
            rut='11.111.111-1'
        )

        self.vet_user = User.objects.create_user(
            username='dr_test',
            email='vet@test.cl',
            password='Password123!',
            first_name='Carlos',
            last_name='Pérez'
        )
        PerfilUsuario.objects.create(
            user=self.vet_user,
            rol='VETERINARIO',
            rut='15.234.567-8',
            numero_colegiado='COL-123'
        )

        # Autenticar como administrador por defecto
        self.client.force_authenticate(user=self.admin_user)

        # 2. Catálogos base
        self.especie_canino = Especie.objects.create(nombre='Canino', icono='fas fa-dog')
        self.especie_felino = Especie.objects.create(nombre='Felino', icono='fas fa-cat')

        self.raza_golden = Raza.objects.create(especie=self.especie_canino, nombre='Golden Retriever')
        self.raza_siames = Raza.objects.create(especie=self.especie_felino, nombre='Siamés')

        # 3. Tutor inicial (RUT válido: 13.567.890-1)
        self.tutor = Tutor.objects.create(
            nombres='Juan',
            apellidos='Morales',
            rut='13.567.890-1',
            correo='juan@test.cl',
            telefono_principal='+56911223344',
            direccion='Av. Providencia 123',
            comuna='Providencia'
        )

        # 4. Mascota inicial
        self.mascota = Mascota.objects.create(
            tutor=self.tutor,
            nombre='Rocky',
            especie=self.especie_canino,
            raza=self.raza_golden,
            sexo='M',
            fecha_nacimiento=date.today() - timedelta(days=365 * 2),
            peso_actual_kg=Decimal('28.50')
        )

    # -------------------------------------------------------------------------
    # TESTS ENTIDAD 1: TUTORES Y VALIDACIÓN DE RUT
    # -------------------------------------------------------------------------
    def test_crear_tutor_rut_valido(self):
        """Verifica que se pueda registrar un tutor con RUT chileno matemáticamente válido."""
        payload = {
            "nombres": "María",
            "apellidos": "González",
            "rut": "14.234.567-6",
            "correo": "maria.gonzalez@test.cl",
            "telefono_principal": "+56987654321",
            "direccion": "Los Leones 450",
            "comuna": "Providencia",
            "activo": True
        }
        response = self.client.post('/api/tutores/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['rut'], '14.234.567-6')

    def test_rechazar_tutor_rut_invalido(self):
        """Verifica que el serializer rechace un RUT chileno con dígito verificador incorrecto."""
        payload = {
            "nombres": "Pedro",
            "apellidos": "Erroneo",
            "rut": "14.234.567-9",  # DV erróneo (el calculado es 6)
            "correo": "pedro@test.cl",
            "telefono_principal": "+56911112222",
            "direccion": "Calle Falsa 123",
            "comuna": "Santiago"
        }
        response = self.client.post('/api/tutores/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('rut', response.data)

    # -------------------------------------------------------------------------
    # TESTS ENTIDAD 2: MASCOTAS Y REGLAS DE DOMINIO
    # -------------------------------------------------------------------------
    def test_crear_mascota_valida(self):
        """Verifica la creación exitosa de una mascota vinculada a un tutor."""
        payload = {
            "tutor": self.tutor.id,
            "nombre": "Luna",
            "especie": self.especie_felino.id,
            "raza": self.raza_siames.id,
            "sexo": "H",
            "fecha_nacimiento": str(date.today() - timedelta(days=200)),
            "peso_actual_kg": "3.50",
            "esterilizado": True
        }
        response = self.client.post('/api/mascotas/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['nombre'], 'Luna')

    def test_rechazar_mascota_raza_incompatible(self):
        """Rechaza si la raza no corresponde a la especie (ej: Siamés en Canino)."""
        payload = {
            "tutor": self.tutor.id,
            "nombre": "ErrorRaza",
            "especie": self.especie_canino.id,
            "raza": self.raza_siames.id,  # Raza felina asignada a especie canina
            "sexo": "M",
            "fecha_nacimiento": str(date.today() - timedelta(days=100)),
            "peso_actual_kg": "5.00"
        }
        response = self.client.post('/api/mascotas/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('raza', response.data)

    # -------------------------------------------------------------------------
    # TESTS ENTIDAD 3: CITAS Y PREVENCIÓN DE SOLAPAMIENTO
    # -------------------------------------------------------------------------
    def test_crear_cita_y_prevenir_solapamiento(self):
        """Valida que no se permitan dos citas a la misma hora con el mismo veterinario."""
        manana = date.today() + timedelta(days=1)
        payload1 = {
            "tutor": self.tutor.id,
            "mascota": self.mascota.id,
            "veterinario": self.vet_user.id,
            "fecha": str(manana),
            "hora_inicio": "10:00:00",
            "hora_fin": "10:30:00",
            "tipo_cita": "CONSULTA",
            "motivo": "Control anual"
        }
        # Primera cita exitosa
        r1 = self.client.post('/api/citas/', payload1, format='json')
        self.assertEqual(r1.status_code, status.HTTP_201_CREATED)

        # Segunda cita solapada (10:15 a 10:45 con el mismo veterinario)
        payload2 = {
            "tutor": self.tutor.id,
            "mascota": self.mascota.id,
            "veterinario": self.vet_user.id,
            "fecha": str(manana),
            "hora_inicio": "10:15:00",
            "hora_fin": "10:45:00",
            "tipo_cita": "VACUNACION",
            "motivo": "Vacuna antirrábica"
        }
        r2 = self.client.post('/api/citas/', payload2, format='json')
        self.assertEqual(r2.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', r2.data)

    # -------------------------------------------------------------------------
    # TESTS ENTIDAD 4: FICHAS CLÍNICAS Y ATENCIONES
    # -------------------------------------------------------------------------
    def test_crud_ficha_y_atencion_clinica(self):
        """Verifica la creación de ficha clínica digital y una atención médica presencial."""
        # 1. Crear Ficha Clínica
        payload_ficha = {
            "mascota": self.mascota.id,
            "grupo_sanguineo": "DEA 1.1+",
            "alertas_medicas": "Alergia a Penicilina"
        }
        r_ficha = self.client.post('/api/fichas/', payload_ficha, format='json')
        self.assertEqual(r_ficha.status_code, status.HTTP_201_CREATED)
        ficha_id = r_ficha.data['id']
        self.assertTrue(r_ficha.data['numero_ficha'].startswith('FC-'))

        # 2. Registrar Atención Médica vinculada a la Ficha
        payload_atencion = {
            "ficha": ficha_id,
            "veterinario": self.vet_user.id,
            "motivo_consulta": "Revisión general y cojera en pata delantera",
            "anamnesis": "El tutor indica que comenzó a cojear hace 2 días tras jugar en el parque.",
            "peso_kg": "29.20",
            "temperatura_c": "38.5",
            "frecuencia_cardiaca_lpm": 90,
            "frecuencia_respiratoria_rpm": 22,
            "mucosas": "ROSADAS",
            "examen_fisico": "Sensibilidad leve a la palpación en carpo izquierdo.",
            "diagnostico_principal": "Esguince leve de carpo",
            "tratamiento_aplicado": "Antiinflamatorio inyectable subcutáneo",
            "indicaciones_tutor": "Reposo relativo por 5 días."
        }
        r_atencion = self.client.post('/api/atenciones/', payload_atencion, format='json')
        self.assertEqual(r_atencion.status_code, status.HTTP_201_CREATED)

        # 3. Verificar que el peso de la mascota se actualizó en base a la atención
        self.mascota.refresh_from_db()
        self.assertEqual(self.mascota.peso_actual_kg, Decimal('29.20'))
