"""
Publisher MQTT — Simulation d'une machine industrielle
Envoie des événements (température, statut) vers un broker MQTT/ActiveMQ.

Stage Capgemini Technology Services — POC architecture événementielle.
"""

import os
import time
import json
import random
import logging
from datetime import datetime

import paho.mqtt.client as mqtt

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", 1883))
TOPIC = os.getenv("MQTT_TOPIC", "factory/machine1/events")
NB_MESSAGES = int(os.getenv("NB_MESSAGES", 5))
DELAY = float(os.getenv("DELAY", 1.0))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("publisher")


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        log.info("Connecté au broker MQTT %s:%s", BROKER, PORT)
    else:
        log.error("Connexion échouée — code retour : %s", rc)


def generer_evenement(numero):
    return {
        "machine_id": "machine1",
        "event_id": numero,
        "timestamp": datetime.now().isoformat(),
        "temperature_celsius": round(20 + random.uniform(-2, 5), 2),
        "status": random.choice(["RUNNING", "RUNNING", "RUNNING", "WARNING"]),
    }


def main():
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION1,
        client_id=f"publisher-{random.randint(1000, 9999)}",
    )
    client.on_connect = on_connect

    log.info("Connexion à %s:%s ...", BROKER, PORT)
    client.connect(BROKER, PORT, keepalive=60)
    client.loop_start()

    try:
        for i in range(1, NB_MESSAGES + 1):
            evenement = generer_evenement(i)
            payload = json.dumps(evenement)
            result = client.publish(TOPIC, payload, qos=1)

            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                log.info("Publié sur %s : %s", TOPIC, payload)
            else:
                log.error("Échec publication — code %s", result.rc)

            time.sleep(DELAY)
    finally:
        client.loop_stop()
        client.disconnect()
        log.info("Déconnexion propre")


if __name__ == "__main__":
    main()
