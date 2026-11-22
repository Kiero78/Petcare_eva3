# 🧠 Bitácora de Uso de Inteligencia Artificial (prompts_ia.md)
**Proyecto:** PetCare - Sistema de Gestión de Citas y Fichas Médicas para Veterinaria  
<<<<<<< HEAD
**Evaluación Parcial N°4:** Arquitectura Distribuida y Despliegue en AWS (INACAP)  
**Estudiante:** Vicente Flores
**Framework:** Django 5.2 + Django REST Framework (DRF) + SimpleJWT + PostgreSQL  
**Despliegue:** AWS EC2 (Frontend + Backend), Amazon RDS, Amazon S3, Amazon API Gateway  
=======
**Evaluación Parcial N°3:** Desarrollo Backend (INACAP)  
**Estudiante:** Vicente Flores
**Framework:** Django 5.2 + Django REST Framework (DRF) + PostgreSQL  
**Despliegue:** AWS EC2 Cloud  
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286

---

## 1. Declaración de Uso de IA
En conformidad con los requerimientos de la evaluación, este documento detalla el registro exhaustivo y estructurado de las consultas, estrategias de prompting y orientaciones técnicas solicitadas a herramientas de Inteligencia Artificial (Antigravity / Gemini) para el diseño, desarrollo, optimización arquitectónica y despliegue del sistema PetCare.

---

## 2. Matriz de Prompts y Resultados por Fase del Proyecto

| Fase / Módulo | Objetivo del Prompt | Prompt Utilizado | Resultado / Solución Implementada |
| :--- | :--- | :--- | :--- |
| **Fase 1: Arquitectura y Modelado** | Diseñar el modelo relacional resolviendo la regla de no-solapamiento de citas. | *"Diseña el modelo relacional para una clínica veterinaria con tutores, mascotas, citas, fichas clínicas y vacunas. Asegura una regla de negocio estricta en el método clean() del modelo Cita para evitar solapamiento de horarios por profesional y por mascota."* | Implementación de `HorarioDisponibilidad` y `Cita` con validación cruzada de intervalos: `hora_inicio < cita_existente.hora_fin AND hora_fin > cita_existente.hora_inicio`. |
| **Fase 2: Base de Datos PostgreSQL** | Configurar conexión segura y portable a PostgreSQL en AWS EC2 y fallback local. | *"Genera una configuración en settings.py usando python-dotenv que permita alternar limpiamente entre PostgreSQL y SQLite mediante la variable USE_POSTGRES, garantizando consistencia relacional y migraciones limpias."* | Configuración desacoplada en `.env` con soporte para `psycopg2-binary` y configuración regional (`America/Santiago`, `es-cl`). |
| **Fase 3: Django Admin Personalizado** | Cumplir con el Criterio 2 de la rúbrica (filtros, búsquedas, badges visuales). | *"Personaliza el Django Admin para PetCare registrando todos los modelos. Agrega badges HTML de colores para estados de citas, fechas de vencimiento de vacunas, inlines para recetas y acciones masivas."* | Registro de los 10+ modelos con `format_html`, inlines tabulares de recetas y exámenes en atenciones, y acciones masivas como `marcar_confirmada` y `marcar_enviado`. |
| **Fase 4: Ficha Clínica y Recetas** | Digitalizar la ficha clínica para reemplazar el papel y generar recetas médicas formales. | *"Crea los modelos y vistas para una Ficha Clínica Digital por mascota con historial de atenciones (signos vitales, anamnesis, diagnósticos, recetas y exámenes) y una vista imprimible formal de la receta."* | Creación de `FichaClinica`, `AtencionClinica`, `RecetaMedica` y `ExamenClinico`, junto a `receta_imprimir.html` con CSS `@media print`. |
| **Fase 5: Vacunas y Recordatorios** | Automatizar el seguimiento de vacunas y controles periódicos. | *"Desarrolla el módulo de medicina preventiva con cálculo automático de fecha de próxima dosis al registrar una vacuna, generación de alertas preventivas y un comando Django para su despacho masivo."* | Creación de `RegistroVacunacion` con autocalculado de refuerzo, modelo `Recordatorio`, endpoint directo de enlace a WhatsApp y comando `python manage.py enviar_recordatorios`. |
| **Fase 6: API REST con DRF** | Exponer endpoints RESTful para consumo frontend y clientes externos. | *"Diseña los serializers y ViewSets con DRF para las entidades principales del dominio, validando solapamiento de citas a nivel de serializer y habilitando búsqueda y filtros."* | Implementación en `apps.api` con routers estándar, permisos `IsAuthenticated` y filtros por palabra clave. |
| **Fase 7: Despliegue en AWS EC2** | Automatizar el aprovisionamiento de Ubuntu, Nginx, Gunicorn y PostgreSQL en EC2. | *"Genera un script bash idempotente para desplegar la aplicación en AWS EC2 Ubuntu, configurando PostgreSQL, entorno virtual, migraciones, systemd para Gunicorn y Nginx como proxy inverso."* | Creación de `deploy/deploy_ec2.sh`, `gunicorn.service` y `petcare_nginx.conf`, garantizando acceso público funcional. |
| **Fase 8: Seguridad y Roles (RBAC)** | Restringir acciones clínicas y administrativas según el rol del usuario autenticado. | *"Implementa control de acceso basado en roles con decoradores en Django para asegurar que solo veterinarios creen atenciones clínicas, recetas y exámenes, la recepcionista gestione citas y clientes, y el administrador audite."* | Implementación de `@solo_veterinario`, `@solo_recepcionista`, validación en `cita_cambiar_estado` y renderizado condicional en plantillas. |
<<<<<<< HEAD
| **Fase 9: DRF & CRUDs Robustos (Evaluación 4)** | Refactorizar la API REST con validaciones explícitas y endpoints completos para 4+ entidades. | *"Actúa como un Arquitecto de Software Senior experto en DRF... Asegura que existan endpoints RESTful completos (GET, POST, PUT, PATCH, DELETE) para Tutores, Mascotas, Citas y Fichas/Atenciones con validaciones explícitas (RUT chileno, anti-solapamiento PATCH-safe, signos vitales)."* | Implementación de `apps.api.validators`, `serializers.py` y `views.py` con `ModelViewSet`, filtros avanzados, acciones personalizadas, validación Módulo 11 y pruebas unitarias. |
| **Fase 10: Arquitectura AWS Distribuida (Evaluación 4)** | Desacoplar el sistema para 2 instancias EC2, RDS PostgreSQL, Amazon S3, API Gateway y JWT. | *"Diseña la arquitectura en la nube para separar Frontend y Backend en EC2 distintos, conectando a RDS PostgreSQL, sirviendo estáticos desde S3 y consumiendo vía API Gateway con JWT."* | Configuración de SimpleJWT, soporte S3 (`django-storages`), scripts de aprovisionamiento `deploy_backend_ec2.sh`, `deploy_frontend_ec2.sh`, configuraciones de Nginx y guía técnica `aws_architecture_guide.md`. |
=======
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286

