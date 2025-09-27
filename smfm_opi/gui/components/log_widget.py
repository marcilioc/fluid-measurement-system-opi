from PyQt5 import QtWidgets, QtCore, QtGui

class LogWidget(QtWidgets.QGroupBox):
    """Widget dedicado para logs"""
    
    def __init__(self, parent=None):
        super().__init__("Logs da Balança", parent)
        self.max_lines = 1000  # Limite de linhas
        self._setup_ui()
        
    def _setup_ui(self):
        layout = QtWidgets.QVBoxLayout()
        
        # Controles do log
        controls_layout = QtWidgets.QHBoxLayout()
        
        self.clear_button = QtWidgets.QPushButton("Limpar Log")
        self.clear_button.clicked.connect(self.clear_log)
        
        self.save_button = QtWidgets.QPushButton("Salvar Log")
        self.save_button.clicked.connect(self.save_log)
        
        self.auto_scroll_checkbox = QtWidgets.QCheckBox("Auto-scroll")
        self.auto_scroll_checkbox.setChecked(True)
        
        controls_layout.addWidget(self.clear_button)
        controls_layout.addWidget(self.save_button)
        controls_layout.addStretch()
        controls_layout.addWidget(self.auto_scroll_checkbox)
        
        # Área de texto - usando QPlainTextEdit para melhor performance com logs
        self.log_text_edit = QtWidgets.QPlainTextEdit()
        self.log_text_edit.setReadOnly(True)
        self.log_text_edit.setFont(QtGui.QFont("Courier", 10))
        self.log_text_edit.setMaximumBlockCount(self.max_lines)  # Limita o número de linhas
        
        layout.addLayout(controls_layout)
        layout.addWidget(self.log_text_edit)
        self.setLayout(layout)
    
    def add_log_message(self, message, level="INFO"):
        """Adiciona mensagem ao log com timestamp"""
        timestamp = QtCore.QDateTime.currentDateTime().toString('HH:mm:ss')
        formatted_message = f"[{timestamp}] [{level}] {message}"
        
        # Para QPlainTextEdit, usamos appendPlainText para texto simples
        # ou appendHtml para texto formatado
        if level == "ERROR":
            color = "red"
        elif level == "WARNING":
            color = "orange"
        elif level == "SUCCESS":
            color = "green"
        else:
            color = "black"
        
        # Usando HTML para colorir o texto
        colored_message = f'<span style="color: {color};">{formatted_message}</span>'
        self.log_text_edit.appendHtml(colored_message)
        
        # Auto-scroll se habilitado
        if self.auto_scroll_checkbox.isChecked():
            scrollbar = self.log_text_edit.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())
    
    def clear_log(self):
        """Limpa o log"""
        self.log_text_edit.clear()
        self.add_log_message("Log limpo pelo usuário")
    
    def save_log(self):
        """Salva o log em arquivo"""
        filename, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, "Salvar Log", f"log_{QtCore.QDateTime.currentDateTime().toString('yyyyMMdd_HHmmss')}.txt",
            "Text Files (*.txt);;All Files (*)"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.log_text_edit.toPlainText())
                self.add_log_message(f"Log salvo em: {filename}", "SUCCESS")
            except Exception as e:
                self.add_log_message(f"Erro ao salvar log: {e}", "ERROR")
