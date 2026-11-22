# ⏱️ GUÍA ESTRATÉGICA DE DEFENSA ORAL (5 MINUTOS)
## Evaluación N°4: Arquitectura AWS, Integración RESTful y Seguridad Backend
**Estudiante:** Vicente Flores | **Docente:** Marcelo Alvarado Aravena  
**Proyecto:** PetCare Sistema Clínico Cloud

---

## 🎯 PROTOCOLO Y CRONOGRAMA MINUTO A MINUTO

> [!IMPORTANT]
> **Regla de Oro:** 5 minutos pasan volando. Ten abiertas 3 pestañas antes de tu turno:
> 1. El **Frontend Desacoplado** (`frontend/index.html` en el navegador).
> 2. El **Informe Técnico con el Índice de Evidencias** (`INFORME_TECNICO_EVALUACION_4.md`).
> 3. La terminal con los scripts listos para ejecutar.

---

### ⏱️ MINUTO 0:00 a 1:00 — DEMOSTRACIÓN FUNCIONAL (CRITERIO P1, P2 Y P4)
**Objetivo:** Demostrar en vivo el flujo *Frontend -> API REST (JSON + JWT) -> Persistencia en PostgreSQL*.

* **Qué hacer en pantalla:**
  1. En el frontend desacoplado, haz clic en el botón rápido **`Admin`** y presiona **`Obtener Token JWT`**.
  2. Muestra que el token aparece en pantalla con el rol `ADMIN` inyectado y que la consola derecha muestra `POST /api/auth/login/` con `HTTP 200 OK`.
  3. En el formulario de Tutores, escribe:
     - Nombres: `Valentina`
     - Apellidos: `Rojas`
     - RUT: `14.234.567-6` *(¡RUT con DV matemático correcto!)*
     - Correo: `valentina@petcare.cl`
  4. Presiona **`Crear Tutor en RDS`**.
  5. Señala la consola lateral derecha:
     - Método: `POST /api/tutores/`
     - Cabecera: `Authorization: Bearer eyJ...`
     - Respuesta: `HTTP 201 CREATED`
  6. Muestra que el nuevo registro aparece en la tabla inferior persistido directamente desde PostgreSQL.

* **Qué decir (Guión verbal de 50 segundos):**
  > *"Profesor, buenos días. Comenzamos con la demostración funcional del frontend desacoplado. Hemos iniciado sesión obteniendo un token JWT Stateless mediante SimpleJWT. Ahora, registramos un nuevo cliente tutor con validación matemática estricta de RUT chileno bajo Módulo 11. Al enviar la petición vía Fetch, la consola de tráfico evidencia el envío del header `Authorization: Bearer`, el cuerpo en formato JSON y la respuesta `HTTP 201 CREATED`. El registro queda persistido de inmediato en Amazon RDS PostgreSQL, validando la integración completa y desacoplada de la solución."*

---

### ⏱️ MINUTO 1:00 a 2:30 — ARQUITECTURA Y SEGURIDAD AWS (CRITERIO P3, P6 Y P7)
**Objetivo:** Mostrar el índice de evidencias numeradas, API Gateway con Rate Limit, RDS y S3.

* **Qué hacer en pantalla:**
  1. Muestra la tabla del **Índice de Evidencias (E1 a E8)** del informe técnico.
  2. En el frontend, baja a la sección **3. Comprobación de Rate Limiting** y presiona el botón rojo: **`Ejecutar Ráfaga de 8 Solicitudes Simultáneas`**.
  3. Muestra cómo las solicitudes que superan el límite responden con **`HTTP 429 Too Many Requests`**.
  4. Muestra brevemente el diagrama de arquitectura con las capas públicas y privadas.