---

## 3. Detalle de Prompts Clave y Reflexión Técnica

### Prompt Clave 1: Lógica Anti-Solapamiento de Citas
```python
# Consulta a la IA:
"¿Cómo puedo garantizar a nivel de ORM de Django que dos citas médicas no se solapen para un mismo veterinario, considerando que la fecha y los horarios de inicio y fin son campos separados?"

# Análisis de la solución adoptada:
Se implementó la lógica en el método `clean()` del modelo `Cita`:
hora_inicio__lt=self.hora_fin, hora_fin__gt=self.hora_inicio
Esta condición matemática cubre completamente solapamientos totales, parciales y de inclusión horaria, excluyendo citas canceladas y la misma cita al editarse (`exclude(pk=self.pk)`).
```

### Prompt Clave 2: Automatización de Medicina Preventiva
```python
# Consulta a la IA:
"¿Cómo enlazar la aplicación de una vacuna con el sistema de recordatorios preventivos sin requerir doble ingreso de datos por parte del recepcionista?"

# Análisis de la solución adoptada:
Se sobreescribió el método `save()` de `RegistroVacunacion` para que, tras persistir la dosis aplicada, ejecute un `update_or_create` en el modelo `Recordatorio`, calculando la fecha programada según la periodicidad en meses de la vacuna.
```

---

## 4. Conclusiones sobre la Asistencia de IA
El uso de IA permitió acelerar significativamente la estructuración inicial de código repetitivo (scaffolding de CRUDs, formularios y configuración de Nginx), permitiendo enfocar el esfuerzo de ingeniería en:
1. La integridad de las reglas del negocio clínico (anti-solapamiento y alertas preventivas).
2. La consistencia visual del Django Admin con badges HTML informativos.
3. El despliegue robusto en la nube de AWS con PostgreSQL.
<<<<<<< HEAD

---

## 5. Recomendaciones de Seguridad Generadas por IA Contrastadas con Documentación Oficial

En cumplimiento estricto con la pauta de evaluación (*"el estudiante deberá documentar al menos dos recomendaciones, contrastarlas con documentación oficial y justificar su aplicación o descarte"*), se detallan las siguientes recomendaciones técnicas:

