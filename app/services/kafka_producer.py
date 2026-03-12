# services/kafka_producer.py
from confluent_kafka import Producer
import json

producer = Producer({'bootstrap.servers': 'localhost:9092'})  # Kafka broker address

def send_transaction(topic: str, transaction: dict):
    """Send transaction data to Kafka."""
    producer.produce(topic, json.dumps(transaction).encode('utf-8'))
    producer.flush()  # ensure message is sent