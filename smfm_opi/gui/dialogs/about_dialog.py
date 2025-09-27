from PyQt5 import QtWidgets, QtCore, QtGui

class AboutDialog(QtWidgets.QDialog):
    """Dialog 'Sobre' da aplicação"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Sobre")
        self.setModal(True)
        self.setFixedSize(400, 300)
        self._setup_ui()
    
    def _setup_ui(self):
        """Configura a interface do dialog"""
        layout = QtWidgets.QVBoxLayout(self)
        
        # Logo/Ícone (se houver)
        icon_label = QtWidgets.QLabel()
        icon_label.setAlignment(QtCore.Qt.AlignCenter)
        # icon_label.setPixmap(QtGui.QPixmap(":/icons/app_icon.png").scaled(64, 64))
        layout.addWidget(icon_label)
        
        # Título
        title_label = QtWidgets.QLabel("Sistema de Monitoramento de Fluidos")
        title_label.setAlignment(QtCore.Qt.AlignCenter)
        title_label.setFont(QtGui.QFont("Arial", 16, QtGui.QFont.Bold))
        layout.addWidget(title_label)
        
        # Subtítulo
        subtitle_label = QtWidgets.QLabel("Interface de Operação (OPI)")
        subtitle_label.setAlignment(QtCore.Qt.AlignCenter)
        subtitle_label.setFont(QtGui.QFont("Arial", 12))
        layout.addWidget(subtitle_label)
        
        # Informações
        info_text = """
        <p><b>Versão:</b> 1.0.0</p>
        <p><b>Desenvolvido por:</b> [Seu Nome]</p>
        <p><b>Curso:</b> Engenharia de Controle e Automação</p>
        <p><b>Instituição:</b> [Sua Universidade]</p>
        <br>
        <p>Sistema desenvolvido como Trabalho de Conclusão de Curso (TCC)
        para controle e monitoramento de balanças via MQTT.</p>
        """
        
        info_label = QtWidgets.QLabel(info_text)
        info_label.setAlignment(QtCore.Qt.AlignCenter)
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        layout.addStretch()
        
        # Botão OK
        ok_button = QtWidgets.QPushButton("OK")
        ok_button.clicked.connect(self.accept)
        ok_button.setDefault(True)
        
        button_layout = QtWidgets.QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(ok_button)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