* **Qué decir (Guión verbal de 1 minuto 20 segundos):**
  > *"Pasando a la arquitectura en la nube de AWS, el sistema separa estrictamente responsabilidades en dos instancias EC2: una en la subred pública con Nginx para el frontend y otra para el backend DRF con Gunicorn. El punto de entrada a la API está protegido por Amazon API Gateway en modalidad HTTP API.*  
  > *Como puede apreciar en pantalla al presionar la ráfaga de concurrencia, API Gateway aplica el algoritmo Token Bucket con una tasa de 2 req/segundo y ráfaga de 5 req. Al sobrepasar el umbral, el servicio responde inmediatamente con `HTTP 429 Too Many Requests`, protegiendo al backend de ataques de denegación de servicio.*  
  > *A nivel de datos, la base de datos PostgreSQL en Amazon RDS reside en una subred privada aislada, con cifrado en reposo mediante AWS KMS y un Security Group restringido en el puerto 5432 únicamente para la IP privada de la EC2 del backend. Por último, los adjuntos clínicos y estáticos se resguardan en Amazon S3 con cifrado SSE-S3 y acceso restringido mediante URLs prefirmadas."*

---

### ⏱️ MINUTO 2:30 a 3:00 — SAST, DAST Y MONITOREO (CRITERIO P5 Y P8)
**Objetivo:** Evidenciar SonarQube, OWASP ZAP, CloudWatch y respaldos.

* **Qué hacer en pantalla:**
  1. Muestra la tabla comparativa de SAST vs DAST en el informe técnico.
  2. Menciona la alarma de CloudWatch y la automatización del respaldo cada 7 horas.

* **Qué decir (Guión verbal de 30 segundos):**
  > *"En desarrollo seguro, auditamos el backend con SonarQube (SAST), corrigiendo el hallazgo S4507 mediante parametrización estricta de variables `.env` para `DEBUG=False` y orígenes CORS autorizados. Con OWASP ZAP (DAST) mitigamos alertas de MIME-confusion incorporando cabeceras `X-Content-Type-Options: nosniff` y `X-Frame-Options: DENY`, descartando técnicamente la alerta de Anti-CSRF al ser una API stateless con Bearer JWT.*  
  > *En observabilidad, configuramos una alarma en Amazon CloudWatch para `CPUUtilization >= 80%` con alertas por Amazon SNS, y para el requisito de respaldo cada 7 horas diseñamos una arquitectura serverless con Amazon EventBridge Scheduler y una función AWS Lambda en Python."*

---

### ⏱️ MINUTO 3:00 a 5:00 — PREGUNTAS TÉCNICAS ORALES (CRITERIOS O1, O2, O3, O4)
El docente seleccionará 2 preguntas de bloques diferentes. A continuación tienes las respuestas maestras (10/10 puntos):

---

## 📚 BANCO DE RESPUESTAS MAESTRAS PARA LA EVALUACIÓN ORAL

### 🔷 BLOQUE A: DESARROLLO SEGURO – SAST Y DAST (CRITERIO O1)

#### Pregunta A1: ¿Cuál es la diferencia fundamental entre SAST y DAST, y por qué son complementarios?
* **Respuesta 10/10:**
  > *"La diferencia radica en el enfoque y el estado de la aplicación. **SAST** (Static Application Security Testing), como SonarQube, analiza el código fuente estático en caja blanca, sin ejecutar el software. Permite detectar vulnerabilidades tempranas en el SDLC como inyecciones SQL en consultas ORM, credenciales en duro o complejidad ciclomática, señalando el archivo y la línea exacta.*  
  > *Por otro lado, **DAST** (Dynamic Application Security Testing), como OWASP ZAP, evalúa la aplicación compilada y en ejecución desde una perspectiva de caja negra externa, analizando peticiones y respuestas HTTP. Detecta problemas que el código estático no ve, como cabeceras de seguridad ausentes, fugas de información en encabezados del servidor, fallos de CORS y omisiones de rate limiting.*  
  > *Son complementarios porque SAST asegura la calidad interna del código y DAST verifica la robustez real del entorno desplegado frente a ataques de red."*

