"""
MQTT Worker corrigido para compatibilidade
"""
import paho.mqtt.client as mqtt
from PyQt5 import QtCore

class MqttWorker(QtCore.QObject):
    """
    Worker object para operações MQTT em thread separada.
    Versão corrigida para compatibilidade.
    """
    # Sinais a serem emitidos
    message_received = QtCore.pyqtSignal(str, str)  # topic, payload
    connection_status = QtCore.pyqtSignal(str)      # status message
    log_message = QtCore.pyqtSignal(str)            # log message

    def __init__(self, broker, port, client_id, keepalive_interval, topics_to_subscribe=None):
        super().__init__()
        self._broker = broker
        self._port = port
        self._client_id = client_id
        self._keepalive = keepalive_interval
        self._topics_to_subscribe = topics_to_subscribe if topics_to_subscribe is not None else []
        self._client = None
        self._running = True

    def start_mqtt(self):
        """Inicializa e conecta o cliente MQTT"""
        self.log_message.emit(f"Tentando conectar ao broker MQTT em {self._broker}:{self._port}...")
        
        try:
            # Inicializa o cliente MQTT
            # Tenta usar a versão mais nova da API, se falhar usa a versão antiga
            try:
                # Para paho-mqtt >= 2.0
                self._client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=self._client_id)
                self._client.on_connect = self._on_connect_v2
                self._client.on_message = self._on_message_v2
                self._client.on_disconnect = self._on_disconnect_v2
                self.log_message.emit("Usando paho-mqtt API v2")
            except (AttributeError, TypeError):
                # Para paho-mqtt < 2.0
                self._client = mqtt.Client(client_id=self._client_id)
                self._client.on_connect = self._on_connect_v1
                self._client.on_message = self._on_message_v1
                self._client.on_disconnect = self._on_disconnect_v1
                self.log_message.emit("Usando paho-mqtt API v1")
            
            # Conecta ao broker
            self._client.connect(self._broker, self._port, self._keepalive)
            
            # Inicia o loop de rede em modo não bloqueante
            self._client.loop_start()
            
            self.connection_status.emit("Conectando...")
            
        except Exception as e:
            self.connection_status.emit("Erro de Conexão")
            self.log_message.emit(f"Erro de conexão MQTT: {e}")
            self.stop_mqtt()

    def stop_mqtt(self):
        """Para o cliente MQTT e desconecta graciosamente"""
        self.log_message.emit("Parando cliente MQTT...")
        self._running = False
        
        if self._client:
            self._client.loop_stop()
            self._client.disconnect()
            self.log_message.emit("Cliente MQTT desconectado.")
            self.connection_status.emit("Desconectado")

    # Callbacks para API v2 (paho-mqtt >= 2.0)
    def _on_connect_v2(self, client, userdata, connect_flags, reason_code, properties):
        """Callback de conexão para API v2"""
        if reason_code == 0:
            self.log_message.emit("Conectado com sucesso ao broker MQTT.")
            self.connection_status.emit("Conectado")
            
            # Inscreve-se nos tópicos predefinidos após conexão bem-sucedida
            for topic in self._topics_to_subscribe:
                client.subscribe(topic)
                self.log_message.emit(f"Inscrito no tópico: {topic}")
        else:
            self.log_message.emit(f"Falha na conexão, código de retorno {reason_code}")
            self.connection_status.emit(f"Falha na Conexão ({reason_code})")

    def _on_message_v2(self, client, userdata, msg):
        """Callback de mensagem para API v2"""
        payload = msg.payload.decode('utf-8')
        self.message_received.emit(msg.topic, payload)

    def _on_disconnect_v2(self, client, userdata, reason_code, properties):
        """Callback de desconexão para API v2"""
        self.log_message.emit(f"MQTT desconectado com código {reason_code}. Reconectando...")
        self.connection_status.emit("Reconectando...")

    # Callbacks para API v1 (paho-mqtt < 2.0)
    def _on_connect_v1(self, client, userdata, flags, rc):
        """Callback de conexão para API v1"""
        if rc == 0:
            self.log_message.emit("Conectado com sucesso ao broker MQTT.")
            self.connection_status.emit("Conectado")
            
            # Inscreve-se nos tópicos predefinidos após conexão bem-sucedida
            for topic in self._topics_to_subscribe:
                client.subscribe(topic)
                self.log_message.emit(f"Inscrito no tópico: {topic}")
        else:
            self.log_message.emit(f"Falha na conexão, código de retorno {rc}")
            self.connection_status.emit(f"Falha na Conexão ({rc})")

    def _on_message_v1(self, client, userdata, msg):
        """Callback de mensagem para API v1"""
        payload = msg.payload.decode('utf-8')
        self.message_received.emit(msg.topic, payload)

    def _on_disconnect_v1(self, client, userdata, rc):
        """Callback de desconexão para API v1"""
        self.log_message.emit(f"MQTT desconectado com código {rc}. Reconectando...")
        self.connection_status.emit("Reconectando...")

    def publish_message(self, topic, payload):
        """Publica uma mensagem em um tópico MQTT"""
        if self._client and self._client.is_connected():
            try:
                result = self._client.publish(topic, payload)
                if result.rc == mqtt.MQTT_ERR_SUCCESS:
                    # Log opcional: descomente se quiser ver todas as publicações
                    # self.log_message.emit(f"Publicado em {topic}: {payload}")
                    pass
                else:
                    self.log_message.emit(f"Erro ao publicar em {topic}: código {result.rc}")
            except Exception as e:
                self.log_message.emit(f"Erro ao publicar em {topic}: {e}")
        else:
            self.log_message.emit(f"Não é possível publicar, cliente MQTT não conectado.")

    def subscribe_to_topic(self, topic):
        """Inscreve-se em um novo tópico"""
        if self._client and self._client.is_connected():
            self._client.subscribe(topic)
            if topic not in self._topics_to_subscribe:
                self._topics_to_subscribe.append(topic)
            self.log_message.emit(f"Inscrito no tópico: {topic}")
        else:
            self.log_message.emit(f"Não é possível se inscrever, cliente MQTT não conectado.")

    def unsubscribe_from_topic(self, topic):
        """Cancela inscrição de um tópico"""
        if self._client and self._client.is_connected():
            self._client.unsubscribe(topic)
            if topic in self._topics_to_subscribe:
                self._topics_to_subscribe.remove(topic)
            self.log_message.emit(f"Cancelada inscrição do tópico: {topic}")
        else:
            self.log_message.emit(f"Não é possível cancelar inscrição, cliente MQTT não conectado.")
