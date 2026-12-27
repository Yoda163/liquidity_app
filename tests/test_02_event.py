from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import QColorDialog, QPushButton

from input_tab import InputTab


def fill_valid(tab):
    tab.current_assets.setText('1000')
    tab.cash.setText('100')
    tab.short_fin_investments.setText('50')
    tab.other_current_assets.setText('150')
    tab.short_term_liabilities.setText('400')
    tab.deferred_income.setText('50')
    tab.estimated_liabilities.setText('50')


def test_click_absolute_button_shows_result():
    tab = InputTab()
    fill_valid(tab)
    for button in tab.findChildren(QPushButton):
        if button.text() == 'Абсолютная ликвидность':
            button.click()
            break
    text = tab.absolute_result.text()
    assert '0.50' in text
    assert 'Соответствует нормативу' in text


def test_click_color_button_changes_color(monkeypatch):
    monkeypatch.setattr(
        QColorDialog, 'getColor', staticmethod(lambda *a, **k: QColor('#ff8800'))
    )
    tab = InputTab()
    tab.color_button.click()
    assert tab.color == '#ff8800'
    assert tab.color_label.text() == '#ff8800'


def test_cancelled_color_dialog_keeps_color(monkeypatch):
    monkeypatch.setattr(
        QColorDialog, 'getColor', staticmethod(lambda *a, **k: QColor())
    )
    tab = InputTab()
    old_color = tab.color
    tab.color_button.click()
    assert tab.color == old_color