#### Pregunta A2: Mencione un hallazgo real encontrado en su proyecto mediante SAST o DAST y cómo lo solucionó o justificó.
* **Respuesta 10/10:**
  > *"En SonarQube (SAST) identificamos la regla `python:S4507`, que advertía sobre el riesgo de desplegar con `DEBUG=True` o `CORS_ALLOW_ALL=True`. Lo solucionamos en `settings.py` integrando `python-dotenv`, forzando `DEBUG=False` en producción y restringiendo `CORS_ALLOWED_ORIGINS` exclusivamente a la IP/dominio del Frontend EC2 y al API Gateway.*  
  > *En OWASP ZAP (DAST), se levantó la alerta `10020` por ausencia de tokens Anti-CSRF. La descartamos con justificación técnica oficial basada en RFC 6750 y OWASP: dado que nuestra API utiliza autenticación stateless basada en tokens JWT Bearer enviados en el header `Authorization` (y no en cookies de sesión automáticas), los ataques de CSRF no tienen vector de explotación."*

---

### 🔷 BLOQUE B: CRIPTOGRAFÍA Y CONTRASEÑAS (CRITERIO O2)

#### Pregunta B1: ¿Qué es una función hash y qué diferencias tiene con el cifrado y la codificación?
* **Respuesta 10/10:**
  > *"Una **función hash** es un algoritmo matemático unidireccional e irreversible que transforma una entrada de tamaño arbitrario en una cadena de longitud fija. Posee tres propiedades esenciales: determinismo, resistencia a preimagen (imposible deducir la contraseña a partir del hash) y resistencia a colisiones, además de un marcado efecto avalancha.*  
  > *La diferencia con el **cifrado** es que el cifrado es bidireccional y reversible mediante una clave secreta (simétrico como AES o asimétrico como RSA), diseñado para proteger datos que deben recuperarse.*  
  > *Por su parte, la **codificación** (como Base64) solo cambia el formato de representación de los datos para su transmisión, sin clave secreta ni propósito de confidencialidad; cualquiera puede decodificarlo al instante."*

#### Pregunta B2: ¿Por qué MD5 no es apto para contraseñas y qué rol cumple el Salt y PBKDF2 en Django?
* **Respuesta 10/10:**
  > *"**MD5** es totalmente inseguro para contraseñas por dos razones: primero, sus algoritmos sufren de colisiones matemáticas severas; segundo, fue diseñado para ser ultra rápido en checksums de archivos, lo que hoy permite a atacantes calcular miles de millones de hashes por segundo en tarjetas gráficas usando tablas Rainbow.*  
  > *El **Salt** es una secuencia aleatoria criptográfica única por usuario generada con CSPRNG (`os.urandom`). Al concatenarse con la contraseña antes del hasheo, garantiza que dos usuarios con la misma contraseña tengan hashes completamente diferentes, inutilizando las Rainbow Tables.*  
  > *En nuestro proyecto, Django utiliza **PBKDF2 con HMAC-SHA256 y 1.000.000 de iteraciones**. Este elevado factor de costo computacional ralentiza deliberadamente el cálculo por diseño, volviendo inviable cualquier ataque de fuerza bruta moderno."*

---

### 🔷 BLOQUE C: API GATEWAY, THROTTLING Y PROTECCIÓN DE SERVICIOS (CRITERIO O3)

#### Pregunta C1: ¿Qué tipo de API Gateway utilizó (HTTP API vs REST API) y cómo funciona el Rate Limiting (Throttling)?
* **Respuesta 10/10:**
  > *"Seleccionamos **Amazon HTTP API** debido a que está optimizada específicamente para actuar como proxy de microservicios con latencia ultra baja (menos de 10 ms de sobrecarga), soporte nativo de CORS y un costo hasta 70% menor que las REST API tradicionales.*  
  > *El **Throttling** se basa en el algoritmo **Token Bucket** (Cubo de Fichas). Se define una tasa de llenado continuo (en nuestro proyecto, 2 tokens por segundo) y una capacidad máxima del cubo para absorber ráfagas (burst de 5 tokens). Cada solicitud entrante consume una ficha. Si el flujo supera la tasa y agota las fichas del cubo, API Gateway descarta la solicitud inmediatamente con el código de error `HTTP 429 Too Many Requests`, evitando la saturación del backend EC2 y de la base de datos RDS."*

