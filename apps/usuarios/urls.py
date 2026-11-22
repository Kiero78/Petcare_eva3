from django.urls import path
from . import views
from .views_vet import crear_veterinario

app_name = 'usuarios'

urlpatterns = [path('veterinarios/nuevo/', crear_veterinario, name='crear_veterinario'),
    path('', views.dashboard_view, name='root'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
