from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from database import CHART_TYPES, DEFAULT_COLOR, Record, session


class ChartTab(QWidget):
    record_selected = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._bars = []
        self._items = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)

        filters = QHBoxLayout()
        self.f_type = QComboBox()
        self.f_type.addItems(CHART_TYPES)
        self.f_year = QComboBox()
        self.f_year.addItem('Все')
        self.button = QPushButton('График')
        self.button.clicked.connect(self.draw)
        for widget in (
            QLabel('Тип графика:'),
            self.f_type,
            QLabel('Год:'),
            self.f_year,
            self.button,
        ):
            filters.addWidget(widget)
        filters.addStretch()
        layout.addLayout(filters)

        self.summary = QLabel('Записей: 0')
        layout.addWidget(self.summary)

        self.figure = Figure(figsize=(7, 4.5))
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)

        self.info = QLabel('Нажмите на столбец, чтобы увидеть значение в заголовке окна.')
        self.info.setWordWrap(True)
        layout.addWidget(self.info)

        self.canvas.mpl_connect('button_press_event', self.on_click)
        self.canvas.mpl_connect('motion_notify_event', self.on_move)
        self._reload_years()

    def _reload_years(self):
        selected = self.f_year.currentText()
        years = sorted({row.year for row in session.query(Record).all()})
        self.f_year.blockSignals(True)
        self.f_year.clear()
        self.f_year.addItem('Все')
        for year in years:
            self.f_year.addItem(str(year))
        index = self.f_year.findText(selected)
        self.f_year.setCurrentIndex(index if index >= 0 else 0)
        self.f_year.blockSignals(False)

    def _filtered_rows(self):
        query = session.query(Record)
        year = self.f_year.currentText()
        if year != 'Все':
            query = query.filter(Record.year == int(year))
        return query.order_by(Record.year, Record.id).all()

    def draw(self):
        self._reload_years()
        rows = self._filtered_rows()
        chart_type = self.f_type.currentText()
        self.figure.clear()
        self._bars = []
        self._items = []
        axes = self.figure.add_subplot(111)

        labels = []
        values = []
        colors = []
        for row in rows:
            color = row.chart_color or DEFAULT_COLOR
            if chart_type == CHART_TYPES[0]:
                labels.extend([f'{row.year}\nАбс.', f'{row.year}\nПром.', f'{row.year}\nТек.'])
                values.extend([row.absolute_ratio, row.quick_ratio, row.current_ratio])
                colors.extend([color, color, color])
                self._items.extend(
                    [
                        f'{row.year}: абсолютная ликвидность = {row.absolute_ratio:.2f}',
                        f'{row.year}: промежуточная ликвидность = {row.quick_ratio:.2f}',
                        f'{row.year}: текущая ликвидность = {row.current_ratio:.2f}',
                    ]
                )
            else:
                labels.extend([f'{row.year}\nАктивы', f'{row.year}\nОбязательства'])
                values.extend([row.current_assets, row.short_term_liabilities])
                colors.extend([color, color])
                self._items.extend(
                    [
                        f'{row.year}: оборотные активы = {row.current_assets:.2f}',
                        f'{row.year}: краткосрочные обязательства = {row.short_term_liabilities:.2f}',
                    ]
                )

        if not rows:
            axes.text(0.5, 0.5, 'Нет данных', ha='center', va='center', transform=axes.transAxes)
            axes.set_axis_off()
            self.summary.setText('Записей: 0')
            self.info.setText('Добавьте запись на вкладке «Ввод данных».')
        else:
            self._bars = axes.bar(
                range(len(values)), values, color=colors, edgecolor='white', zorder=3
            )
            axes.set_xticks(range(len(labels)))
            axes.set_xticklabels(labels, rotation=45, ha='right', fontsize=8)
            if chart_type == CHART_TYPES[0]:
                axes.set_title('Коэффициенты ликвидности')
                axes.set_ylabel('Значение коэффициента')
            else:
                axes.set_title('Активы и обязательства')
                axes.set_ylabel('Сумма')
            axes.grid(axis='y', alpha=0.3, zorder=0)
            axes.axhline(0, color='black', linewidth=0.8)
            axes.margins(y=0.12)
            for bar, value in zip(self._bars, values):
                axes.annotate(
                    f'{value:.2f}',
                    (bar.get_x() + bar.get_width() / 2, value),
                    ha='center',
                    va='bottom' if value >= 0 else 'top',
                    fontsize=8,
                    xytext=(0, 3 if value >= 0 else -3),
                    textcoords='offset points',
                )
            self.summary.setText(f'Записей: {len(rows)}   Тип графика: {chart_type}')
            self.info.setText('Нажмите на столбец, чтобы увидеть значение в заголовке окна.')

        self.figure.tight_layout()
        self.canvas.draw()

    def on_click(self, event):
        if event.inaxes is None or not self._bars:
            return
        for bar, text in zip(self._bars, self._items):
            if bar.contains(event)[0]:
                self.setWindowTitle(text)
                self.info.setText(text)
                self.record_selected.emit(text)
                break

    def on_move(self, event):
        over_bar = False
        if event.inaxes is not None and self._bars:
            over_bar = any(bar.contains(event)[0] for bar in self._bars)
        self.canvas.setCursor(Qt.PointingHandCursor if over_bar else Qt.ArrowCursor)
