from PyQt5 import QtWidgets, QtCore
from utils.config_manager import ConfigManager
from utils.validators import NumericValidator

class SettingsDialog(QtWidgets.QDialog):
    """Dialog de configurações da aplicação"""
    
    def __init__(self, config_manager, parent=None):
        super().__init__(parent)
        self.config_manager = config_manager
        self.setWindowTitle("Configurações")
        self.setModal(True)
        self.resize(400, 300)
        self._setup_ui()
        self._load_current_settings()
    
    def _setup_ui(self):
        """Configura a interface do dialog"""
        layout = QtWidgets.QVBoxLayout(self)
        
        # Tabs para diferentes categorias
        self.tab_widget = QtWidgets.QTabWidget()
        
        # Tab MQTT
        self._create_mqtt_tab()
        
        # Tab Plot
        self._create_plot_tab()
        
        # Tab Interface
        self._create_ui_tab()
        
        layout.addWidget(self.tab_widget)
        
        # Botões
        button_layout = QtWidgets.QHBoxLayout()
        
        self.ok_button = QtWidgets.QPushButton("OK")
        self.ok_button.clicked.connect(self.accept)
        
        self.cancel_button = QtWidgets.QPushButton("Cancelar")
        self.cancel_button.clicked.connect(self.reject)
        
        self.apply_button = QtWidgets.QPushButton("Aplicar")
        self.apply_button.clicked.connect(self._apply_settings)
        
        button_layout.addStretch()
        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)
        button_layout.addWidget(self.apply_button)
        
        layout.addLayout(button_layout)
    
    def _create_mqtt_tab(self):
        """Cria tab de configurações MQTT"""
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QFormLayout(tab)
        
        self.mqtt_broker_edit = QtWidgets.QLineEdit()
        self.mqtt_port_edit = QtWidgets.QLineEdit()
        self.mqtt_port_edit.setValidator(NumericValidator(1, 65535, 0))
        
        self.mqtt_client_id_edit = QtWidgets.QLineEdit()
        self.mqtt_keepalive_edit = QtWidgets.QLineEdit()
        self.mqtt_keepalive_edit.setValidator(NumericValidator(10, 3600, 0))
        
        layout.addRow("Broker:", self.mqtt_broker_edit)
        layout.addRow("Porta:", self.mqtt_port_edit)
        layout.addRow("Client ID:", self.mqtt_client_id_edit)
        layout.addRow("Keepalive (s):", self.mqtt_keepalive_edit)
        
        self.tab_widget.addTab(tab, "MQTT")
    
    def _create_plot_tab(self):
        """Cria tab de configurações de plot"""
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QFormLayout(tab)
        
        self.max_points_edit = QtWidgets.QLineEdit()
        self.max_points_edit.setValidator(NumericValidator(50, 1000, 0))
        
        self.update_interval_edit = QtWidgets.QLineEdit()
        self.update_interval_edit.setValidator(NumericValidator(50, 5000, 0))
        
        layout.addRow("Máx. pontos no gráfico:", self.max_points_edit)
        layout.addRow("Intervalo atualização (ms):", self.update_interval_edit)
        
        self.tab_widget.addTab(tab, "Gráficos")
    
    def _create_ui_tab(self):
        """Cria tab de configurações de interface"""
        tab = QtWidgets.QWidget()
        layout = QtWidgets.QFormLayout(tab)
        
        self.auto_scroll_checkbox = QtWidgets.QCheckBox()
        self.max_log_lines_edit = QtWidgets.QLineEdit()
        self.max_log_lines_edit.setValidator(NumericValidator(100, 10000, 0))
        
        layout.addRow("Auto-scroll no log:", self.auto_scroll_checkbox)
        layout.addRow("Máx. linhas no log:", self.max_log_lines_edit)
        
        self.tab_widget.addTab(tab, "Interface")
    
    def _load_current_settings(self):
        """Carrega configurações atuais nos campos"""
        # MQTT
        self.mqtt_broker_edit.setText(self.config_manager.get("mqtt.broker"))
        self.mqtt_port_edit.setText(str(self.config_manager.get("mqtt.port")))
        self.mqtt_client_id_edit.setText(self.config_manager.get("mqtt.client_id"))
        self.mqtt_keepalive_edit.setText(str(self.config_manager.get("mqtt.keepalive")))
        
        # Plot
        self.max_points_edit.setText(str(self.config_manager.get("plot.max_points")))
        self.update_interval_edit.setText(str(self.config_manager.get("plot.update_interval_ms")))
        
        # UI
        self.auto_scroll_checkbox.setChecked(self.config_manager.get("ui.auto_scroll_log"))
        self.max_log_lines_edit.setText(str(self.config_manager.get("ui.max_log_lines")))
    
    def _apply_settings(self):
        """Aplica as configurações"""
        try:
            # MQTT
            self.config_manager.set("mqtt.broker", self.mqtt_broker_edit.text())
            self.config_manager.set("mqtt.port", int(self.mqtt_port_edit.text()))
            self.config_manager.set("mqtt.client_id", self.mqtt_client_id_edit.text())
            self.config_manager.set("mqtt.keepalive", int(self.mqtt_keepalive_edit.text()))
            
            # Plot
            self.config_manager.set("plot.max_points", int(self.max_points_edit.text()))
            self.config_manager.set("plot.update_interval_ms", int(self.update_interval_edit.text()))
            
            # UI
            self.config_manager.set("ui.auto_scroll_log", self.auto_scroll_checkbox.isChecked())
            self.config_manager.set("ui.max_log_lines", int(self.max_log_lines_edit.text()))
            
            # Salva configurações
            if self.config_manager.save_config():
                QtWidgets.QMessageBox.information(self, "Sucesso", "Configurações salvas com sucesso!")
            else:
                QtWidgets.QMessageBox.warning(self, "Erro", "Erro ao salvar configurações!")
                
        except ValueError as e:
            QtWidgets.QMessageBox.warning(self, "Erro", f"Valor inválido: {e}")
    
    def accept(self):
        """Override do accept para aplicar configurações"""
        self._apply_settings()
        super().accept()

