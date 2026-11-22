"""
Script de Prueba de Carga y Throttling (Rate Limiting) en Amazon API Gateway
Evaluación Parcial N°4: Actividad 4 / Criterios P6 y O3
Estudiante: Vicente Flores - PetCare AWS Cloud
"""

import sys
import time
import argparse
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed


def ejecutar_prueba_rate_limit(url: str, total_peticiones: int = 10, concurrencia: int = 5):
    print("=" * 75)
    print("⚡ PRUEBA DE RATE LIMITING Y THROTTLING (AMAZON API GATEWAY)")
    print("=" * 75)
    print(f"URL Objetivo:        {url}")
    print(f"Peticiones Totales:  {total_peticiones}")
    print(f"Hilos Concurrentes:  {concurrencia}")
    print("=" * 75)

    def enviar_peticion(req_id: int):
        inicio = time.time()
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "PetCare-LoadTester/1.0",
                "Accept": "application/json"
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                duracion = (time.time() - inicio) * 1000
                return req_id, response.status, response.reason, duracion
        except urllib.error.HTTPError as e:
            duracion = (time.time() - inicio) * 1000
            return req_id, e.code, e.reason, duracion
        except Exception as e:
            duracion = (time.time() - inicio) * 1000
            return req_id, 0, str(e), duracion

    resultados = []
    tiempo_inicio_total = time.time()

    with ThreadPoolExecutor(max_workers=concurrencia) as executor:
        futures = [executor.submit(enviar_peticion, i + 1) for i in range(total_peticiones)]
        for future in as_completed(futures):
            resultados.append(future.result())

    tiempo_total = (time.time() - tiempo_inicio_total) * 1000
    resultados.sort(key=lambda x: x[0])

    print("\nDetalle de Respuestas:")
    print("┌──────────────┬─────────────┬────────────────────────────────┬──────────────┐")
    print("│ Solicitud #  │ Código HTTP │ Mensaje / Estado               │ Latencia     │")
    print("├──────────────┼─────────────┼────────────────────────────────┼──────────────┤")

    conteo_estados = {}
    for req_id, code, msg, duracion in resultados:
        conteo_estados[code] = conteo_estados.get(code, 0) + 1
        alerta = " ⚠️ THROTTLED (RATE LIMIT)" if code == 429 else ""
        print(f"│ Req #{req_id:<7} │ HTTP {code:<6} │ {msg[:28]:<30} │ {duracion:>7.1f} ms {alerta}│")

    print("└──────────────┴─────────────┴────────────────────────────────┴──────────────┘")

    print("\nResumen Estadístico:")
    print(f"• Tiempo total de la ráfaga: {tiempo_total:.1f} ms")
    for code, count in conteo_estados.items():
        if code == 429:
            print(f"• HTTP 429 (Too Many Requests): {count} solicitudes bloqueadas por API Gateway")
        elif code == 200:
            print(f"• HTTP 200 (OK):                 {count} solicitudes aceptadas")
        else:
            print(f"• HTTP {code}:                   {count} solicitudes")

    print("\nConclusión Técnica:")
    if 429 in conteo_estados:
        print("🎯 ¡COMPROBADO! Amazon API Gateway aplicó correctamente la limitación de tasa (Throttling).")
        print("   El algoritmo Token Bucket agotó las fichas de ráfaga y retornó HTTP 429.")
    else:
        print("ℹ️ No se observaron rechazos 429. Si está probando contra el servidor EC2 directo o local,")
        print("   debe apuntar al endpoint de Amazon API Gateway que tiene configurado el Throttling.")
        print("   Ejemplo: python scripts/test_rate_limit.py --url https://<api-id>.execute-api.us-east-1.amazonaws.com/api/health/")
    print("=" * 75)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Prueba de Rate Limiting en Amazon API Gateway")
    parser.add_argument("--url", default="http://127.0.0.1:8000/api/health/", help="URL del endpoint a probar")
    parser.add_argument("--total", type=int, default=10, help="Total de peticiones a enviar en ráfaga")
    parser.add_argument("--concurrency", type=int, default=8, help="Número de hilos concurrentes")
    args = parser.parse_args()

    ejecutar_prueba_rate_limit(args.url, args.total, args.concurrency)

