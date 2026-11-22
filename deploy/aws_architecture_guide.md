# ☁️ Guía de Arquitectura Distribuida en AWS - PetCare
**Evaluación Parcial N°4: Arquitectura en la Nube y Microservicios Desacoplados**  
**Frameworks:** Django 5.2 + Django REST Framework + SimpleJWT  
**Infraestructura:** AWS EC2 (Frontend & Backend), AWS RDS PostgreSQL, Amazon S3, Amazon API Gateway  

---

## 1. Diagrama de Arquitectura en AWS

```mermaid
flowchart TD
    subgraph Clientes [" Usuarios Finales "]
        Browser["🖥️ Navegador Web / Cliente Móvil"]
    end

    subgraph AWS_Cloud [" Nube de AWS (Region: us-east-1) "]
        
        subgraph Public_Subnet [" Subred Pública "]
            EC2_Front["🌐 Instancia EC2: Frontend\n(Nginx Web Server / SPA)\nIP Pública: 54.x.x.x"]
            APIGW["🚪 Amazon API Gateway\n(HTTP API / Reverse Proxy)\nhttps://api-id.execute-api..."]
        end

        subgraph Storage_Layer [" Almacenamiento Distribuido "]
            S3["🪣 Amazon S3 Bucket\n(Estáticos, Fotos Mascotas y Exámenes)\npetcare-storage.s3.amazonaws.com"]
        end

        subgraph App_Subnet [" Subred de Aplicación "]
            EC2_Back["⚙️ Instancia EC2: Backend DRF\n(Gunicorn + Nginx + Django REST)\nIP Privada / Pública controlada"]
        end

        subgraph Data_Subnet [" Subred Privada de Datos "]
            RDS["🐘 Amazon RDS PostgreSQL\n(Base de Datos Relacional Multi-AZ)\nPuerto: 5432 (Aislado)"]
        end
    end

    Browser -->|1. Solicita Interfaz Web (HTTP/HTTPS)| EC2_Front
    Browser -->|2. Peticiones API REST (con JWT Bearer Token)| APIGW
    APIGW -->|3. Enruta /api/* con headers preservados| EC2_Back
    EC2_Back -->|4. Consultas SQL ORM| RDS
    EC2_Back -->|5. Carga y lectura de adjuntos/fotos| S3
    Browser -.->|6. Carga directa de imágenes y CSS| S3
```

---

## 2. Componentes de la Arquitectura

| Componente | Rol en la Solución | Configuración y Seguridad |
| :--- | :--- | :--- |
| **EC2 Frontend** | Servir los archivos estáticos de la interfaz web desacoplada. | Nginx en puerto 80/443 con compresión Gzip y try_files para SPA. |
| **Amazon API Gateway** | Punto de entrada único para la API REST. Gestiona enrutamiento, CORS y desacoplamiento. | API HTTP con integración `HTTP_PROXY` hacia el EC2 Backend (`/api/{proxy+}`). |
| **EC2 Backend (DRF)** | Capa de lógica de negocio y endpoints RESTful con Django REST Framework. | Gunicorn con 3 workers unix socket + Nginx proxy inverso. Autenticación JWT. |
| **Amazon RDS PostgreSQL** | Persistencia relacional de datos clínicos, citas, tutores y recetas. | PostgreSQL 15+, alojado en Subred privada, accesible solo desde el Security Group del Backend. |
| **Amazon S3** | Repositorio de objetos distribuidos para fotos de mascotas, recetas y resultados de exámenes. | Bucket privado con credenciales IAM o pre-signed URLs / políticas de lectura pública para assets. |

---

## 3. Paso a Paso para Despliegue en AWS

### Paso 1: Configuración de Amazon RDS (PostgreSQL)
1. En la consola de AWS, ir a **RDS > Databases > Create database**.
2. Elegir **Standard Create** > **PostgreSQL**.
3. Versión: PostgreSQL 15 o superior.
4. Template: **Free tier**.
5. DB instance identifier: `petcare-rds-postgres`.
6. Credenciales maestras:
   - Master username: `petcare_admin`
   - Master password: `<contraseña_segura>`
7. Connectivity:
   - VPC: Misma VPC donde residirán las instancias EC2.
   - Public access: **No** (recomendado para seguridad) o **Yes** solo si se prueba desde fuera.
   - Security Group: Crear `petcare-rds-sg`, permitiendo tráfico de entrada en puerto `5432` únicamente desde el Security Group del Backend EC2 (`petcare-backend-sg`).
8. Configuración inicial de BD: Database name = `petcare_db`.

---

