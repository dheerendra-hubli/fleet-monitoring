import pika, os, json

RABBIT_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/")

def publish_telemetry_event(payload: dict):
    params = pika.URLParameters(RABBIT_URL)
    conn = pika.BlockingConnection(params)
    ch = conn.channel()
    ch.exchange_declare(exchange='telemetry', exchange_type='topic', durable=True)
    ch.basic_publish(exchange='telemetry', routing_key='vehicle.telemetry', body=json.dumps(payload))
    conn.close()
