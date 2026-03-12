# services/kafka_consumer.py
from confluent_kafka import Consumer
import json
from services.model_loader import fraud_model, scaler, iso_model, features, threshold

consumer = Consumer({
    'bootstrap.servers': 'localhost:9092',
    'group.id': 'fraud_detection_group',
    'auto.offset.reset': 'earliest'
})

consumer.subscribe(['transactions'])  # topic name

def consume_transactions():
    while True:
        msg = consumer.poll(1.0)  # wait 1 second
        if msg is None:
            continue
        if msg.error():
            print("Consumer error:", msg.error())
            continue
        transaction = json.loads(msg.value().decode('utf-8'))
        # Process transaction
        data = scaler.transform([transaction['features']])
        pred = fraud_model.predict(data)[0]
        prob = fraud_model.predict_proba(data)[0][1]
        iso_pred = iso_model.predict(data)[0]
        iso_pred = 1 if iso_pred == -1 else 0
        final_pred = int(pred or iso_pred)
        risk = "LOW" if prob < threshold*0.6 else "MEDIUM" if prob < threshold else "HIGH"
        print(f"Transaction {transaction['id']} -> {final_pred}, Risk: {risk}")