#### Pregunta C2: Explique la diferencia entre autenticación, autorización, rate limiting y protección DDoS (AWS WAF / Shield).
* **Respuesta 10/10:**
  > *"Cada concepto aborda una capa defensiva distinta:  
  > 1. **Autenticación (¿Quién eres?):** Verifica la identidad del cliente mediante credenciales y emite un token JWT firmado.  
  > 2. **Autorización (¿Qué puedes hacer?):** Control de acceso por roles (RBAC) que determina si el usuario autenticado tiene permisos para un recurso (ejemplo: solo veterinarios pueden crear fichas médicas).  
  > 3. **Rate Limiting:** Control de frecuencia que limita el número de solicitudes permitidas en un intervalo temporal para prevenir abusos y fuerza bruta.  
  > 4. **Protección DDoS:** Defensa perimetral contra ataques volumétricos masivos de denegación de servicio en capas 3, 4 y 7. En AWS esto lo cubren **AWS Shield Standard** (mitigación SYN floods/UDP reflejados en el borde de red) y **AWS WAF**, que inspecciona reglas L7 (como inyecciones SQL y bloqueos por reputación de IP) antes de que el tráfico toque la infraestructura."*

---

### 🔷 BLOQUE D: AWS, CIFRADO, MONITOREO Y RESPALDOS (CRITERIO O4)

#### Pregunta D1: ¿Cómo garantizó la seguridad en Amazon RDS y Amazon S3 en términos de cifrado y permisos?
* **Respuesta 10/10:**
  > *"En **Amazon RDS PostgreSQL**, implementamos defensa en profundidad: la base de datos se desplegó en una subred privada sin acceso a internet; su Security Group autoriza únicamente tráfico en el puerto 5432 proveniente del Security Group de la EC2 Backend; el cifrado en reposo se activó con **AWS KMS** al crear la instancia; y el tráfico en tránsito viaja cifrado con TLS forzando `sslmode=require`.*  
  > *En **Amazon S3**, el bucket posee cifrado en reposo mediante **SSE-S3 (AES-256)** y la directiva `Block Public Access` activada para salvaguardar la privacidad de las fichas clínicas. La lectura de archivos sensibles se realiza mediante **URLs prefirmadas temporales** (generadas con `boto3` con expiración de 15 minutos), asegurando el principio de mínimo privilegio."*

#### Pregunta D2: ¿Cuál es la diferencia entre un snapshot y un respaldo automático de RDS, y cómo resolvería el requerimiento de respaldo cada 7 horas?
* **Respuesta 10/10:**
  > *"Los **respaldos automáticos** de RDS se ejecutan diariamente durante una ventana de mantenimiento y se combinan con el registro de logs transaccionales (WAL), permitiendo la recuperación a un punto específico en el tiempo (Point-In-Time Recovery o PITR) hasta con precisión de segundos durante la ventana de retención (1 a 35 días), pero se eliminan si la instancia se destruye.*  
  > *Un **snapshot manual**, en cambio, es una fotografía completa e inmutable iniciada a discreción, que persiste indefinidamente en AWS hasta que el administrador la elimine explícitamente.*  
  > *Dado que RDS no ofrece de forma nativa una frecuencia automática cada 7 horas, implementamos una solución serverless decoupled: programamos una regla cron en **Amazon EventBridge Scheduler** (`cron(0 */7 * * ? *)`) que invoca cada 7 horas una función **AWS Lambda** en Python (`deploy/lambda_backup_rds.py`). La función ejecuta `rds.create_db_snapshot()` con marca de tiempo y aplica una política de retención para eliminar snapshots manuales con más de 7 días de antigüedad."*