### Paso 2: Configuración del Bucket Amazon S3
1. Ir a **S3 > Create bucket**.
2. Bucket name: `petcare-cloud-storage-2026` (nombre global único).
3. Región: `us-east-1` (o la región correspondiente).
4. Configurar **CORS (Cross-Origin Resource Sharing)** en la pestaña *Permissions*:
```json
[
    {
        "AllowedHeaders": ["*"],
        "AllowedMethods": ["GET", "PUT", "POST", "DELETE", "HEAD"],
        "AllowedOrigins": ["*"],
        "ExposeHeaders": ["ETag"]
    }
]
```
5. Crear un usuario IAM con permisos `AmazonS3FullAccess` o política restringida al bucket para obtener el `AWS_ACCESS_KEY_ID` y `AWS_SECRET_ACCESS_KEY`.

---

### Paso 3: Configuración de Instancia EC2 Backend (DRF)
1. Lanzar una instancia EC2 con **Ubuntu 24.04 LTS / 22.04 LTS** (tipo `t2.micro` o `t3.micro`).
2. Security Group (`petcare-backend-sg`):
   - Inbound: Puerto `22` (SSH), Puerto `80` (HTTP) desde cualquier IP o restringido a API Gateway.
3. Conectarse por SSH a la instancia:
   ```bash
   ssh -i "tu-llave.pem" ubuntu@<IP_PUBLICA_BACKEND>
   ```
4. Clonar el proyecto en `/home/ubuntu/petcare_backend`:
   ```bash
   git clone <URL_REPOSITORIO> petcare_backend
   cd petcare_backend
   ```
5. Configurar el archivo `.env`:
   ```bash
   cp .env.example .env
   nano .env
   ```
   *Rellenar con los datos de RDS (`DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`), `USE_POSTGRES=True`, `USE_S3=True` y credenciales AWS S3.*
6. Ejecutar el script automatizado:
   ```bash
   chmod +x deploy/deploy_backend_ec2.sh
   ./deploy/deploy_backend_ec2.sh
   ```

---

### Paso 4: Configuración de Amazon API Gateway
1. Ir a **API Gateway > Create API > HTTP API > Build**.
2. Nombre: `PetCare-API-Gateway`.
3. Configurar Integración:
   - Type: **HTTP**.
   - URL: `http://<IP_PUBLICA_EC2_BACKEND>/api`
4. Configurar Rutas:
   - Method: `ANY`
   - Resource path: `/{proxy+}`
   - Integration target: La integración HTTP definida.
5. Configurar CORS en API Gateway:
   - Access-Control-Allow-Origin: `*` (o la IP/dominio del Frontend EC2).
   - Access-Control-Allow-Headers: `authorization,content-type,x-requested-with`.
   - Access-Control-Allow-Methods: `GET,POST,PUT,PATCH,DELETE,OPTIONS`.
6. Desplegar la API en el stage `$default`.
7. Tomar nota de la URL generada: `https://<api-id>.execute-api.us-east-1.amazonaws.com`.

---

### Paso 5: Configuración de Instancia EC2 Frontend
1. Lanzar una segunda instancia EC2 con **Ubuntu 24.04 LTS** (`petcare-frontend`).
2. Security Group:
   - Inbound: Puerto `22` (SSH), Puerto `80` (HTTP público), Puerto `443` (HTTPS).
3. Conectarse por SSH y desplegar:
   ```bash
   git clone <URL_REPOSITORIO> petcare_frontend
   cd petcare_frontend
   chmod +x deploy/deploy_frontend_ec2.sh
   ./deploy/deploy_frontend_ec2.sh
   ```
4. El Frontend consumirá directamente los endpoints a través de Amazon API Gateway mediante Bearer Token JWT.

---

## 4. Endpoints Principales de la API REST

### Autenticación JWT
- `POST /api/auth/login/`: Autentica usuario y retorna tokens (`access`, `refresh`) y datos de rol.
- `POST /api/auth/token/refresh/`: Refresca un token de acceso expirado.
- `GET /api/auth/me/`: Información del usuario autenticado actual.

### CRUDs Principales
| Entidad | Endpoint Base | Métodos Permitidos | Acciones Personalizadas |
| :--- | :--- | :--- | :--- |
| **Tutores** | `/api/tutores/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `GET /{id}/mascotas/`, `GET /{id}/citas/` |
| **Mascotas** | `/api/mascotas/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `GET /{id}/historial_clinico/`, `GET /{id}/vacunas/` |
| **Citas** | `/api/citas/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `POST /{id}/cambiar-estado/` |
| **Fichas Clínicas** | `/api/fichas/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | `POST /{id}/agregar-alerta/` |
| **Atenciones** | `/api/atenciones/` | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` | Sincroniza peso y finaliza cita asociada |
| **Health Check** | `/api/health/` | `GET` | Diagnóstico de salud y conexión a BD |
