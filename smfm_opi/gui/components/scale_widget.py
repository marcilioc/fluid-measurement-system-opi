from PyQt5 import QtWidgets, QtCore, QtGui
import pyqtgraph as pg

class ScaleWidget(QtWidgets.QGroupBox):
    """Widget individualizado para cada balança"""
    
    def __init__(self, scale_id, scale_name, parent=None):
        super().__init__(scale_name, parent)
        self.scale_id = scale_id
        self._setup_ui()
        
    def _setup_ui(self):
        layout = QtWidgets.QGridLayout()
        
        # Labels de peso e status
        self.weight_label_text = QtWidgets.QLabel("Peso Atual:")
        self.weight_value_label = QtWidgets.QLabel("0.000 kg")
        self.weight_value_label.setFont(QtGui.QFont("Arial", 16, QtGui.QFont.Bold))
        
        self.status_label_text = QtWidgets.QLabel("Status:")
        self.status_value_label = QtWidgets.QLabel("DESCONECTADA")
        self.status_value_label.setStyleSheet("color: blue; font-weight: bold;")
        
        # Plot widget
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setTitle(f"{self.title()} - Peso em Tempo Real")
        self.plot_widget.setLabel('left', 'Peso', units='kg')
        self.plot_widget.setLabel('bottom', 'Tempo (amostras)')
        self.plot_widget.setBackground('k')
        self.plot_widget.showGrid(x=True, y=True)
        
        # Layout
        layout.addWidget(self.weight_label_text, 0, 0)
        layout.addWidget(self.weight_value_label, 0, 1)
        layout.addWidget(self.status_label_text, 1, 0)
        layout.addWidget(self.status_value_label, 1, 1)
        layout.addWidget(self.plot_widget, 2, 0, 1, 2)
        
        self.setLayout(layout)
    
    def update_weight(self, weight):
        """Atualiza o display de peso"""
        self.weight_value_label.setText(f"{weight:.3f} kg")
    
    def update_status(self, status_code):
        """Atualiza o status da balança"""
        if self.scale_id == 1:
            status_map = {
                0: ("PARADA", "color: blue; font-weight: bold;"),
                1: ("SECANDO", "color: green; font-weight: bold;"),
                2: ("PURGA", "color: orange; font-weight: bold;"),
                3: ("REGENERANDO", "color: red; font-weight: bold;"),
                4: ("CONDICIONANDO", "color: orange; font-weight: bold;"),
                5: ("PARADA", "color: blue; font-weight: bold;"),
                6: ("PARADA", "color: blue; font-weight: bold;"),
                7: ("SECANDO", "color: green; font-weight: bold;"),
                8: ("SECANDO", "color: green; font-weight: bold;")
            }
        else:
            status_map = {
                0: ("PARADA", "color: blue; font-weight: bold;"),
                1: ("PARADA", "color: blue; font-weight: bold;"),
                2: ("PARADA", "color: blue; font-weight: bold;"),
                3: ("SECANDO", "color: green; font-weight: bold;"),
                4: ("SECANDO", "color: green; font-weight: bold;"),
                5: ("SECANDO", "color: green; font-weight: bold;"),
                6: ("PURGA", "color: orange; font-weight: bold;"),
                7: ("REGENERANDO", "color: red; font-weight: bold;"),
                8: ("CONDICIONANDO", "color: orange; font-weight: bold;")
            }
        
        status_text, style = status_map.get(status_code, ("Status Desconhecido", "color: grey; font-weight: bold;"))
        self.status_value_label.setText(status_text)
        self.status_value_label.setStyleSheet(style)
