"""
Ponto de entrada corrigido que usa apenas módulos existentes
"""
import sys
import os
from PyQt5 import QtWidgets, QtCore

# Adiciona o diretório do projeto ao path para imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Configuração para High DPI displays
QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)
QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_UseHighDpiPixmaps, True)

# Import da janela principal corrigida
from gui.main_window import ScaleMonitorWindow

def main():
    """
    Função principal corrigida
    """
    app = QtWidgets.QApplication(sys.argv)
    
    # Configurações da aplicação
    app.setApplicationName("SMFM-OPI")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("TCC - Eng. Controle e Automação")
    
    # Estilo básico da aplicação
    app.setStyleSheet("""
        QMainWindow {
            background-color: #f5f5f5;
        }
        
        QGroupBox {
            font-weight: bold;
            border: 2px solid #cccccc;
            border-radius: 8px;
            margin-top: 1ex;
            padding-top: 10px;
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
        }
        
        QPushButton {
            padding: 8px 16px;
            border-radius: 4px;
            border: 1px solid #ccc;
            background-color: white;
        }
        
        QPushButton:hover {
            background-color: #e8e8e8;
        }
        
        QPushButton:pressed {
            background-color: #d8d8d8;
        }
        
        QLineEdit {
            padding: 4px 8px;
            border: 1px solid #ccc;
            border-radius: 4px;
        }
        
        QTextEdit, QPlainTextEdit {
            border: 1px solid #ccc;
            border-radius: 4px;
        }
        
        QRadioButton {
            spacing: 8px;
        }
        
        QLabel {
            color: #333;
        }
    """)
    
    try:
        # Cria e mostra a janela principal
        window = ScaleMonitorWindow()
        window.show()
        
        # Log inicial
        window._log_message("Aplicação iniciada com sucesso", "SUCCESS")
        
        # Executa a aplicação
        sys.exit(app.exec_())
        
    except ImportError as e:
        QtWidgets.QMessageBox.critical(
            None, "Erro de Importação", 
            f"Erro ao importar módulos necessários:\n{str(e)}\n\n"
            f"Verifique se todos os arquivos estão no local correto e "
            f"se as dependências estão instaladas."
        )
        sys.exit(1)
        
    except Exception as e:
        QtWidgets.QMessageBox.critical(
            None, "Erro Fatal", 
            f"Erro fatal ao iniciar a aplicação:\n{str(e)}"
        )
        sys.exit(1)

if __name__ == "__main__":
    main()