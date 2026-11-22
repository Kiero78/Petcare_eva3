#!/usr/bin/env bash
# ==============================================================================
# Script de Despliegue Automatizado: PetCare Backend DRF en AWS EC2
# Evaluación Parcial N°4 - Arquitectura Distribuida en AWS
# ==============================================================================

set -e

echo "=========================================================="
echo "🐾 Desplegando Backend DRF PetCare (AWS EC2 + RDS + S3)"
echo "=========================================================="

APP_DIR="/home/ubuntu/petcare_backend"

# 1. Actualización de paquetes
echo ">> [1/7] Actualizando paquetes del sistema..."
sudo apt update -y
sudo apt upgrade -y

# 2. Instalación de dependencias del sistema para Django y PostgreSQL
echo ">> [2/7] Instalando Python 3, herramientas de compilación y Nginx..."
sudo apt install -y python3-pip python3-venv python3-dev \
    libpq-dev nginx curl git

# 3. Preparación de carpeta y repositorio
echo ">> [3/7] Preparando directorio de la aplicación..."
sudo mkdir -p "$APP_DIR"
sudo chown -R ubuntu:ubuntu "$APP_DIR"

cd "$APP_DIR"

# 4. Entorno virtual Python y dependencias
echo ">> [4/7] Configurando entorno virtual e instalando requirements..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 5. Configurar .env si no existe
echo ">> [5/7] Verificando archivo de configuración .env..."
if [ ! -f ".env" ]; then
    echo ">> Creando .env base. Por favor configure las credenciales de AWS RDS y S3."
    cp .env.example .env
fi

# 6. Migraciones contra AWS RDS PostgreSQL
echo ">> [6/7] Ejecutando migraciones contra AWS RDS PostgreSQL..."
python manage.py migrate
python manage.py seed_data

# Si S3 está activo, subirá estáticos al bucket; de lo contrario a staticfiles local
python manage.py collectstatic --noinput || true

# 7. Configuración de Gunicorn y Nginx
echo ">> [7/7] Configurando servicios Systemd y Nginx..."
sudo cp deploy/gunicorn.service /etc/systemd/system/petcare_backend.service
sudo systemctl daemon-reload
sudo systemctl start petcare_backend
sudo systemctl enable petcare_backend

sudo cp deploy/nginx_backend.conf /etc/nginx/sites-available/petcare_backend
sudo rm -f /etc/nginx/sites-enabled/default
sudo ln -sf /etc/nginx/sites-available/petcare_backend /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

PUBLIC_IP=$(curl -s http://checkip.amazonaws.com || echo "localhost")
echo "=========================================================="
echo "🎉 ¡BACKEND DESPLEGADO EXITOSAMENTE EN AWS EC2!"
echo "API DRF: http://$PUBLIC_IP/api/"
echo "Health Check: http://$PUBLIC_IP/api/health/"
echo "Django Admin: http://$PUBLIC_IP/admin/"
echo "JWT Login: http://$PUBLIC_IP/api/auth/login/"
echo "=========================================================="
