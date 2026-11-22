<<<<<<< HEAD
from django.utils import timezone
from django.db import connection
from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework_simplejwt.views import TokenObtainPairView
=======
from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286

from apps.clientes.models import Tutor, Mascota, Especie, Raza
from apps.citas.models import Cita, HorarioDisponibilidad
from apps.fichas.models import FichaClinica, AtencionClinica, RecetaMedica, ExamenClinico
from apps.recordatorios.models import TipoVacuna, RegistroVacunacion, Recordatorio
<<<<<<< HEAD
from apps.usuarios.models import PerfilUsuario

from .serializers import (
    UserSerializer, PerfilUsuarioSerializer, PetCareTokenObtainPairSerializer,
    TutorSerializer, MascotaSerializer, EspecieSerializer, RazaSerializer,
    CitaSerializer, FichaClinicaSerializer, AtencionClinicaSerializer,
    RecetaMedicaSerializer, ExamenClinicoSerializer,
    RecordatorioSerializer, RegistroVacunacionSerializer, TipoVacunaSerializer
)
from .permissions import IsVeterinarioOrReadOnly, IsRecepcionistaOrAdmin


# ============================================================================
# 0. HEALTH CHECK (AWS EC2 / API GATEWAY / LOAD BALANCER)
# ============================================================================

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def health_check(request):
    """
    Endpoint de sondeo de salud para AWS API Gateway, Route53 o ALB.
    Valida conectividad con la base de datos PostgreSQL en RDS.
    """
    db_ok = True
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception:
        db_ok = False

    status_code = status.HTTP_200_OK if db_ok else status.HTTP_503_SERVICE_UNAVAILABLE
    return Response({
        "status": "healthy" if db_ok else "unhealthy",
        "service": "PetCare Backend DRF API",
        "database_connected": db_ok,
        "timestamp": timezone.now().isoformat()
    }, status=status_code)



# ============================================================================
# 1. AUTENTICACIÓN JWT Y PERFIL DE USUARIO
# ============================================================================

class PetCareTokenObtainPairView(TokenObtainPairView):
    """Endpoint de Login JWT que retorna tokens de acceso, refresco y perfil."""
    serializer_class = PetCareTokenObtainPairSerializer


