from input_tab import InputTab


def fill_valid(tab):
    tab.current_assets.setText('1000')
    tab.cash.setText('100')
    tab.short_fin_investments.setText('50')
    tab.other_current_assets.setText('150')
    tab.short_term_liabilities.setText('400')
    tab.deferred_income.setText('50')
    tab.estimated_liabilities.setText('50')


def test_absolute_result_label():
    tab = InputTab()
    fill_valid(tab)
    tab.calc_absolute()
    text = tab.absolute_result.text()
    assert '0.50' in text
    assert 'Соответствует нормативу' in text


def test_quick_result_label():
    tab = InputTab()
    fill_valid(tab)
    tab.calc_quick()
    text = tab.quick_result.text()
    assert '1.00' in text
    assert 'Соответствует нормативу' in text


def test_current_result_above_norm():
    tab = InputTab()
    fill_valid(tab)
    tab.calc_current()
    text = tab.current_result.text()
    assert '3.33' in text
    assert 'Выше норматива' in text


def test_below_norm_message():
    tab = InputTab()
    fill_valid(tab)
    tab.cash.setText('20')
    tab.short_fin_investments.setText('10')
    tab.calc_absolute()
    text = tab.absolute_result.text()
    assert '0.10' in text
    assert 'Ниже норматива' in text


def test_decimal_comma_is_accepted():
    tab = InputTab()
    fill_valid(tab)
    tab.cash.setText('100,5')
    tab.calc_absolute()
    assert '0.50' in tab.absolute_result.text()
