<<<<<<< HEAD
from datetime import date, datetime, timedelta
from decimal import Decimal
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.usuarios.models import PerfilUsuario
=======
from rest_framework import serializers
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286
from apps.clientes.models import Tutor, Mascota, Especie, Raza
from apps.citas.models import Cita, HorarioDisponibilidad
from apps.fichas.models import FichaClinica, AtencionClinica, RecetaMedica, ExamenClinico
from apps.recordatorios.models import TipoVacuna, RegistroVacunacion, Recordatorio
<<<<<<< HEAD
from .validators import validar_rut_chileno, validar_fecha_no_futura, validar_telefono_chileno


# ============================================================================
# 1. AUTENTICACIÓN Y USUARIOS
# ============================================================================

class PerfilUsuarioSerializer(serializers.ModelSerializer):
    rol_display = serializers.CharField(source='get_rol_display', read_only=True)

    class Meta:
        model = PerfilUsuario
        fields = [
            'id', 'rol', 'rol_display', 'rut', 'telefono',
            'direccion', 'numero_colegiado', 'especialidad', 'foto'
        ]


class UserSerializer(serializers.ModelSerializer):
    perfil = PerfilUsuarioSerializer(read_only=True)
    nombre_completo = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'nombre_completo', 'email', 'is_active', 'perfil']

    def get_nombre_completo(self, obj):
        return obj.get_full_name() or obj.username


class PetCareTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Serializador JWT personalizado que inyecta datos de rol y perfil en el token
    y en el cuerpo de la respuesta para el Frontend desacoplado.
    """
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        token['email'] = user.email
        token['nombre_completo'] = user.get_full_name() or user.username
        perfil = getattr(user, 'perfil', None)
        token['rol'] = perfil.rol if perfil else ('ADMIN' if user.is_superuser else 'RECEPCIONISTA')
        token['is_staff'] = user.is_staff
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        user = self.user
        perfil = getattr(user, 'perfil', None)
        rol = perfil.rol if perfil else ('ADMIN' if user.is_superuser else 'RECEPCIONISTA')
        
        data['user'] = {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'nombre_completo': user.get_full_name() or user.username,
            'rol': rol,
            'rut': perfil.rut if perfil else '',
            'especialidad': perfil.especialidad if perfil else '',
        }
        return data


# ============================================================================
# 2. CATÁLOGOS (ESPECIES Y RAZAS)
# ============================================================================

class EspecieSerializer(serializers.ModelSerializer):
    total_mascotas = serializers.SerializerMethodField()

    class Meta:
        model = Especie
        fields = ['id', 'nombre', 'icono', 'total_mascotas']

    def get_total_mascotas(self, obj):
        return obj.mascotas.count()

    def validate_nombre(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("El nombre de la especie es obligatorio.")
        return value.strip().capitalize()
=======
from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']


class EspecieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Especie
        fields = '__all__'
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286


class RazaSerializer(serializers.ModelSerializer):
    especie_nombre = serializers.ReadOnlyField(source='especie.nombre')

    class Meta:
        model = Raza
        fields = ['id', 'especie', 'especie_nombre', 'nombre']

<<<<<<< HEAD
    def validate_nombre(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("El nombre de la raza es obligatorio.")
        return value.strip().title()


# ============================================================================
# 3. ENTIDAD: TUTORES (CLIENTES)
# ============================================================================

class MascotaResumenSerializer(serializers.ModelSerializer):
    """Representación resumida de mascota para el listado de mascotas de un tutor."""
    especie_nombre = serializers.ReadOnlyField(source='especie.nombre')
    raza_nombre = serializers.ReadOnlyField(source='raza.nombre')

    class Meta:
        model = Mascota
        fields = ['id', 'nombre', 'especie_nombre', 'raza_nombre', 'sexo', 'edad', 'peso_actual_kg', 'fallecido']


class TutorSerializer(serializers.ModelSerializer):
    mascotas = MascotaResumenSerializer(many=True, read_only=True)
    nombre_completo = serializers.ReadOnlyField()
    cantidad_mascotas = serializers.ReadOnlyField()

    class Meta:
        model = Tutor
        fields = [
            'id', 'usuario', 'rut', 'nombres', 'apellidos', 'nombre_completo',
            'correo', 'telefono_principal', 'telefono_secundario',
            'direccion', 'comuna', 'activo', 'observaciones',
            'cantidad_mascotas', 'fecha_registro', 'mascotas'
        ]
        read_only_fields = ['fecha_registro']

    def validate_rut(self, value):
        rut_formateado = validar_rut_chileno(value)
        query = Tutor.objects.filter(rut=rut_formateado)
        if self.instance:
            query = query.exclude(pk=self.instance.pk)
        if query.exists():
            raise serializers.ValidationError(f"Ya existe un tutor registrado con el RUT {rut_formateado}.")
        return rut_formateado

    def validate_nombres(self, value):
        if not value or len(value.strip()) < 2:
            raise serializers.ValidationError("Los nombres deben tener al menos 2 caracteres.")
        return value.strip().title()

    def validate_apellidos(self, value):
        if not value or len(value.strip()) < 2:
            raise serializers.ValidationError("Los apellidos deben tener al menos 2 caracteres.")
        return value.strip().title()

    def validate_correo(self, value):
        if not value:
            raise serializers.ValidationError("El correo electrónico es obligatorio.")
        return value.strip().lower()

    def validate_telefono_principal(self, value):
        return validar_telefono_chileno(value)


# ============================================================================
# 4. ENTIDAD: MASCOTAS
# ============================================================================
=======
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286

class MascotaSerializer(serializers.ModelSerializer):
    especie_nombre = serializers.ReadOnlyField(source='especie.nombre')
    raza_nombre = serializers.ReadOnlyField(source='raza.nombre')
    tutor_nombre = serializers.ReadOnlyField(source='tutor.nombre_completo')
<<<<<<< HEAD
    tutor_rut = serializers.ReadOnlyField(source='tutor.rut')
    sexo_display = serializers.CharField(source='get_sexo_display', read_only=True)
=======
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286
    edad_texto = serializers.ReadOnlyField(source='edad')

    class Meta:
        model = Mascota
        fields = [
<<<<<<< HEAD
            'id', 'tutor', 'tutor_nombre', 'tutor_rut',
            'nombre', 'especie', 'especie_nombre',
            'raza', 'raza_nombre', 'sexo', 'sexo_display',
            'esterilizado', 'fecha_nacimiento', 'edad_texto',
            'color', 'numero_microchip', 'peso_actual_kg',
            'alergias_conocidas', 'condiciones_preexistentes',
            'foto', 'fallecido', 'fecha_registro'
        ]
        read_only_fields = ['fecha_registro']

    def validate_nombre(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("El nombre de la mascota es obligatorio.")
        return value.strip().capitalize()

    def validate_fecha_nacimiento(self, value):
        return validar_fecha_no_futura(value, "La fecha de nacimiento")

    def validate_peso_actual_kg(self, value):
        if value is not None:
            if value < Decimal('0.00'):
                raise serializers.ValidationError("El peso no puede ser un valor negativo.")
            if value > Decimal('300.00'):
                raise serializers.ValidationError("El peso ingresado supera el límite biológico esperado (máximo 300 kg).")
        return value

    def validate_numero_microchip(self, value):
        if value:
            limpio = value.strip()
            query = Mascota.objects.filter(numero_microchip=limpio)
            if self.instance:
                query = query.exclude(pk=self.instance.pk)
            if query.exists():
                raise serializers.ValidationError(f"El microchip '{limpio}' ya está registrado en otra mascota.")
            return limpio
        return value

    def validate(self, attrs):
        especie = attrs.get('especie', getattr(self.instance, 'especie', None))
        raza = attrs.get('raza', getattr(self.instance, 'raza', None))
        tutor = attrs.get('tutor', getattr(self.instance, 'tutor', None))

        if raza and especie and raza.especie_id != especie.id:
            raise serializers.ValidationError({
                "raza": f"La raza '{raza.nombre}' no pertenece a la especie '{especie.nombre}'."
            })

        if tutor and not tutor.activo:
            raise serializers.ValidationError({
                "tutor": f"El tutor '{tutor.nombre_completo}' está marcado como inactivo en el sistema."
            })

        return attrs


# ============================================================================
# 5. ENTIDAD: CITAS MÉDICAS (CON PREVENCIÓN DE SOLAPAMIENTO)
# ============================================================================
=======
            'id', 'tutor', 'tutor_nombre', 'nombre', 'especie', 'especie_nombre',
            'raza', 'raza_nombre', 'sexo', 'esterilizado', 'fecha_nacimiento',
            'edad_texto', 'color', 'numero_microchip', 'peso_actual_kg',
            'alergias_conocidas', 'condiciones_preexistentes', 'fallecido'
        ]


class TutorSerializer(serializers.ModelSerializer):
    mascotas = MascotaSerializer(many=True, read_only=True)

    class Meta:
        model = Tutor
        fields = [
            'id', 'rut', 'nombres', 'apellidos', 'nombre_completo',
            'correo', 'telefono_principal', 'telefono_secundario',
            'direccion', 'comuna', 'activo', 'observaciones', 'mascotas'
        ]

>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286

class CitaSerializer(serializers.ModelSerializer):
    tutor_nombre = serializers.ReadOnlyField(source='tutor.nombre_completo')
    mascota_nombre = serializers.ReadOnlyField(source='mascota.nombre')
    veterinario_nombre = serializers.ReadOnlyField(source='veterinario.get_full_name')
<<<<<<< HEAD
    tipo_cita_display = serializers.CharField(source='get_tipo_cita_display', read_only=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    creado_por_nombre = serializers.ReadOnlyField(source='creado_por.get_full_name')
=======
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286

    class Meta:
        model = Cita
        fields = [
            'id', 'tutor', 'tutor_nombre', 'mascota', 'mascota_nombre',
            'veterinario', 'veterinario_nombre', 'fecha', 'hora_inicio',
<<<<<<< HEAD
            'hora_fin', 'tipo_cita', 'tipo_cita_display', 'estado', 'estado_display',
            'motivo', 'observaciones', 'creado_por', 'creado_por_nombre',
            'fecha_creacion', 'fecha_modificacion'
        ]
        read_only_fields = ['fecha_creacion', 'fecha_modificacion', 'creado_por']

    def validate(self, attrs):
        instancia = self.instance
        hora_inicio = attrs.get('hora_inicio', getattr(instancia, 'hora_inicio', None))
        hora_fin = attrs.get('hora_fin', getattr(instancia, 'hora_fin', None))
        fecha = attrs.get('fecha', getattr(instancia, 'fecha', None))
        veterinario = attrs.get('veterinario', getattr(instancia, 'veterinario', None))
        mascota = attrs.get('mascota', getattr(instancia, 'mascota', None))
        tutor = attrs.get('tutor', getattr(instancia, 'tutor', None))
        estado = attrs.get('estado', getattr(instancia, 'estado', 'PENDIENTE'))

        errores = {}

        if hora_inicio and hora_fin:
            if hora_inicio >= hora_fin:
                errores['hora_fin'] = "La hora de término debe ser posterior a la hora de inicio."
            else:
                dt_inicio = datetime.combine(date.today(), hora_inicio)
                dt_fin = datetime.combine(date.today(), hora_fin)
                duracion_min = (dt_fin - dt_inicio).total_seconds() / 60
                if duracion_min < 10:
                    errores['hora_fin'] = "El bloque de la cita no puede tener una duración inferior a 10 minutos."
                elif duracion_min > 240:
                    errores['hora_fin'] = "El bloque de la cita no puede superar las 4 horas consecutivas."

        if not instancia and fecha:
            if fecha < timezone.localdate():
                errores['fecha'] = "No es posible agendar una cita médica para una fecha anterior al día de hoy."

        if mascota:
            if mascota.fallecido:
                errores['mascota'] = f"La mascota '{mascota.nombre}' se encuentra registrada como fallecida."
            if tutor and mascota.tutor_id != tutor.id:
                errores['mascota'] = f"La mascota '{mascota.nombre}' pertenece al tutor '{mascota.tutor.nombre_completo}', no a '{tutor.nombre_completo}'."

        if errores:
            raise serializers.ValidationError(errores)

        # Regla de no-solapamiento de horarios (si la cita no está cancelada)
        if estado != 'CANCELADA' and veterinario and fecha and hora_inicio and hora_fin:
            solapadas_vet = Cita.objects.filter(
                veterinario=veterinario,
                fecha=fecha
            ).exclude(estado='CANCELADA').filter(
                hora_inicio__lt=hora_fin,
                hora_fin__gt=hora_inicio
            )
            if instancia:
                solapadas_vet = solapadas_vet.exclude(pk=instancia.pk)

            if solapadas_vet.exists():
                c = solapadas_vet.first()
                vet_name = veterinario.get_full_name() or veterinario.username
                raise serializers.ValidationError({
                    "non_field_errors": [
                        f"Conflicto de horario: El veterinario Dr(a). {vet_name} ya tiene la Cita #{c.id} "
                        f"({c.mascota.nombre}) programada de {c.hora_inicio.strftime('%H:%M')} a {c.hora_fin.strftime('%H:%M')}."
                    ]
                })

            if mascota:
                solapadas_mascota = Cita.objects.filter(
                    mascota=mascota,
                    fecha=fecha
                ).exclude(estado='CANCELADA').filter(
                    hora_inicio__lt=hora_fin,
                    hora_fin__gt=hora_inicio
                )
                if instancia:
                    solapadas_mascota = solapadas_mascota.exclude(pk=instancia.pk)

                if solapadas_mascota.exists():
                    c_m = solapadas_mascota.first()
                    raise serializers.ValidationError({
                        "non_field_errors": [
                            f"Conflicto de agenda: La mascota '{mascota.nombre}' ya tiene la Cita #{c_m.id} "
                            f"agendada en ese mismo horario ({c_m.hora_inicio.strftime('%H:%M')} - {c_m.hora_fin.strftime('%H:%M')})."
                        ]
                    })

        return attrs


# ============================================================================
# 6. ENTIDAD: FICHAS CLÍNICAS DIGITALES Y ATENCIONES
# ============================================================================

class RecetaMedicaSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecetaMedica
        fields = ['id', 'atencion', 'medicamentos_indicaciones', 'observaciones', 'fecha_emision']
        read_only_fields = ['fecha_emision']

    def validate_medicamentos_indicaciones(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("El detalle de los medicamentos e indicaciones es obligatorio en la receta.")
        return value.strip()


class ExamenClinicoSerializer(serializers.ModelSerializer):
    tipo_examen_display = serializers.CharField(source='get_tipo_examen_display', read_only=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)

    class Meta:
        model = ExamenClinico
        fields = [
            'id', 'atencion', 'nombre_examen', 'tipo_examen', 'tipo_examen_display',
            'archivo_adjunto', 'resultado_informe', 'fecha_solicitud',
            'fecha_resultado', 'estado', 'estado_display'
        ]

    def validate(self, attrs):
        solicitud = attrs.get('fecha_solicitud', getattr(self.instance, 'fecha_solicitud', None))
        resultado = attrs.get('fecha_resultado', getattr(self.instance, 'fecha_resultado', None))
        if solicitud and resultado and resultado < solicitud:
            raise serializers.ValidationError({
                "fecha_resultado": "La fecha del resultado no puede ser anterior a la fecha de solicitud."
            })
        return attrs
=======
            'hora_fin', 'tipo_cita', 'estado', 'motivo', 'observaciones'
        ]

    def validate(self, attrs):
        # Validación de solapamiento en DRF
        hora_inicio = attrs.get('hora_inicio')
        hora_fin = attrs.get('hora_fin')
        fecha = attrs.get('fecha')
        veterinario = attrs.get('veterinario')

        if hora_inicio and hora_fin and hora_inicio >= hora_fin:
            raise serializers.ValidationError({"hora_fin": "La hora de fin debe ser mayor a la hora de inicio."})

        # Consulta de solapamiento
        instancia_id = self.instance.id if self.instance else None
        solapadas = Cita.objects.filter(
            veterinario=veterinario,
            fecha=fecha
        ).exclude(estado='CANCELADA').filter(
            hora_inicio__lt=hora_fin,
            hora_fin__gt=hora_inicio
        )
        if instancia_id:
            solapadas = solapadas.exclude(id=instancia_id)

        if solapadas.exists():
            conflicto = solapadas.first()
            raise serializers.ValidationError({
                "non_field_errors": [
                    f"Conflicto de horario: El veterinario ya tiene la Cita #{conflicto.id} ({conflicto.mascota.nombre}) de {conflicto.hora_inicio} a {conflicto.hora_fin}."
                ]
            })
        return attrs


class RecetaMedicaSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecetaMedica
        fields = '__all__'


class ExamenClinicoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamenClinico
        fields = '__all__'
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286


class AtencionClinicaSerializer(serializers.ModelSerializer):
    recetas = RecetaMedicaSerializer(many=True, read_only=True)
    examenes = ExamenClinicoSerializer(many=True, read_only=True)
    veterinario_nombre = serializers.ReadOnlyField(source='veterinario.get_full_name')
<<<<<<< HEAD
    mascota_nombre = serializers.ReadOnlyField(source='ficha.mascota.nombre')
    numero_ficha = serializers.ReadOnlyField(source='ficha.numero_ficha')
    mucosas_display = serializers.CharField(source='get_mucosas_display', read_only=True)

    class Meta:
        model = AtencionClinica
        fields = [
            'id', 'ficha', 'numero_ficha', 'mascota_nombre',
            'cita', 'veterinario', 'veterinario_nombre', 'fecha_atencion',
            'motivo_consulta', 'anamnesis',
            'peso_kg', 'temperatura_c', 'frecuencia_cardiaca_lpm',
            'frecuencia_respiratoria_rpm', 'tiempo_llenado_capilar_seg',
            'mucosas', 'mucosas_display', 'examen_fisico',
            'diagnostico_principal', 'diagnosticos_diferenciales',
            'tratamiento_aplicado', 'indicaciones_tutor',
            'requiere_control', 'dias_proximo_control',
            'recetas', 'examenes'
        ]

    def validate_temperatura_c(self, value):
        if value < Decimal('32.0') or value > Decimal('43.0'):
            raise serializers.ValidationError("La temperatura debe estar en un rango biológico clínicamente plausible (32.0°C a 43.0°C).")
        return value

    def validate_peso_kg(self, value):
        if value <= Decimal('0.00'):
            raise serializers.ValidationError("El peso debe ser mayor a 0 kg.")
        return value

    def validate_frecuencia_cardiaca_lpm(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError("La frecuencia cardíaca debe ser un número positivo.")
        return value

    def validate_frecuencia_respiratoria_rpm(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError("La frecuencia respiratoria debe ser un número positivo.")
        return value

    def validate(self, attrs):
        cita = attrs.get('cita', getattr(self.instance, 'cita', None))
        ficha = attrs.get('ficha', getattr(self.instance, 'ficha', None))
        if cita and ficha and cita.mascota_id != ficha.mascota_id:
            raise serializers.ValidationError({
                "cita": f"La cita #{cita.id} corresponde a la mascota '{cita.mascota.nombre}', la cual no coincide con la ficha clínica de '{ficha.mascota.nombre}'."
            })
        return attrs
=======

    class Meta:
        model = AtencionClinica
        fields = '__all__'
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286


class FichaClinicaSerializer(serializers.ModelSerializer):
    atenciones = AtencionClinicaSerializer(many=True, read_only=True)
    mascota_nombre = serializers.ReadOnlyField(source='mascota.nombre')
<<<<<<< HEAD
    mascota_especie = serializers.ReadOnlyField(source='mascota.especie.nombre')
    tutor_nombre = serializers.ReadOnlyField(source='mascota.tutor.nombre_completo')
    total_atenciones = serializers.SerializerMethodField()

    class Meta:
        model = FichaClinica
        fields = [
            'id', 'mascota', 'mascota_nombre', 'mascota_especie', 'tutor_nombre',
            'numero_ficha', 'grupo_sanguineo', 'antecedentes_quirurgicos',
            'enfermedades_cronicas', 'alertas_medicas',
            'fecha_apertura', 'fecha_actualizacion',
            'total_atenciones', 'atenciones'
        ]
        read_only_fields = ['numero_ficha', 'fecha_apertura', 'fecha_actualizacion']

    def get_total_atenciones(self, obj):
        return obj.atenciones.count()

    def validate_mascota(self, value):
        if not self.instance:
            if FichaClinica.objects.filter(mascota=value).exists():
                raise serializers.ValidationError(f"La mascota '{value.nombre}' ya posee una Ficha Clínica Digital activa.")
        return value


# ============================================================================
# 7. ENTIDAD: MEDICINA PREVENTIVA Y RECORDATORIOS
# ============================================================================

class TipoVacunaSerializer(serializers.ModelSerializer):
    especie_nombre = serializers.ReadOnlyField(source='especie.nombre')

    class Meta:
        model = TipoVacuna
        fields = ['id', 'especie', 'especie_nombre', 'nombre', 'descripcion', 'periodicidad_meses', 'obligatoria']

    def validate_periodicidad_meses(self, value):
        if value <= 0:
            raise serializers.ValidationError("La periodicidad de refuerzo debe ser de al menos 1 mes.")
        return value


class RegistroVacunacionSerializer(serializers.ModelSerializer):
    vacuna_nombre = serializers.ReadOnlyField(source='tipo_vacuna.nombre')
    mascota_nombre = serializers.ReadOnlyField(source='mascota.nombre')
    veterinario_nombre = serializers.ReadOnlyField(source='veterinario.get_full_name')

    class Meta:
        model = RegistroVacunacion
        fields = [
            'id', 'mascota', 'mascota_nombre', 'tipo_vacuna', 'vacuna_nombre',
            'veterinario', 'veterinario_nombre', 'fecha_aplicacion',
            'fecha_proxima_dosis', 'numero_lote', 'laboratorio',
            'observaciones', 'fecha_registro'
        ]
        read_only_fields = ['fecha_registro']

    def validate_fecha_aplicacion(self, value):
        return validar_fecha_no_futura(value, "La fecha de aplicación")

    def validate(self, attrs):
        mascota = attrs.get('mascota', getattr(self.instance, 'mascota', None))
        tipo_vacuna = attrs.get('tipo_vacuna', getattr(self.instance, 'tipo_vacuna', None))
        fecha_aplicacion = attrs.get('fecha_aplicacion', getattr(self.instance, 'fecha_aplicacion', None))
        fecha_proxima = attrs.get('fecha_proxima_dosis', getattr(self.instance, 'fecha_proxima_dosis', None))

        if mascota and tipo_vacuna and tipo_vacuna.especie_id != mascota.especie_id:
            raise serializers.ValidationError({
                "tipo_vacuna": f"La vacuna '{tipo_vacuna.nombre}' es para la especie '{tipo_vacuna.especie.nombre}', incompatible con '{mascota.especie.nombre}'."
            })

        if fecha_aplicacion and fecha_proxima and fecha_proxima <= fecha_aplicacion:
            raise serializers.ValidationError({
                "fecha_proxima_dosis": "La fecha de próxima dosis debe ser posterior a la fecha de aplicación."
            })

        return attrs
=======

    class Meta:
        model = FichaClinica
        fields = '__all__'
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286


class RecordatorioSerializer(serializers.ModelSerializer):
    mascota_nombre = serializers.ReadOnlyField(source='mascota.nombre')
    tutor_nombre = serializers.ReadOnlyField(source='tutor.nombre_completo')
<<<<<<< HEAD
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    medio_envio_display = serializers.CharField(source='get_medio_envio_display', read_only=True)
=======
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286
    esta_vencido = serializers.ReadOnlyField()
    dias_restantes = serializers.ReadOnlyField()

    class Meta:
        model = Recordatorio
<<<<<<< HEAD
        fields = [
            'id', 'mascota', 'mascota_nombre', 'tutor', 'tutor_nombre',
            'tipo', 'tipo_display', 'titulo', 'descripcion',
            'fecha_programada', 'estado', 'estado_display',
            'medio_envio', 'medio_envio_display', 'fecha_envio_real',
            'esta_vencido', 'dias_restantes'
        ]

    def validate(self, attrs):
        mascota = attrs.get('mascota', getattr(self.instance, 'mascota', None))
        tutor = attrs.get('tutor', getattr(self.instance, 'tutor', None))
        if mascota and tutor and mascota.tutor_id != tutor.id:
            raise serializers.ValidationError({
                "tutor": f"La mascota '{mascota.nombre}' pertenece a '{mascota.tutor.nombre_completo}', no a '{tutor.nombre_completo}'."
            })
        return attrs
=======
        fields = '__all__'


class RegistroVacunacionSerializer(serializers.ModelSerializer):
    vacuna_nombre = serializers.ReadOnlyField(source='tipo_vacuna.nombre')
    mascota_nombre = serializers.ReadOnlyField(source='mascota.nombre')

    class Meta:
        model = RegistroVacunacion
        fields = '__all__'
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286
