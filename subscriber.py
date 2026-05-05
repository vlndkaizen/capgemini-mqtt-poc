"""
Subscriber MQTT — Simulation d'un MES (Manufacturing Execution System)
Écoute les événements machine sur un topic MQTT et les affiche en temps réel.

Stage Capgemini Technology Services — POC architecture événementielle.
"""

import os
import json
import logging

import paho.mqtt.client as mqtt

BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", 1883))
TOPIC = os.getenv("MQTT_TOPIC", "factory/machine1/events")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("subscriber")


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        log.info("Connecté au broker MQTT %s:%s", BROKER, PORT)
        client.subscribe(TOPIC, qos=1)
        log.info("Abonné au topic : %s", TOPIC)
    else:
        log.error("Connexion échouée — code retour : %s", rc)


def on_message(client, userdata, msg):
    payload = msg.payload.decode("utf-8")
    try:
        data = json.loads(payload)
        log.info(
            "Reçu [%s] machine=%s event=%s temp=%s°C status=%s",
            msg.topic,
            data.get("machine_id"),
            data.get("event_id"),
            data.get("temperature_celsius"),
            data.get("status"),
        )
        if data.get("status") == "WARNING":
            log.warning("Alerte machine %s — événement %s", data["machine_id"], data["event_id"])
    except json.JSONDecodeError:
        log.info("Reçu [%s] : %s", msg.topic, payload)


def main():
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION1,
        client_id="mes-subscriber",
    )
    client.on_connect = on_connect
    client.on_message = on_message

    log.info("Connexion à %s:%s ...", BROKER, PORT)
    client.connect(BROKER, PORT, keepalive=60)

    try:
        log.info("En attente d'événements machine ... (Ctrl+C pour arrêter)")
        client.loop_forever()
    except KeyboardInterrupt:
        log.info("Arrêt demandé par l'utilisateur")
    finally:
        client.disconnect()
        log.info("Déconnexion propre")


if __name__ == "__main__":
    main()
