import boto3
import uuid
import os
import json

def lambda_handler(event, context):
    try:
        # ===== Log de entrada (INFO) =====
        print(json.dumps({
            "tipo": "INFO",
            "log_datos": {
                "mensaje": "Evento recibido en CrearPelicula",
                "event": event
            }
        }))

        # Si body viene como string desde API Gateway, lo parseamos
        body = event.get("body")
        if isinstance(body, str):
            body = json.loads(body)

        tenant_id = body["tenant_id"]
        pelicula_datos = body["pelicula_datos"]
        nombre_tabla = os.environ["TABLE_NAME"]

        # Proceso
        uuidv4 = str(uuid.uuid4())
        pelicula = {
            "tenant_id": tenant_id,
            "uuid": uuidv4,
            "pelicula_datos": pelicula_datos
        }

        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table(nombre_tabla)
        response = table.put_item(Item=pelicula)

        # ===== Log de salida correcta (INFO) =====
        print(json.dumps({
            "tipo": "INFO",
            "log_datos": {
                "mensaje": "Pelicula creada correctamente",
                "pelicula": pelicula,
                "put_item_response": response
            }
        }))

        # Respuesta HTTP (para API Gateway proxy)
        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps({
                "mensaje": "Pelicula creada",
                "pelicula": pelicula
            })
        }

    except Exception as e:
        # ===== Log de error (ERROR) =====
        print(json.dumps({
            "tipo": "ERROR",
            "log_datos": {
                "mensaje": "Error al crear pelicula",
                "error": str(e),
                "event": event  # ayuda a debuggear
            }
        }))

        # Respuesta HTTP de error
        return {
            "statusCode": 500,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps({
                "mensaje": "Error interno al crear la pelicula"
            })
        }
