"""
AWS Lambda Function: Respaldo Periódico de Amazon RDS PostgreSQL cada 7 Horas
Evaluación Parcial N°4: Actividad 8 / Criterio P8 y O4
Estudiante: Vicente Flores - PetCare AWS Cloud

Disparador: Amazon EventBridge Scheduler con expresión cron: cron(0 */7 * * ? *)
Rol IAM Requerido: Permisos rds:CreateDBSnapshot, rds:DescribeDBSnapshots, rds:DeleteDBSnapshot
"""

import boto3
import os
from datetime import datetime, timezone, timedelta

# Cliente Boto3 para RDS
rds_client = boto3.client('rds')

# Parámetros configurables vía Variables de Entorno de Lambda
DB_INSTANCE_IDENTIFIER = os.environ.get('DB_INSTANCE_IDENTIFIER', 'petcare-rds-postgres')
RETENTION_DAYS = int(os.environ.get('RETENTION_DAYS', '7'))


def lambda_handler(event, context):
    """
    Función que genera un snapshot manual de RDS con marca de tiempo precisa
    y elimina snapshots antiguos que superen los días de retención.
    """
    ahora = datetime.now(timezone.utc)
    timestamp_str = ahora.strftime('%Y%m%d-%H%M%S')
    snapshot_identifier = f"petcare-manual-7h-{timestamp_str}"

    print(f">> [1/3] Iniciando creación de snapshot para instancia '{DB_INSTANCE_IDENTIFIER}'...")
    print(f">> Snapshot ID: {snapshot_identifier}")

    try:
        # 1. Crear Snapshot Manual
        response = rds_client.create_db_snapshot(
            DBSnapshotIdentifier=snapshot_identifier,
            DBInstanceIdentifier=DB_INSTANCE_IDENTIFIER,
            Tags=[
                {'Key': 'CreatedBy', 'Value': 'LambdaEventBridgeScheduler'},
                {'Key': 'Schedule', 'Value': 'Every7Hours'},
                {'Key': 'Project', 'Value': 'PetCare-Evaluacion4'},
            ]
        )
        print(f">> [2/3] Snapshot solicitado exitosamente. Estado: {response['DBSnapshot']['Status']}")

        # 2. Limpieza de Snapshots que superen la política de retención (ej: 7 días)
        limite_retencion = ahora - timedelta(days=RETENTION_DAYS)
        print(f">> [3/3] Verificando snapshots antiguos previos a {limite_retencion.isoformat()}...")

        snapshots_existentes = rds_client.describe_db_snapshots(
            DBInstanceIdentifier=DB_INSTANCE_IDENTIFIER,
            SnapshotType='manual'
        )['DBSnapshots']

        eliminados = 0
        for snap in snapshots_existentes:
            snap_id = snap['DBSnapshotIdentifier']
            if snap_id.startswith('petcare-manual-7h-'):
                fecha_creacion = snap.get('SnapshotCreateTime')
                if fecha_creacion and fecha_creacion < limite_retencion:
                    print(f"   -> Eliminando snapshot caducado: {snap_id}")
                    rds_client.delete_db_snapshot(DBSnapshotIdentifier=snap_id)
                    eliminados += 1

        print(f">> Proceso finalizado. Snapshots caducados eliminados: {eliminados}")

        return {
            'statusCode': 200,
            'body': {
                'message': 'Snapshot creado exitosamente y retención auditada.',
                'snapshot_id': snapshot_identifier,
                'db_instance': DB_INSTANCE_IDENTIFIER,
                'timestamp': ahora.isoformat()
            }
        }

    except Exception as e:
        print(f"❌ Error al gestionar snapshot de RDS: {str(e)}")
        raise e

