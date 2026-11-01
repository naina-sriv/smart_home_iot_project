"""Message transport. InMemoryBus is used for simulation/tests; MqttBus wraps
paho-mqtt for a real broker (e.g. HiveMQ). Both expose publish()/subscribe()."""
import os


def topic_matches(filt, topic):
    f, t = filt.split("/"), topic.split("/")
    for i, part in enumerate(f):
        if part == "#":
            return True
        if i >= len(t) or (part != "+" and part != t[i]):
            return False
    return len(f) == len(t)


class InMemoryBus:
    def __init__(self):
        self._subs = []

    def subscribe(self, topic_filter, callback):
        self._subs.append((topic_filter, callback))

    def publish(self, topic, payload):
        for flt, cb in self._subs:
            if topic_matches(flt, topic):
                cb(topic, payload)


class MqttBus:
    """Thin paho-mqtt wrapper. Credentials come from environment variables."""

    def __init__(self, host=None, port=None):
        import paho.mqtt.client as mqtt  # imported lazily: optional dependency
        self.host = host or os.getenv("MQTT_HOST", "broker.hivemq.com")
        self.port = int(port or os.getenv("MQTT_PORT", "1883"))
        try:
            self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        except AttributeError:            # paho-mqtt < 2.0
            self.client = mqtt.Client()
        user, pwd = os.getenv("MQTT_USER"), os.getenv("MQTT_PASS")
        if user:
            self.client.username_pw_set(user, pwd)
        self._subs = []
        self.client.on_message = self._on_message

    def _on_message(self, _c, _u, msg):
        for flt, cb in self._subs:
            if topic_matches(flt, msg.topic):
                cb(msg.topic, msg.payload.decode())

    def connect(self):
        self.client.connect(self.host, self.port, keepalive=60)
        self.client.loop_start()

    def subscribe(self, topic_filter, callback):
        self._subs.append((topic_filter, callback))
        self.client.subscribe(topic_filter)

    def publish(self, topic, payload):
        self.client.publish(topic, payload, qos=1)