### Recomendación de Seguridad 1: Hashing y Derivación de Contraseñas
* **Recomendación sugerida por la IA:**  
  *"Utilizar PBKDF2 con HMAC-SHA256 y un factor de costo elevado (mínimo 600.000 iteraciones) o migrar a Argon2id, asegurando un Salt criptográfico de al menos 128 bits generado mediante CSPRNG para neutralizar ataques basados en GPU y Rainbow Tables."*
* **Contraste con Documentación Técnica Oficial:**  
  - **Django Official Documentation (Password management in Django):** Django implementa por defecto `PBKDF2PasswordHasher` con SHA-256 e incrementa las iteraciones en cada versión (alcanzando 1.000.000 de iteraciones en Django 5.2/6.0), cumpliendo con las directrices de resistencia temporal.
  - **NIST Special Publication 800-63B (Digital Identity Guidelines, Sección 5.1.1.2):** Recomienda expresamente funciones de derivación de claves con consumo intensivo de memoria o cómputo (PBKDF2, Argon2, bcrypt, scrypt) combinadas con salts generados por generadores pseudoaleatorios criptográficamente seguros (`os.urandom`).
* **Justificación de Aplicación:**  
  **APLICADA.** Se configuró y auditó el hasher nativo de Django (`pbkdf2_sha256$1000000$...`). Se verificó empíricamente mediante el script `scripts/demostrar_criptografia.py` que ninguna contraseña se almacena en texto plano y que dos contraseñas idénticas generan hashes completamente distintos debido al Salt individual.

---

### Recomendación de Seguridad 2: Manejo de Tokens Anti-CSRF en API REST Stateless con JWT
* **Recomendación sugerida por la IA:**  
  *"Al desacoplar el frontend mediante JWT en el header `Authorization: Bearer <token>`, desactivar el middleware CSRF de Django para los endpoints de la API (`/api/*`), o bien descartar la alerta ZAP 10020 de ausencia de Anti-CSRF tokens, ya que el riesgo de Cross-Site Request Forgery es inexistente en peticiones que no dependen de cookies de sesión automáticas del navegador."*
* **Contraste con Documentación Técnica Oficial:**  
  - **OWASP REST Security Cheat Sheet (CSRF Protection in REST APIs):** Establece explícitamente: *"If your API relies purely on stateless authentication mechanisms like Bearer tokens in headers (not stored or sent automatically in browser cookies), it is inherently immune to standard CSRF attacks, because malicious third-party origins cannot force the browser to automatically attach custom headers like `Authorization` without explicit CORS consent."*
  - **IETF RFC 6750 (OAuth 2.0 Bearer Token Usage, Sección 5.2):** Especifica que el uso de tokens Bearer en encabezados HTTP desacopla la petición de las credenciales de sesión del User-Agent.
* **Justificación de Aplicación:**  
  **APLICADA (Alerta ZAP Descartada con Justificación Técnica).** En la inspección dinámica con OWASP ZAP (DAST), se identificó la alerta `10020 - Absence of Anti-CSRF Tokens`. Basado en la documentación técnica oficial de OWASP, se documentó y justificó técnicamente que la API no requiere token CSRF en `/api/*` al autenticarse mediante JWT Bearer y no por cookies implícitas, mitigando el vector de ataque sin introducir complejidad innecesaria.

---

### Recomendación de Seguridad 3: Limitación de Tasa (Rate Limiting / Throttling) en API Gateway
* **Recomendación sugerida por la IA:**  
  *"Configurar en Amazon API Gateway un límite de tasa reducido (Rate limit: 2 peticiones/segundo, Ráfaga/Burst: 5 peticiones) en la etapa de producción (`$default` o `prod`) para mitigar ataques de denegación de servicio (DoS) por fuerza bruta sobre `/api/auth/login/` y endpoints críticos."*
* **Contraste con Documentación Técnica Oficial:**  
  - **AWS Documentation (Amazon API Gateway - Throttling and Rate Limiting):** Explica que API Gateway emplea el algoritmo **Token Bucket**. Si la tasa o el volumen de ráfaga excede la capacidad disponible de fichas, API Gateway rechaza inmediatamente la solicitud con código de estado HTTP `429 Too Many Requests`, protegiendo la capacidad de cómputo del backend EC2 y de la base de datos RDS.
* **Justificación de Aplicación:**  
  **APLICADA.** Se configuró el límite de solicitudes en API Gateway y se desarrolló tanto en el frontend desacoplado (`frontend/app.js`) como en un script CLI (`scripts/test_rate_limit.py`) la batería de pruebas de concurrencia que verifica empíricamente la recepción del código HTTP 429 al superar el umbral.
=======
>>>>>>> b21a09ddb135b86d4719ca97b4778cbc56c0a286
