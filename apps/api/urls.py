from django.urls import path, include
from rest_framework.routers import DefaultRouter
<<<<<<< HEAD
from rest_framework_simplejwt.views import (
    TokenRefreshView,
    TokenVerifyView,
)

from .views import (
    health_check,
    PetCareTokenObtainPairView,
    CurrentUserView,
    TutorViewSet,
    MascotaViewSet,
    CitaViewSet,
    FichaClinicaViewSet,
    AtencionClinicaViewSet,
    RecetaMedicaViewSet,
    ExamenClinicoViewSet,
    RecordatorioViewSet,
    RegistroVacunacionViewSet,
    TipoVacunaViewSet,
    EspecieViewSet,
    RazaViewSet,
)

app_name = 'api'

=======
from .views import (
    TutorViewSet, MascotaViewSet, CitaViewSet,
    FichaClinicaViewSet, AtencionClinicaViewSet,
    RecordatorioViewSet, RegistroVacunacionViewSet
)

>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286
router = DefaultRouter()
router.register(r'tutores', TutorViewSet, basename='api-tutores')
router.register(r'mascotas', MascotaViewSet, basename='api-mascotas')
router.register(r'citas', CitaViewSet, basename='api-citas')
router.register(r'fichas', FichaClinicaViewSet, basename='api-fichas')
router.register(r'atenciones', AtencionClinicaViewSet, basename='api-atenciones')
<<<<<<< HEAD
router.register(r'recetas', RecetaMedicaViewSet, basename='api-recetas')
router.register(r'examenes', ExamenClinicoViewSet, basename='api-examenes')
router.register(r'recordatorios', RecordatorioViewSet, basename='api-recordatorios')
router.register(r'vacunaciones', RegistroVacunacionViewSet, basename='api-vacunaciones')
router.register(r'tipos-vacunas', TipoVacunaViewSet, basename='api-tipos-vacunas')
router.register(r'especies', EspecieViewSet, basename='api-especies')
router.register(r'razas', RazaViewSet, basename='api-razas')

urlpatterns = [
    # 0. Health check para AWS
    path('health/', health_check, name='health_check'),

    # 1. Autenticación JWT y Perfil de Usuario para Frontend Desacoplado
    path('auth/login/', PetCareTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/', PetCareTokenObtainPairView.as_view(), name='token_obtain_pair_alias'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('auth/me/', CurrentUserView.as_view(), name='current_user'),

    # 2. Rutas del Router DRF (Endpoints RESTful completos)
=======
router.register(r'recordatorios', RecordatorioViewSet, basename='api-recordatorios')
router.register(r'vacunaciones', RegistroVacunacionViewSet, basename='api-vacunaciones')

urlpatterns = [
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286
    path('', include(router.urls)),
]
