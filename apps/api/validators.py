import re
from datetime import date
from django.utils import timezone
from rest_framework.exceptions import ValidationError


def validar_rut_chileno(value: str) -> str:
    """
    Valida el formato y el dígito verificador (Módulo 11) de un RUT chileno.
    Acepta formatos como: '12.345.678-9', '12345678-9', '123456789'.
    Retorna el RUT formateado estándar: '12345678-9' (o con puntos si se prefiere).
    """
    if not value:
        raise ValidationError("El RUT es un campo obligatorio.")

    # Limpiar puntos y guiones
    rut_limpio = value.replace(".", "").replace("-", "").strip().upper()

    if len(rut_limpio) < 8 or len(rut_limpio) > 9:
        raise ValidationError("El RUT ingresado no tiene un largo válido (debe tener entre 7 y 8 dígitos más DV).")

    cuerpo = rut_limpio[:-1]
    dv = rut_limpio[-1]

    if not cuerpo.isdigit():
        raise ValidationError("El cuerpo del RUT debe contener únicamente dígitos numéricos.")

    if dv not in "0123456789K":
        raise ValidationError("El dígito verificador debe ser un número del 0 al 9 o la letra 'K'.")

    # Algoritmo Módulo 11
    suma = 0
    multiplicador = 2
    for d in reversed(cuerpo):
        suma += int(d) * multiplicador
        multiplicador = 2 if multiplicador == 7 else multiplicador + 1

    resto = suma % 11
    resultado = 11 - resto
    if resultado == 11:
        dv_esperado = "0"
    elif resultado == 10:
        dv_esperado = "K"
    else:
        dv_esperado = str(resultado)

    if dv != dv_esperado:
        raise ValidationError(f"RUT inválido: el dígito verificador ingresado '{dv}' no coincide con el calculado '{dv_esperado}'.")

    # Retornar formato con puntos y guión estándar ej: 12.345.678-9
    cuerpo_con_puntos = f"{int(cuerpo):,}".replace(",", ".")
    return f"{cuerpo_con_puntos}-{dv}"


def validar_fecha_no_futura(value: date, campo_nombre: str = "Fecha") -> date:
    """Valida que una fecha no sea posterior al día actual."""
    if value and value > timezone.localdate():
        raise ValidationError(f"{campo_nombre} no puede ser una fecha futura.")
    return value


def validar_telefono_chileno(value: str) -> str:
    """Valida formato de teléfono de contacto (permite +569..., 9 dígitos, etc.)."""
    if not value:
        return value
    limpio = re.sub(r'[\s\-()]', '', value)
    if len(limpio) < 8 or len(limpio) > 15:
        raise ValidationError("El número de teléfono debe tener entre 8 y 15 dígitos numéricos.")
    return value
