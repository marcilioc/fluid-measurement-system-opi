"""
Versão corrigida da janela principal que usa apenas os módulos já existentes
"""
import json
from collections import deque
from PyQt5 import QtWidgets, QtCore, QtGui
import pyqtgraph as pg
from gui.components.scale_widget import ScaleWidget
from gui.components.log_widget import LogWidget
from utils.data_manager import DataManager

# Imports dos módulos existentes
from mqtt.mqtt_worker import MqttWorker
from utils.constants import (
    MQTT_BROKER, MQTT_PORT, MQTT_CLIENT_ID, MQTT_KEEPALIVE_INTERVAL,
    TOPIC_WEIGHT_01, TOPIC_WEIGHT_02, TOPIC_STATUS, TOPIC_LOG,
    COMMAND_TOPIC_01_PREFIX, COMMAND_TOPIC_02_PREFIX, START_COMMAND,
    MAX_PLOT_POINTS, PLOT_UPDATE_INTERVAL_MS
)

database = DataManager('test2.db')
database.create_table()

class ScaleMonitorWindow(QtWidgets.QMainWindow):
    """
    Janela principal melhorada usando apenas módulos existentes
    """
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema de Monitoramento de Fluidos por Massa")
        self.setGeometry(100, 100, 1200, 900)
        
        # Widget central
        self.central_widget = QtWidgets.QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QtWidgets.QVBoxLayout(self.central_widget)
        
        # Configuração MQTT
        self._mqtt_subscription_topics = [
            TOPIC_WEIGHT_01, TOPIC_WEIGHT_02, 
            TOPIC_STATUS, TOPIC_LOG
        ]
        
        # Setup
        self._setup_menu_bar()
        self._setup_mqtt()
        self._setup_ui_components()
        self._setup_connections()
        self._setup_plot_timer()
        
        # Estado da operação
        self._operation_active = False
        
    def _setup_menu_bar(self):
        """Configura a barra de menu"""
        menubar = self.menuBar()
        
        # Menu Arquivo
        file_menu = menubar.addMenu('&Arquivo')
        
        export_action = QtWidgets.QAction('&Exportar Dados...', self)
        export_action.setShortcut('Ctrl+E')
        export_action.triggered.connect(self._export_data)
        file_menu.addAction(export_action)
        
        file_menu.addSeparator()
        
        exit_action = QtWidgets.QAction('&Sair', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Menu Visualizar
        view_menu = menubar.addMenu('&Visualizar')
        
        clear_plots_action = QtWidgets.QAction('&Limpar Gráficos', self)
        clear_plots_action.setShortcut('Ctrl+L')
        clear_plots_action.triggered.connect(self._clear_plots)
        view_menu.addAction(clear_plots_action)
        
        # Menu Ferramentas
        tools_menu = menubar.addMenu('&Ferramentas')
        
        reconnect_action = QtWidgets.QAction('&Reconectar MQTT', self)
        reconnect_action.setShortcut('F5')
        reconnect_action.triggered.connect(self._reconnect_mqtt)
        tools_menu.addAction(reconnect_action)
    
    def _setup_mqtt(self):
        """Configuração do MQTT"""
        self.mqtt_thread = QtCore.QThread()
        self.mqtt_worker = MqttWorker(
            MQTT_BROKER, MQTT_PORT, MQTT_CLIENT_ID, 
            MQTT_KEEPALIVE_INTERVAL, self._mqtt_subscription_topics
        )
        self.mqtt_worker.moveToThread(self.mqtt_thread)
        
        # Conexões de sinais MQTT
        self.mqtt_thread.started.connect(self.mqtt_worker.start_mqtt)
        self.mqtt_worker.message_received.connect(self.process_mqtt_message)
        self.mqtt_worker.connection_status.connect(self.update_mqtt_status)
        self.mqtt_worker.log_message.connect(self._log_message)
        
        # Inicia thread MQTT
        self.mqtt_thread.start()
    
    def _setup_ui_components(self):
        """Configuração dos componentes da UI"""
        # Status MQTT
        self._create_mqtt_status_frame()
        
        # Widgets das balanças
        self.scale_widget_01 = ScaleWidget(1, "Balança 01")
        self.scale_widget_02 = ScaleWidget(2, "Balança 02")
        
        # Layout horizontal para as balanças
        scales_layout = QtWidgets.QHBoxLayout()
        scales_layout.addWidget(self.scale_widget_01)
        scales_layout.addWidget(self.scale_widget_02)
        self.main_layout.addLayout(scales_layout)
        
        # Painel de controle (versão simplificada)
        self._create_control_panel()
        
        # Widget de log
        self.log_widget = LogWidget()
        self.main_layout.addWidget(self.log_widget)
        
        # Dados para plotting
        self.time_data_01 = deque(maxlen=MAX_PLOT_POINTS)
        self.weight_data_01 = deque(maxlen=MAX_PLOT_POINTS)
        self.time_data_02 = deque(maxlen=MAX_PLOT_POINTS)
        self.weight_data_02 = deque(maxlen=MAX_PLOT_POINTS)
        self.current_time_idx = 0
        
        # Configuração dos plots
        self.plot_curve_01 = self.scale_widget_01.plot_widget.plot(pen=pg.mkPen(color='y', width=2))
        self.plot_curve_02 = self.scale_widget_02.plot_widget.plot(pen=pg.mkPen(color='c', width=2))
    
    def _create_mqtt_status_frame(self):
        """Cria o frame de status MQTT"""
        self.mqtt_status_frame = QtWidgets.QGroupBox("Status MQTT")
        layout = QtWidgets.QHBoxLayout()
        
        self.mqtt_connection_label = QtWidgets.QLabel("MQTT: Desconectado")
        self.mqtt_connection_label.setStyleSheet("color: blue; font-weight: bold;")
        
        # Indicador visual
        self.mqtt_status_indicator = QtWidgets.QLabel("●")
        self.mqtt_status_indicator.setStyleSheet("color: red; font-size: 16px;")
        
        layout.addWidget(self.mqtt_status_indicator)
        layout.addWidget(self.mqtt_connection_label)
        layout.addStretch()
        
        self.mqtt_status_frame.setLayout(layout)
        self.main_layout.addWidget(self.mqtt_status_frame)
    
    def _create_control_panel(self):
        """Cria painel de controle simplificado"""
        self.control_frame = QtWidgets.QGroupBox("Controle e Calibração")
        layout = QtWidgets.QGridLayout()
        
        # Seleção de balança
        layout.addWidget(QtWidgets.QLabel("Selecionar Balança:"), 0, 0)
        
        self.selected_scale_group = QtWidgets.QButtonGroup(self)
        self.radio_button_scale1 = QtWidgets.QRadioButton("Balança 01")
        self.radio_button_scale2 = QtWidgets.QRadioButton("Balança 02")
        self.selected_scale_group.addButton(self.radio_button_scale1, 1)
        self.selected_scale_group.addButton(self.radio_button_scale2, 2)
        self.radio_button_scale1.setChecked(True)
        
        layout.addWidget(self.radio_button_scale1, 0, 1)
        layout.addWidget(self.radio_button_scale2, 0, 2)
        
        # Botão de operação
        self.operation_button = QtWidgets.QPushButton("Iniciar Operação")
        self.operation_button.setStyleSheet("background-color: lightgreen;")
        self.operation_button.clicked.connect(self._toggle_operation)
        layout.addWidget(self.operation_button, 1, 0, 1, 3)
        
        # Botões de calibração
        tare_button = QtWidgets.QPushButton("Tarar Balança")
        tare_button.clicked.connect(self.send_tare_command)
        layout.addWidget(tare_button, 2, 0, 1, 3)
        
        # Campos de entrada
        layout.addWidget(QtWidgets.QLabel("Valor:"), 3, 0) 
        self.ref_weight_entry = QtWidgets.QLineEdit()
        self.ref_weight_entry.setPlaceholderText("e.g., 95000")
        layout.addWidget(self.ref_weight_entry, 3, 1)
        
        ref_button = QtWidgets.QPushButton("Ajustar fator de calibração")
        ref_button.clicked.connect(self.send_adjust_calibration_factor)
        layout.addWidget(ref_button, 3, 2)
        
        self.control_frame.setLayout(layout)
        self.main_layout.addWidget(self.control_frame)
    
    def _setup_connections(self):
        """Configuração das conexões de sinais - placeholder"""
        pass
    
    def _setup_plot_timer(self):
        """Configuração do timer para atualização dos plots"""
        self.plot_timer = QtCore.QTimer(self)
        self.plot_timer.setInterval(PLOT_UPDATE_INTERVAL_MS)
        self.plot_timer.timeout.connect(self.update_plots)
        self.plot_timer.start()
    
    # === SLOTS E HANDLERS ===
    
    @QtCore.pyqtSlot(str)
    def update_mqtt_status(self, status_message):
        """Atualiza o status da conexão MQTT"""
        self.mqtt_connection_label.setText(f"MQTT: {status_message}")
        
        if status_message == "Conectado":
            self.mqtt_connection_label.setStyleSheet("color: green; font-weight: bold;")
            self.mqtt_status_indicator.setStyleSheet("color: green; font-size: 16px;")
        elif "Falha" in status_message or "Reconectando" in status_message:
            self.mqtt_connection_label.setStyleSheet("color: orange; font-weight: bold;")
            self.mqtt_status_indicator.setStyleSheet("color: orange; font-size: 16px;")
        else:
            self.mqtt_connection_label.setStyleSheet("color: blue; font-weight: bold;")
            self.mqtt_status_indicator.setStyleSheet("color: red; font-size: 16px;")
    
    @QtCore.pyqtSlot(str, str)
    def process_mqtt_message(self, topic, payload):
        """Processa mensagens MQTT recebidas"""
        try:
            if topic in [TOPIC_WEIGHT_01, TOPIC_WEIGHT_02]:
                self.current_time_idx += 1
            
            if topic == TOPIC_WEIGHT_01:
                weight = float(payload)
                database.insert_data('scale_01', QtCore.QDateTime.currentDateTime().toString(QtCore.Qt.ISODate), weight)
                self.scale_widget_01.update_weight(weight)
                self.time_data_01.append(self.current_time_idx)
                self.weight_data_01.append(weight)
                
            elif topic == TOPIC_WEIGHT_02:
                weight = float(payload)
                database.insert_data('scale_02', QtCore.QDateTime.currentDateTime().toString(QtCore.Qt.ISODate), weight)
                self.scale_widget_02.update_weight(weight)
                self.time_data_02.append(self.current_time_idx)
                self.weight_data_02.append(weight)
                
            elif topic == TOPIC_STATUS:
                status = int(payload)
                self.scale_widget_01.update_status(status)
                self.scale_widget_02.update_status(status)

            elif topic == TOPIC_LOG:
                self._log_message(f"ESP32: {payload}")
                
            else:
                self._log_message(f"Tópico desconhecido: {topic} = {payload}", "WARNING")
                
        except ValueError as e:
            self._log_message(f"Erro ao processar payload de {topic}: '{payload}' - {e}", "ERROR")
        except Exception as e:
            self._log_message(f"Erro desconhecido ao processar MQTT: {e}", "ERROR")
    
    @QtCore.pyqtSlot()
    def update_plots(self):
        """Atualiza os gráficos"""
        self.plot_curve_01.setData(list(self.time_data_01), list(self.weight_data_01))
        self.plot_curve_02.setData(list(self.time_data_02), list(self.weight_data_02))
    
    def _log_message(self, message, level="INFO"):
        """Adiciona mensagem ao log"""
        self.log_widget.add_log_message(message, level)
    
    # === HANDLERS DE CONTROLE ===
    
    @QtCore.pyqtSlot()
    def _toggle_operation(self):
        """Toggle do estado de operação"""
        self._operation_active = not self._operation_active
        
        payload_value = 1 if self._operation_active else 0
        button_text = "Parar Operação" if self._operation_active else "Iniciar Operação"
        message_text = "Iniciar Operação" if self._operation_active else "Parar Operação"
        button_color = "lightcoral" if self._operation_active else "lightgreen"
        
        self.operation_button.setText(button_text)
        self.operation_button.setStyleSheet(f"background-color: {button_color};")
        
        self.mqtt_worker.publish_message(START_COMMAND, str(payload_value))
        self._log_message(f"Comando de Operação: '{message_text}' ({payload_value}) enviado")
    
    def get_command_topic_prefix(self):
        """Retorna o prefixo do tópico de comando baseado na balança selecionada"""
        selected_id = self.selected_scale_group.checkedId()
        if selected_id == 1:
            return COMMAND_TOPIC_01_PREFIX
        elif selected_id == 2:
            return COMMAND_TOPIC_02_PREFIX
        return ""
    
    def send_command(self, command_suffix, payload=""):
        """Método genérico para enviar comando via MQTT"""
        topic_prefix = self.get_command_topic_prefix()
        if not topic_prefix:
            return
        
        command_topic = topic_prefix + command_suffix
        self.mqtt_worker.publish_message(command_topic, payload)
        self._log_message(f"Comando '{command_suffix}' enviado para Balança {self.selected_scale_group.checkedId()}")
    
    @QtCore.pyqtSlot()
    def send_tare_command(self):
        """Envia comando de tara"""
        selected_id = self.selected_scale_group.checkedId()
        if selected_id == 1:
            self.send_command("/tare_s1", "1")
        elif selected_id == 2:
            self.send_command("/tare_s2", "1")
    
    @QtCore.pyqtSlot()
    def send_adjust_calibration_factor(self):
        """Envia comando de ajuste com referência"""
        selected_id = self.selected_scale_group.checkedId()
        try:
            ref_weight = float(self.ref_weight_entry.text())
            payload = str(ref_weight)
            if selected_id == 1:
             self.send_command("/set_factor_s1", payload)
            elif selected_id == 2:
             self.send_command("/set_factor_s2", payload)
        except ValueError:
            QtWidgets.QMessageBox.warning(self, "Erro", "Digite um valor válido para o fator de calibração.")
        except Exception as e:
            self._log_message(f"Erro ao preparar ajuste de referência: {e}", "ERROR")
    
    # === HANDLERS DE MENU ===
    
    def _export_data(self):
        """Exporta dados para arquivo"""
        filename, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, "Exportar Dados", 
            f"dados_smfm_{QtCore.QDateTime.currentDateTime().toString('yyyyMMdd_HHmmss')}.csv",
            "CSV Files (*.csv);;JSON Files (*.json);;All Files (*)"
        )
        
        if filename:
            try:
                if filename.endswith('.json'):
                    self._export_to_json(filename)
                else:
                    self._export_to_csv(filename)
                    
                self._log_message(f"Dados exportados para: {filename}", "SUCCESS")
                QtWidgets.QMessageBox.information(self, "Sucesso", f"Dados exportados para:\n{filename}")
                
            except Exception as e:
                self._log_message(f"Erro ao exportar dados: {e}", "ERROR")
                QtWidgets.QMessageBox.critical(self, "Erro", f"Erro ao exportar dados:\n{e}")
    
    def _export_to_csv(self, filename):
        """Exporta dados para CSV"""
        import csv
        from datetime import datetime
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Cabeçalho
            writer.writerow(['Timestamp', 'Scale_ID', 'Sample_Index', 'Weight_kg'])
            
            # Dados da balança 01
            time_data_01 = list(self.time_data_01)
            weight_data_01 = list(self.weight_data_01)
            
            for i, (time_idx, weight) in enumerate(zip(time_data_01, weight_data_01)):
                timestamp = datetime.now().isoformat()
                writer.writerow([timestamp, 'scale_01', time_idx, weight])
            
            # Dados da balança 02
            time_data_02 = list(self.time_data_02)
            weight_data_02 = list(self.weight_data_02)
            
            for i, (time_idx, weight) in enumerate(zip(time_data_02, weight_data_02)):
                timestamp = datetime.now().isoformat()
                writer.writerow([timestamp, 'scale_02', time_idx, weight])
    
    def _export_to_json(self, filename):
        """Exporta dados para JSON"""
        data = {
            "export_info": {
                "timestamp": QtCore.QDateTime.currentDateTime().toString(QtCore.Qt.ISODate),
                "version": "1.0.0"
            },
            "scale_01": {
                "time_data": list(self.time_data_01),
                "weight_data": list(self.weight_data_01)
            },
            "scale_02": {
                "time_data": list(self.time_data_02),
                "weight_data": list(self.weight_data_02)
            }
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _clear_plots(self):
        """Limpa os gráficos"""
        reply = QtWidgets.QMessageBox.question(
            self, "Confirmar", "Deseja realmente limpar todos os gráficos?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
        )
        
        if reply == QtWidgets.QMessageBox.Yes:
            self.time_data_01.clear()
            self.weight_data_01.clear()
            self.time_data_02.clear()
            self.weight_data_02.clear()
            self.current_time_idx = 0
            
            self.plot_curve_01.setData([], [])
            self.plot_curve_02.setData([], [])
            
            self._log_message("Gráficos limpos pelo usuário")

    def _reconnect_mqtt(self):
        """Força reconexão MQTT"""
        self._log_message("Forçando reconexão MQTT...")
        self.mqtt_worker.stop_mqtt()
        QtCore.QTimer.singleShot(1000, self.mqtt_worker.start_mqtt)
    
    # === EVENTOS DE JANELA ===
    
    def closeEvent(self, event):
        """Manipula o fechamento da janela"""
        self._log_message("Fechando aplicação...")
        self.mqtt_worker.stop_mqtt()
        self.mqtt_thread.quit()
        self.mqtt_thread.wait()
        super().closeEvent(event)
