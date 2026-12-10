import pandas as pd


def is_termination_valid(value, is_installed):
    """
    Проверяет корректность value в ячейке с рассключениями.

    Принимает на вход значение в ячейке и проложен ли кабель.
    Возвращает False, если:
    а) ячейка пуста;
    б) ячейка содержит шляпу;
    в) ячейка содержит инфо по непроложенному патч-корду.
    В иных случаях возвращает True.
    """
    if pd.isna(value):
        return False

    formatted_value = str(value).strip().lower().replace('.', '')
    if formatted_value in ['подз', 'надз']:
        return False
    if formatted_value == 'патч-корд':
        return is_installed
    return True


def count_termination(row):
    """
    Считает количество расключений по двум столбцам.

    Возвращает 0, 1 или 2 в зависимости от значения в ячейке.
    """
    row_from = row['Мастер подкл. From']
    row_to = row['Мастер подкл. TO']
    is_installed = row['Факт СМР_1'] > 0

    result = (
        is_termination_valid(row_from, is_installed) +
        is_termination_valid(row_to, is_installed)
    )

    return result


def add_columns_to_cumulative_report(df):
    """
    Принимает накопительную ведомость по кабелю и добавляет расчетные столбцы.

    Столбцы:
    - Факт СМР_1;
    - Длина бухт;
    - Всего расключений.
    """
    df['Факт СМР_1'] = pd.to_numeric(df['Факт СМР'], errors='coerce')

    df['Длина бухт'] = (
        pd.to_numeric(df['Тек. Бухта From'], errors='coerce').fillna(0) +
        pd.to_numeric(df['Тек. Бухта To'], errors='coerce').fillna(0)
    )
    df.loc[df['Длина бухт'] < 0, 'Факт СМР_1'] = (
        df['Факт СМР_1'] + df['Длина бухт']
    )
    df.loc[df['Длина бухт'] < 0, 'Длина бухт'] = 1

    df['Всего расключений'] = df.apply(count_termination, axis=1)

    return df
