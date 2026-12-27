from types import SimpleNamespace

import pytest
from matplotlib.colors import to_hex
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QMessageBox

import database
from chart_tab import ChartTab
from input_tab import InputTab, calculate_liquidity
from main import MainWindow


def add_record(session, year=2024, color='#ff0000', **changes):
    values = {
        'current_assets': 1000.0,
        'cash': 100.0,
        'short_fin_investments': 50.0,
        'other_current_assets': 150.0,
        'short_term_liabilities': 400.0,
        'deferred_income': 50.0,
        'estimated_liabilities': 50.0,
    }
    values.update(changes)
    metrics = calculate_liquidity(**values)
    record = database.Record(
        year=year,
        chart_color=color,
        absolute_ratio=metrics['absolute_ratio'],
        quick_ratio=metrics['quick_ratio'],
        current_ratio=metrics['current_ratio'],
        **values,
    )
    session.add(record)
    session.commit()
    return record


def test_reload_years_returns_unique_sorted_values(clean_db):
    add_record(clean_db, year=2024)
    add_record(clean_db, year=2022)
    add_record(clean_db, year=2024)
    tab = ChartTab()
    years = [tab.f_year.itemText(i) for i in range(tab.f_year.count())]
    assert years == ['Все', '2022', '2024']


def test_draw_coefficients_creates_three_bars(clean_db):
    add_record(clean_db, year=2024, color='#ff0000')
    tab = ChartTab()
    tab.draw()
    assert len(tab._bars) == 3
    heights = [bar.get_height() for bar in tab._bars]
    assert heights == pytest.approx([0.5, 1.0, 1000 / 300])
    assert all(to_hex(bar.get_facecolor()) == '#ff0000' for bar in tab._bars)
    assert tab.f_type.currentText() == 'Коэффициенты'


def test_draw_assets_and_liabilities_creates_two_bars(clean_db):
    add_record(clean_db, year=2024)
    tab = ChartTab()
    tab.f_type.setCurrentText('Активы vs обязательства')
    tab.draw()
    assert len(tab._bars) == 2
    assert [bar.get_height() for bar in tab._bars] == [1000.0, 400.0]
    assert 'оборотные активы' in tab._items[0]
    assert 'краткосрочные обязательства' in tab._items[1]


def test_year_filter_uses_selected_year(clean_db):
    add_record(clean_db, year=2024, color='#ff0000')
    add_record(clean_db, year=2022, color='#00aa00')
    tab = ChartTab()
    tab.f_year.setCurrentText('2022')
    tab.draw()
    assert tab.f_year.currentText() == '2022'
    assert len(tab._bars) == 3
    assert all(to_hex(bar.get_facecolor()) == '#00aa00' for bar in tab._bars)
    assert all(text.startswith('2022:') for text in tab._items)


def test_draw_without_data_shows_empty_state(clean_db):
    tab = ChartTab()
    tab.draw()
    assert tab._bars == []
    assert tab.summary.text() == 'Записей: 0'


def test_hover_and_click_events(clean_db):
    add_record(clean_db, year=2024, color='#ff0000')
    tab = ChartTab()
    tab.show()
    tab.draw()
    tab.canvas.draw()
    axes = tab.figure.axes[0]
    bar = tab._bars[0]
    x = bar.get_x() + bar.get_width() / 2
    y = bar.get_height() / 2
    px, py = axes.transData.transform((x, y))
    event = SimpleNamespace(inaxes=axes, x=px, y=py, xdata=x, ydata=y)
    tab.on_move(event)
    assert tab.canvas.cursor().shape() == Qt.PointingHandCursor
    tab.on_click(event)
    assert 'абсолютная ликвидность' in tab.windowTitle()
    assert '0.50' in tab.windowTitle()
    tab.close()


def test_main_window_has_two_tabs(clean_db):
    window = MainWindow()
    try:
        titles = [window.tabs.tabText(i) for i in range(window.tabs.count())]
        assert titles == ['Ввод данных', 'Диаграмма']
    finally:
        window.close()


def test_saved_record_updates_chart(clean_db, monkeypatch):
    monkeypatch.setattr(QMessageBox, 'information', lambda *a, **kw: None)
    window = MainWindow()
    try:
        tab = window.input_tab
        tab.year.setValue(2025)
        tab.current_assets.setText('1000')
        tab.cash.setText('100')
        tab.short_fin_investments.setText('50')
        tab.other_current_assets.setText('150')
        tab.short_term_liabilities.setText('400')
        tab.deferred_income.setText('50')
        tab.estimated_liabilities.setText('50')
        tab.save()
        assert window.chart_tab.f_year.findText('2025') >= 0
        assert len(window.chart_tab._bars) == 3
        assert window.chart_tab.summary.text().startswith('Записей: 1')
    finally:
        window.close()
