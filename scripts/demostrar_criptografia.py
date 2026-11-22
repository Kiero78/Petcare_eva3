"""
Script Demostrativo: Criptografía y Hashing de Contraseñas en Django
Evaluación Parcial N°4: Actividad 3 / Criterio O2
Estudiante: Vicente Flores - PetCare AWS Cloud
"""

import os
import sys
from pathlib import Path
import django

# Agregar directorio raíz al PYTHONPATH
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'petcare_core.settings')
django.setup()

from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password, check_password, identify_hasher
from django.conf import settings


def demostrar_hashing():
    print("=" * 75)
    print("🔐 DEMOSTRACIÓN PRÁCTICA: HASHING DE CONTRASEÑAS EN DJANGO (PBKDF2)")
    print("=" * 75)

    contrasena_plana = "AdminSeguro2026!"
    print(f"\n1. Contraseña en Texto Plano ingresada por el usuario: '{contrasena_plana}'")

    # Hashear contraseña dos veces consecutivas
    hash_1 = make_password(contrasena_plana)
    hash_2 = make_password(contrasena_plana)

    print("\n2. Hasheo con Django (make_password):")
    print(f"   Hash #1: {hash_1}")
    print(f"   Hash #2: {hash_2}")

    # Análisis del formato modular de Django: algorithm$iterations$salt$hash
    partes = hash_1.split('$')
    algoritmo = partes[0]
    iteraciones = partes[1]
    salt = partes[2]
    hash_derivado = partes[3]

    print("\n3. Desglose Anatómico del Hash Almacenado en la Base de Datos:")
    print(f"   ┌───────────────┬────────────────────────────────────────────────────────┐")
    print(f"   │ Componente    │ Valor / Significado Técnico                            │")
    print(f"   ├───────────────┼────────────────────────────────────────────────────────┤")
    print(f"   │ Algoritmo     │ {algoritmo:<54} │")
    print(f"   │ Iteraciones   │ {iteraciones:<54} │")
    print(f"   │ Salt (CSPRNG) │ {salt:<54} │")
    print(f"   │ Hash Derivado │ {hash_derivado[:20]}... (HMAC-SHA256 truncado para vista)   │")
    print(f"   └───────────────┴────────────────────────────────────────────────────────┘")

    print("\n4. ¿Por qué Hash #1 y Hash #2 son completamente distintos para la MISMA clave?")
    print(f"   Salt #1: {hash_1.split('$')[2]}")
    print(f"   Salt #2: {hash_2.split('$')[2]}")
    print("   -> Justificación: Cada hash utiliza un Salt criptográficamente aleatorio generado")
    print("      con CSPRNG (os.urandom). Esto neutraliza los ataques de Rainbow Tables.")

    print("\n5. Verificación Criptográfica (check_password):")
    valido_correcto = check_password(contrasena_plana, hash_1)
    valido_incorrecto = check_password("ClaveErronea123", hash_1)
    print(f"   • check_password('{contrasena_plana}', hash_1) -> {valido_correcto} (OK)")
    print(f"   • check_password('ClaveErronea123', hash_1)  -> {valido_incorrecto} (RECHAZADO)")

    print("\n6. Consulta en Base de Datos Real (Usuarios Semilla PetCare):")
    usuarios = User.objects.all()[:3]
    for u in usuarios:
        print(f"   Usuario: {u.username:<12} | Hash almacenado: {u.password[:35]}...")

    print("\n" + "=" * 75)
    print("✅ DEMOSTRACIÓN EXITOSA: NINGUNA CONTRASEÑA QUEDA EN TEXTO PLANO.")
    print("=" * 75)


if __name__ == '__main__':
    demostrar_hashing()
