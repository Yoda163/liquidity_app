import math

from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import (
    QColorDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from database import DEFAULT_COLOR, Record, session

NORMS = {
    'absolute_ratio': (0.2, 0.5),
    'quick_ratio': (0.7, 1.0),
    'current_ratio': (1.5, 2.5),
}


def conclusion(value, low, high):
    norm = f'{low:g}–{high:g}'
    if low <= value <= high:
        return f'Соответствует нормативу ({norm})'
    if value < low:
        return f'Ниже норматива ({norm})'
    return f'Выше норматива ({norm})'


def calculate_liquidity(
    current_assets,
    cash,
    short_fin_investments,
    other_current_assets,
    short_term_liabilities,
    deferred_income,
    estimated_liabilities,
):
    net_liabilities = short_term_liabilities - deferred_income - estimated_liabilities
    if net_liabilities <= 0:
        return None
    return {
        'net_liabilities': net_liabilities,
        'absolute_ratio': (cash + short_fin_investments) / net_liabilities,
        'quick_ratio': (
            cash + short_fin_investments + other_current_assets
        ) / net_liabilities,
        'current_ratio': current_assets / net_liabilities,
    }


class InputTab(QWidget):
    data_changed = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.color = DEFAULT_COLOR

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(8)

        self.year = QSpinBox()
        self.year.setRange(2000, 2100)
        self.year.setValue(2025)
        self.current_assets = QLineEdit()
        self.cash = QLineEdit()
        self.short_fin_investments = QLineEdit()
        self.other_current_assets = QLineEdit()
        self.short_term_liabilities = QLineEdit()
        self.deferred_income = QLineEdit()
        self.estimated_liabilities = QLineEdit()

        form = QFormLayout()
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        form.setHorizontalSpacing(14)
        form.setVerticalSpacing(8)
        form.addRow('Год:', self.year)
        form.addRow('Оборотные активы (ОА):', self.current_assets)
        form.addRow('Денежные средства (ДС):', self.cash)
        form.addRow('Краткосрочные финансовые вложения (КФВ):', self.short_fin_investments)
        form.addRow('Прочие оборотные активы:', self.other_current_assets)
        form.addRow('Краткосрочные обязательства (КО):', self.short_term_liabilities)
        form.addRow('Доходы будущих периодов (ДБП):', self.deferred_income)
        form.addRow('Оценочные обязательства (ОО):', self.estimated_liabilities)
        layout.addLayout(form)

        color_row = QHBoxLayout()
        self.color_button = QPushButton('Выбрать цвет графика')
        self.color_button.clicked.connect(self.choose_color)
        self.color_label = QLabel(self.color)
        color_row.addWidget(self.color_button)
        color_row.addWidget(QLabel('Цвет столбцов:'))
        color_row.addWidget(self.color_label)
        color_row.addStretch()
        layout.addLayout(color_row)

        self.absolute_button = QPushButton('Абсолютная ликвидность')
        self.absolute_button.clicked.connect(self.calc_absolute)
        self.absolute_result = QLabel('—')
        self.quick_button = QPushButton('Промежуточная ликвидность')
        self.quick_button.clicked.connect(self.calc_quick)
        self.quick_result = QLabel('—')
        self.current_button = QPushButton('Текущая ликвидность')
        self.current_button.clicked.connect(self.calc_current)
        self.current_result = QLabel('—')
        self.save_button = QPushButton('Сохранить в БД')
        self.save_button.clicked.connect(self.save)

        for label in (self.absolute_result, self.quick_result, self.current_result):
            label.setWordWrap(True)
        for button, label in (
            (self.absolute_button, self.absolute_result),
            (self.quick_button, self.quick_result),
            (self.current_button, self.current_result),
        ):
            layout.addWidget(button)
            layout.addWidget(label)
        layout.addWidget(self.save_button)
        layout.addStretch()

    def choose_color(self):
        color = QColorDialog.getColor(QColor(self.color), self, 'Цвет столбцов диаграммы')
        if color.isValid():
            self.color = color.name()
            self.color_label.setText(self.color)

    def _calculate(self):
        fields = (
            self.current_assets,
            self.cash,
            self.short_fin_investments,
            self.other_current_assets,
            self.short_term_liabilities,
            self.deferred_income,
            self.estimated_liabilities,
        )
        try:
            values = [float(field.text().strip().replace(',', '.')) for field in fields]
        except ValueError:
            QMessageBox.warning(self, 'Ошибка', 'Введите числа во все поля.')
            return None
        if any(not math.isfinite(value) or value < 0 for value in values):
            QMessageBox.warning(
                self, 'Ошибка', 'Показатели должны быть неотрицательными числами.'
            )
            return None
        metrics = calculate_liquidity(*values)
        if metrics is None:
            QMessageBox.warning(
                self,
                'Ошибка',
                'Краткосрочные обязательства за вычетом ДБП и ОО должны быть больше нуля.',
            )
            return None
        return values, metrics

    def _show_metric(self, key, label):
        result = self._calculate()
        if result is None:
            return
        value = result[1][key]
        low, high = NORMS[key]
        label.setText(f'{value:.2f} — {conclusion(value, low, high)}')

    def calc_absolute(self):
        self._show_metric('absolute_ratio', self.absolute_result)

    def calc_quick(self):
        self._show_metric('quick_ratio', self.quick_result)

    def calc_current(self):
        self._show_metric('current_ratio', self.current_result)

    def save(self):
        result = self._calculate()
        if result is None:
            return
        values, metrics = result
        oa, ds, kfv, other, ko, dbp, oo = values
        record = Record(
            year=self.year.value(),
            current_assets=oa,
            cash=ds,
            short_fin_investments=kfv,
            other_current_assets=other,
            short_term_liabilities=ko,
            deferred_income=dbp,
            estimated_liabilities=oo,
            absolute_ratio=metrics['absolute_ratio'],
            quick_ratio=metrics['quick_ratio'],
            current_ratio=metrics['current_ratio'],
            chart_color=self.color,
        )
        session.add(record)
        try:
            session.commit()
        except Exception as error:
            session.rollback()
            QMessageBox.critical(self, 'Ошибка БД', f'Не удалось сохранить запись: {error}')
            return
        QMessageBox.information(self, 'Готово', 'Запись сохранена в базу данных.')
        for field in (
            self.current_assets,
            self.cash,
            self.short_fin_investments,
            self.other_current_assets,
            self.short_term_liabilities,
            self.deferred_income,
            self.estimated_liabilities,
        ):
            field.clear()
        for label in (self.absolute_result, self.quick_result, self.current_result):
            label.setText('—')
        self.data_changed.emit()
