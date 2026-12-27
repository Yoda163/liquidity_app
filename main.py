import sys

from PyQt5.QtWidgets import QApplication, QLabel, QMainWindow, QTabWidget
from PyQt5.QtCore import Qt

from chart_tab import ChartTab
from input_tab import InputTab


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Определение ликвидности предприятия')
        self.resize(960, 760)

        self.tabs = QTabWidget()
        self.input_tab = InputTab()
        self.chart_tab = ChartTab()
        self.tabs.addTab(self.input_tab, 'Ввод данных')
        self.tabs.addTab(self.chart_tab, 'Диаграмма')
        self.setCentralWidget(self.tabs)

        self.input_tab.data_changed.connect(self.chart_tab.draw)
        self.chart_tab.record_selected.connect(self.setWindowTitle)
        self.tabs.currentChanged.connect(self._tab_changed)
        self.statusBar().showMessage('Данные сохраняются в базу данных harvest.db')
        self.name_label = QLabel('Разработчик: Севостьянов Роман Русланович')
        self.name_label.setAlignment(Qt.AlignCenter)
        self.statusBar().addPermanentWidget(self.name_label)
        self.chart_tab.draw()

    def _tab_changed(self, index):
        if self.tabs.widget(index) is self.chart_tab:
            self.chart_tab.draw()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