class CurrentUserView(APIView):
    """
    Retorna los datos del usuario autenticado actualmente a partir de su Bearer Token.
    Permite al Frontend desacoplado saber de inmediato qué vistas y botones habilitar.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


# ============================================================================
# 2. CATÁLOGOS (ESPECIES Y RAZAS)
# ============================================================================

class EspecieViewSet(viewsets.ModelViewSet):
    queryset = Especie.objects.all().prefetch_related('razas', 'mascotas')
    serializer_class = EspecieSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombre']
    ordering_fields = ['nombre']


class RazaViewSet(viewsets.ModelViewSet):
    queryset = Raza.objects.all().select_related('especie')
    serializer_class = RazaSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['especie']
    search_fields = ['nombre', 'especie__nombre']
    ordering_fields = ['nombre', 'especie__nombre']


# ============================================================================
# 3. ENTIDAD: TUTORES (CLIENTES) - CRUD COMPLETO
# ============================================================================

class TutorViewSet(viewsets.ModelViewSet):
    """
    CRUD Completo para Tutores:
    - GET /api/tutores/ (Listar con paginación y filtros)
    - POST /api/tutores/ (Crear con validación de RUT Módulo 11)
    - GET /api/tutores/{id}/ (Detalle con mascotas anidadas)
    - PUT /api/tutores/{id}/ (Actualización total)
    - PATCH /api/tutores/{id}/ (Actualización parcial)
    - DELETE /api/tutores/{id}/ (Eliminación)
    - GET /api/tutores/{id}/mascotas/ (Mascotas del tutor)
    - GET /api/tutores/{id}/citas/ (Historial de citas del tutor)
    """
    queryset = Tutor.objects.all().prefetch_related('mascotas__especie', 'mascotas__raza')
    serializer_class = TutorSerializer
    permission_classes = [permissions.IsAuthenticated, IsRecepcionistaOrAdmin]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['rut', 'nombres', 'apellidos', 'telefono_principal', 'correo', 'comuna']
    filterset_fields = ['activo', 'comuna']
    ordering_fields = ['apellidos', 'nombres', 'fecha_registro']

    @action(detail=True, methods=['get'])
    def mascotas(self, request, pk=None):
        """Retorna todas las mascotas asociadas al tutor."""
        tutor = self.get_object()
        mascotas = tutor.mascotas.filter(fallecido=False).select_related('especie', 'raza')
        serializer = MascotaSerializer(mascotas, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def citas(self, request, pk=None):
        """Retorna el historial de citas del tutor."""
        tutor = self.get_object()
        citas = tutor.citas.select_related('mascota', 'veterinario').order_by('-fecha', '-hora_inicio')
        serializer = CitaSerializer(citas, many=True)
        return Response(serializer.data)


# ============================================================================
# 4. ENTIDAD: MASCOTAS - CRUD COMPLETO
# ============================================================================

class MascotaViewSet(viewsets.ModelViewSet):
    """
    CRUD Completo para Mascotas:
    - GET /api/mascotas/
    - POST /api/mascotas/
    - GET /api/mascotas/{id}/
    - PUT /api/mascotas/{id}/
    - PATCH /api/mascotas/{id}/
    - DELETE /api/mascotas/{id}/
    - GET /api/mascotas/{id}/historial_clinico/
    - GET /api/mascotas/{id}/vacunas/
    - GET /api/mascotas/{id}/recordatorios/
    """
    queryset = Mascota.objects.all().select_related('tutor', 'especie', 'raza')
    serializer_class = MascotaSerializer
    permission_classes = [permissions.IsAuthenticated, IsRecepcionistaOrAdmin]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombre', 'numero_microchip', 'tutor__nombres', 'tutor__apellidos', 'tutor__rut']
    filterset_fields = ['especie', 'raza', 'sexo', 'esterilizado', 'fallecido', 'tutor']
    ordering_fields = ['nombre', 'fecha_nacimiento', 'peso_actual_kg', 'fecha_registro']

    @action(detail=True, methods=['get'])
    def historial_clinico(self, request, pk=None):
        """Retorna la ficha clínica completa de la mascota y sus atenciones médicas."""
        mascota = self.get_object()
        ficha = getattr(mascota, 'ficha_clinica', None)
        if not ficha:
            return Response(
                {"detail": "La mascota no posee ficha clínica digital registrada aún."},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = FichaClinicaSerializer(ficha)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def vacunas(self, request, pk=None):
        """Retorna el carnet de vacunación completo de la mascota."""
        mascota = self.get_object()
        vacunas = mascota.vacunaciones.select_related('tipo_vacuna', 'veterinario').order_by('-fecha_aplicacion')
        serializer = RegistroVacunacionSerializer(vacunas, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def recordatorios(self, request, pk=None):
        """Retorna las alertas preventivas asociadas a la mascota."""
        mascota = self.get_object()
        recs = mascota.recordatorios.order_by('fecha_programada')
        serializer = RecordatorioSerializer(recs, many=True)
        return Response(serializer.data)


# ============================================================================
# 5. ENTIDAD: CITAS MÉDICAS - CRUD COMPLETO
# ============================================================================

class CitaViewSet(viewsets.ModelViewSet):
    """
    CRUD Completo para Citas Médicas:
    - GET /api/citas/ (con filtros por veterinario, fecha, estado, tutor, mascota)
    - POST /api/citas/ (con validación de solapamiento en tiempo real)
    - GET /api/citas/{id}/
    - PUT /api/citas/{id}/
    - PATCH /api/citas/{id}/
    - DELETE /api/citas/{id}/
    - POST /api/citas/{id}/cambiar_estado/
    """
    queryset = Cita.objects.all().select_related('tutor', 'mascota', 'veterinario', 'creado_por')
    serializer_class = CitaSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['mascota__nombre', 'tutor__nombres', 'tutor__apellidos', 'motivo', 'veterinario__last_name']
    filterset_fields = ['estado', 'tipo_cita', 'fecha', 'veterinario', 'tutor', 'mascota']
    ordering_fields = ['fecha', 'hora_inicio', 'fecha_creacion']

    def perform_create(self, serializer):
        user = self.request.user if self.request.user.is_authenticated else None
        serializer.save(creado_por=user)

    @action(detail=True, methods=['post'], url_path='cambiar-estado')
    def cambiar_estado(self, request, pk=None):
        """Acción rápida para transicionar el estado de la cita."""
        cita = self.get_object()
        nuevo_estado = request.data.get('estado')
        estados_validos = [e[0] for e in Cita.ESTADOS]

        if not nuevo_estado or nuevo_estado not in estados_validos:
            return Response(
                {"error": f"Estado inválido. Opciones válidas: {estados_validos}"},
                status=status.HTTP_400_BAD_REQUEST
            )

        cita.estado = nuevo_estado
        cita.save(update_fields=['estado', 'fecha_modificacion'])
        serializer = self.get_serializer(cita)
        return Response({
            "mensaje": f"Estado de Cita #{cita.id} actualizado a '{cita.get_estado_display()}'.",
            "cita": serializer.data
        })


# ============================================================================
# 6. ENTIDAD: FICHAS CLÍNICAS DIGITALES - CRUD COMPLETO
# ============================================================================

class FichaClinicaViewSet(viewsets.ModelViewSet):
    """
    CRUD Completo para Fichas Clínicas:
    - GET /api/fichas/
    - POST /api/fichas/ (Genera correlativo FC-YYYY-XXXX automáticamente)
    - GET /api/fichas/{id}/ (Incluye atenciones, recetas y exámenes anidados)
    - PUT /api/fichas/{id}/
    - PATCH /api/fichas/{id}/
    - DELETE /api/fichas/{id}/
    - POST /api/fichas/{id}/agregar_alerta/
    """
    queryset = FichaClinica.objects.all().select_related(
        'mascota__tutor', 'mascota__especie'
    ).prefetch_related(
        'atenciones__veterinario',
        'atenciones__recetas',
        'atenciones__examenes'
    )
    serializer_class = FichaClinicaSerializer
    permission_classes = [permissions.IsAuthenticated, IsVeterinarioOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['numero_ficha', 'mascota__nombre', 'mascota__tutor__rut', 'mascota__tutor__nombres', 'alertas_medicas']
    filterset_fields = ['grupo_sanguineo', 'mascota']
    ordering_fields = ['fecha_apertura', 'fecha_actualizacion', 'numero_ficha']

    @action(detail=True, methods=['post'], url_path='agregar-alerta')
    def agregar_alerta(self, request, pk=None):
        """Agrega una alerta médica crítica a la ficha de la mascota."""
        ficha = self.get_object()
        nueva_alerta = request.data.get('alerta', '').strip()
        if not nueva_alerta:
            return Response({"error": "Debe especificar el texto de la alerta médica."}, status=status.HTTP_400_BAD_REQUEST)

        if ficha.alertas_medicas:
            ficha.alertas_medicas = f"{ficha.alertas_medicas} | {nueva_alerta}"
        else:
            ficha.alertas_medicas = nueva_alerta

        ficha.save(update_fields=['alertas_medicas', 'fecha_actualizacion'])
        return Response({
            "mensaje": "Alerta médica añadida exitosamente.",
            "alertas_medicas": ficha.alertas_medicas
        })


# ============================================================================
# 7. ENTIDAD: ATENCIONES CLÍNICAS (CONSULTAS) - CRUD COMPLETO
# ============================================================================

class AtencionClinicaViewSet(viewsets.ModelViewSet):
    """
    CRUD Completo para Atenciones Clínicas:
    - GET /api/atenciones/
    - POST /api/atenciones/ (Sincroniza peso con Mascota y finaliza Cita asociada)
    - GET /api/atenciones/{id}/
    - PUT /api/atenciones/{id}/
    - PATCH /api/atenciones/{id}/
    - DELETE /api/atenciones/{id}/
    """
    queryset = AtencionClinica.objects.all().select_related(
        'ficha__mascota', 'veterinario', 'cita'
    ).prefetch_related('recetas', 'examenes')
    serializer_class = AtencionClinicaSerializer
    permission_classes = [permissions.IsAuthenticated, IsVeterinarioOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = [
        'ficha__numero_ficha', 'ficha__mascota__nombre',
        'diagnostico_principal', 'motivo_consulta', 'veterinario__last_name'
    ]
    filterset_fields = ['veterinario', 'mucosas', 'requiere_control', 'ficha']
    ordering_fields = ['fecha_atencion', 'peso_kg', 'temperatura_c']

    def perform_create(self, serializer):
        user = self.request.user
        # Si no se pasó veterinario explícito en payload, usar el usuario logueado
        veterinario = serializer.validated_data.get('veterinario')
        if not veterinario and user.is_authenticated:
            atencion = serializer.save(veterinario=user)
        else:
            atencion = serializer.save()

        # Sincronización clínica: Actualizar peso actual de la mascota
        mascota = atencion.ficha.mascota
        if atencion.peso_kg:
            mascota.peso_actual_kg = atencion.peso_kg
            mascota.save(update_fields=['peso_actual_kg'])

        # Si la atención proviene de una cita, marcarla como finalizada
        if atencion.cita and atencion.cita.estado != 'FINALIZADA':
            atencion.cita.estado = 'FINALIZADA'
            atencion.cita.save(update_fields=['estado', 'fecha_modificacion'])


# ============================================================================
# 8. RECETAS MÉDICAS Y EXÁMENES CLÍNICOS - CRUD COMPLETO
# ============================================================================

class RecetaMedicaViewSet(viewsets.ModelViewSet):
    queryset = RecetaMedica.objects.all().select_related('atencion__ficha__mascota', 'atencion__veterinario')
    serializer_class = RecetaMedicaSerializer
    permission_classes = [permissions.IsAuthenticated, IsVeterinarioOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ['medicamentos_indicaciones', 'atencion__ficha__mascota__nombre']
    filterset_fields = ['atencion']


class ExamenClinicoViewSet(viewsets.ModelViewSet):
    queryset = ExamenClinico.objects.all().select_related('atencion__ficha__mascota')
    serializer_class = ExamenClinicoSerializer
    permission_classes = [permissions.IsAuthenticated, IsVeterinarioOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombre_examen', 'resultado_informe', 'atencion__ficha__mascota__nombre']
    filterset_fields = ['tipo_examen', 'estado', 'atencion']
    ordering_fields = ['fecha_solicitud', 'fecha_resultado']


# ============================================================================
# 9. RECORDATORIOS Y VACUNACIONES - CRUD COMPLETO
# ============================================================================

class TipoVacunaViewSet(viewsets.ModelViewSet):
    queryset = TipoVacuna.objects.all().select_related('especie')
    serializer_class = TipoVacunaSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['especie', 'obligatoria']
    search_fields = ['nombre', 'descripcion']


class RegistroVacunacionViewSet(viewsets.ModelViewSet):
    queryset = RegistroVacunacion.objects.all().select_related('mascota__tutor', 'tipo_vacuna', 'veterinario')
    serializer_class = RegistroVacunacionSerializer
    permission_classes = [permissions.IsAuthenticated, IsVeterinarioOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['mascota__nombre', 'tipo_vacuna__nombre', 'numero_lote', 'veterinario__last_name']
    filterset_fields = ['mascota', 'tipo_vacuna', 'veterinario']
    ordering_fields = ['fecha_aplicacion', 'fecha_proxima_dosis']

    def perform_create(self, serializer):
        user = self.request.user
        if 'veterinario' not in serializer.validated_data and user.is_authenticated:
            serializer.save(veterinario=user)
        else:
            serializer.save()
=======

from .serializers import (
    TutorSerializer, MascotaSerializer, EspecieSerializer, RazaSerializer,
    CitaSerializer, FichaClinicaSerializer, AtencionClinicaSerializer,
    RecetaMedicaSerializer, ExamenClinicoSerializer,
    RecordatorioSerializer, RegistroVacunacionSerializer
)


class TutorViewSet(viewsets.ModelViewSet):
    queryset = Tutor.objects.all().prefetch_related('mascotas')
    serializer_class = TutorSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['rut', 'nombres', 'apellidos', 'telefono_principal', 'correo']


class MascotaViewSet(viewsets.ModelViewSet):
    queryset = Mascota.objects.all().select_related('tutor', 'especie', 'raza')
    serializer_class = MascotaSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['nombre', 'numero_microchip', 'tutor__nombres', 'tutor__apellidos', 'tutor__rut']


class CitaViewSet(viewsets.ModelViewSet):
    queryset = Cita.objects.all().select_related('tutor', 'mascota', 'veterinario')
    serializer_class = CitaSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['mascota__nombre', 'tutor__nombres', 'tutor__apellidos', 'motivo']


class FichaClinicaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = FichaClinica.objects.all().select_related('mascota').prefetch_related('atenciones__recetas', 'atenciones__examenes')
    serializer_class = FichaClinicaSerializer
    permission_classes = [permissions.IsAuthenticated]


class AtencionClinicaViewSet(viewsets.ModelViewSet):
    queryset = AtencionClinica.objects.all().select_related('ficha__mascota', 'veterinario')
    serializer_class = AtencionClinicaSerializer
    permission_classes = [permissions.IsAuthenticated]
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286


class RecordatorioViewSet(viewsets.ModelViewSet):
    queryset = Recordatorio.objects.all().select_related('mascota', 'tutor')
    serializer_class = RecordatorioSerializer
    permission_classes = [permissions.IsAuthenticated]
<<<<<<< HEAD
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['titulo', 'descripcion', 'mascota__nombre', 'tutor__nombres', 'tutor__apellidos']
    filterset_fields = ['tipo', 'estado', 'medio_envio', 'tutor', 'mascota']
    ordering_fields = ['fecha_programada', 'fecha_envio_real']

    @action(detail=True, methods=['post'], url_path='marcar-enviado')
    def marcar_enviado(self, request, pk=None):
        """Marca un recordatorio preventivo como despachado al tutor."""
        rec = self.get_object()
        rec.estado = 'ENVIADO'
        rec.fecha_envio_real = timezone.now()
        rec.save(update_fields=['estado', 'fecha_envio_real'])
        return Response({
            "mensaje": f"Recordatorio '{rec.titulo}' marcado como enviado.",
            "recordatorio": self.get_serializer(rec).data
        })
=======
    filter_backends = [filters.SearchFilter]
    search_fields = ['titulo', 'descripcion', 'mascota__nombre', 'tutor__nombres', 'tutor__apellidos']


class RegistroVacunacionViewSet(viewsets.ModelViewSet):
    queryset = RegistroVacunacion.objects.all().select_related('mascota', 'tipo_vacuna', 'veterinario')
    serializer_class = RegistroVacunacionSerializer
    permission_classes = [permissions.IsAuthenticated]
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286
