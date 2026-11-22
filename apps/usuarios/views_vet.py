from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import redirect, render

from .models import PerfilUsuario


class CrearVeterinarioForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        label="Nombre de usuario",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "ej: dra.silva"}),
    )
    first_name = forms.CharField(
        max_length=150,
        label="Nombre",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej: Camila"}),
    )
    last_name = forms.CharField(
        max_length=150,
        label="Apellido",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej: Silva"}),
    )
    email = forms.EmailField(
        label="Correo electrónico",
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "camila@petcare.cl"}),
    )
    password = forms.CharField(
        label="Contraseña",
        min_length=6,
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Mínimo 6 caracteres"}),
    )
    rut = forms.CharField(
        max_length=15,
        label="RUT",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "12.345.678-9"}),
    )
    telefono = forms.CharField(
        max_length=20,
        required=False,
        label="Teléfono",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "+56 9 1234 5678"}),
    )
    numero_colegiado = forms.CharField(
        max_length=50,
        required=False,
        label="N° Registro Médico / Colegiado",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej: COLMEVET-4521"}),
    )
    especialidad = forms.CharField(
        max_length=100,
        required=False,
        label="Especialidad",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej: Cirugía / Medicina General"}),
    )

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Ese nombre de usuario ya está registrado.")
        return username

    def clean_rut(self):
        rut = self.cleaned_data["rut"].strip()
        if PerfilUsuario.objects.filter(rut=rut).exists():
            raise forms.ValidationError("Ya existe un usuario registrado con ese RUT.")
        return rut


@login_required
def crear_veterinario(request):
    perfil = getattr(request.user, "perfil", None)
    if not (request.user.is_superuser or (perfil and perfil.es_admin)):
        messages.error(request, "Acceso denegado: solo el Administrador puede crear médicos veterinarios.")
        return redirect("/")

    if request.method == "POST":
        form = CrearVeterinarioForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            with transaction.atomic():
                user = User.objects.create_user(
                    username=cd["username"],
                    email=cd["email"],
                    password=cd["password"],
                    first_name=cd["first_name"],
                    last_name=cd["last_name"],
                )
                PerfilUsuario.objects.update_or_create(
                    user=user,
                    defaults={
                        "rol": "VETERINARIO",
                        "rut": cd["rut"],
                        "telefono": cd["telefono"],
                        "numero_colegiado": cd["numero_colegiado"],
                        "especialidad": cd["especialidad"],
                    },
                )
            messages.success(request, f"Médico veterinario {user.get_full_name()} creado correctamente.")
            return redirect("usuarios:crear_veterinario")
    else:
        form = CrearVeterinarioForm()

    veterinarios = (
        PerfilUsuario.objects.filter(rol="VETERINARIO")
        .select_related("user")
        .order_by("-fecha_creacion")
    )
    return render(
        request,
        "usuarios/crear_veterinario.html",
        {"form": form, "veterinarios": veterinarios},
    )
