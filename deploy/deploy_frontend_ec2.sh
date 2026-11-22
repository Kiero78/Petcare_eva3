#!/usr/bin/env bash
# ==============================================================================
# Script de Despliegue: PetCare Frontend en Instancia AWS EC2 Independiente
# Evaluación Parcial N°4 - Arquitectura Desacoplada en AWS
# ==============================================================================

set -e

echo "=========================================================="
echo "🌐 Desplegando Frontend PetCare en Instancia AWS EC2"
echo "=========================================================="

FRONTEND_DIR="/home/ubuntu/petcare_frontend"

# 1. Actualización de paquetes e instalación de Nginx
sudo apt update -y
sudo apt install -y nginx curl git

# 2. Preparación del directorio web y despliegue del Frontend
sudo mkdir -p "$FRONTEND_DIR/dist"
sudo cp -r frontend/* "$FRONTEND_DIR/dist/"
sudo chown -R ubuntu:ubuntu "$FRONTEND_DIR"

# 3. Configuración de Nginx para servir el Frontend y enrutar la API
sudo cp deploy/nginx_frontend.conf /etc/nginx/sites-available/petcare_frontend
sudo rm -f /etc/nginx/sites-enabled/default
sudo ln -sf /etc/nginx/sites-available/petcare_frontend /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

PUBLIC_IP=$(curl -s http://checkip.amazonaws.com || echo "localhost")
echo "=========================================================="
echo "🎉 ¡FRONTEND DESPLEGADO EXITOSAMENTE EN AWS EC2!"
echo "URL Pública del Frontend: http://$PUBLIC_IP/"
echo "=========================================================="
