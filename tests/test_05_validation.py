from PyQt5.QtWidgets import QMessageBox

from input_tab import InputTab, calculate_liquidity


def fill_valid(tab):
    tab.current_assets.setText('1000')
    tab.cash.setText('100')
    tab.short_fin_investments.setText('50')
    tab.other_current_assets.setText('150')
    tab.short_term_liabilities.setText('400')
    tab.deferred_income.setText('50')
    tab.estimated_liabilities.setText('50')


def test_text_instead_of_number_shows_warning(monkeypatch):
    warnings = []
    monkeypatch.setattr(
        QMessageBox, 'warning', lambda *args, **kwargs: warnings.append(args)
    )
    tab = InputTab()
    fill_valid(tab)
    tab.cash.setText('abc')
    tab.calc_absolute()
    assert len(warnings) == 1
    assert tab.absolute_result.text() == '—'


def test_negative_value_shows_warning(monkeypatch):
    warnings = []
    monkeypatch.setattr(
        QMessageBox, 'warning', lambda *args, **kwargs: warnings.append(args)
    )
    tab = InputTab()
    fill_valid(tab)
    tab.current_assets.setText('-10')
    tab.calc_current()
    assert len(warnings) == 1
    assert tab.current_result.text() == '—'


def test_zero_denominator_shows_warning(monkeypatch):
    warnings = []
    monkeypatch.setattr(
        QMessageBox, 'warning', lambda *args, **kwargs: warnings.append(args)
    )
    tab = InputTab()
    fill_valid(tab)
    tab.short_term_liabilities.setText('100')
    tab.calc_quick()
    assert len(warnings) == 1
    assert tab.quick_result.text() == '—'


def test_non_finite_numbers_rejected(monkeypatch):
    warnings = []
    monkeypatch.setattr(
        QMessageBox, 'warning', lambda *args, **kwargs: warnings.append(args)
    )
    tab = InputTab()
    fill_valid(tab)
    tab.cash.setText('nan')
    tab.calc_absolute()
    assert len(warnings) == 1
    assert calculate_liquidity(1000, 100, 50, 150, 400, 50, 50) is not None
