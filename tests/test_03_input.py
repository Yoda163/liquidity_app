import pytest
from PyQt5.QtWidgets import QMessageBox

import database
from input_tab import InputTab


def fill_valid(tab):
    tab.year.setValue(2024)
    tab.current_assets.setText('1000')
    tab.cash.setText('100')
    tab.short_fin_investments.setText('50')
    tab.other_current_assets.setText('150')
    tab.short_term_liabilities.setText('400')
    tab.deferred_income.setText('50')
    tab.estimated_liabilities.setText('50')


def test_save_writes_record(monkeypatch):
    monkeypatch.setattr(QMessageBox, 'information', lambda *a, **kw: None)
    tab = InputTab()
    fill_valid(tab)
    tab.color = '#123456'
    tab.color_label.setText(tab.color)
    tab.save()

    records = database.session.query(database.Record).all()
    assert len(records) == 1
    record = records[0]
    assert record.year == 2024
    assert record.current_assets == 1000
    assert record.cash == 100
    assert record.short_fin_investments == 50
    assert record.other_current_assets == 150
    assert record.short_term_liabilities == 400
    assert record.deferred_income == 50
    assert record.estimated_liabilities == 50
    assert record.absolute_ratio == pytest.approx(0.5)
    assert record.quick_ratio == pytest.approx(1.0)
    assert record.current_ratio == pytest.approx(1000 / 300)
    assert record.chart_color == '#123456'


def test_save_clears_numeric_fields(monkeypatch):
    monkeypatch.setattr(QMessageBox, 'information', lambda *a, **kw: None)
    tab = InputTab()
    fill_valid(tab)
    tab.save()
    assert tab.current_assets.text() == ''
    assert tab.cash.text() == ''
    assert tab.short_fin_investments.text() == ''
    assert tab.other_current_assets.text() == ''
    assert tab.short_term_liabilities.text() == ''
    assert tab.deferred_income.text() == ''
    assert tab.estimated_liabilities.text() == ''
    assert tab.absolute_result.text() == '—'
    assert tab.year.value() == 2024
    assert tab.color == '#4a90d9'


def test_save_does_not_write_invalid_data(monkeypatch):
    warnings = []
    monkeypatch.setattr(
        QMessageBox, 'warning', lambda *args, **kwargs: warnings.append(args)
    )
    tab = InputTab()
    fill_valid(tab)
    tab.cash.setText('abc')
    tab.save()
    assert len(warnings) == 1
    assert database.session.query(database.Record).count() == 0
