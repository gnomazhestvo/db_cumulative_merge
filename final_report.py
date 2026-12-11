from config import (
    CUMULATIVE_REPORT_KEY,
    CUMULATIVE_REPORT_ADDED_COLUMNS,
    DB_REPORT_COLUMNS,
    DB_REPORT_KEY,
    INSTALLATION_KQS,
    TERMINATION_KQS
)


def merge_reports(db_report, cumulative_report):
    """Объединяет отчет-БД заказчика и накопительную ведомость по кабелю."""
    cumulative_report_columns = (
        CUMULATIVE_REPORT_ADDED_COLUMNS + [CUMULATIVE_REPORT_KEY]
    )
    merged_report = db_report[DB_REPORT_COLUMNS].merge(
        cumulative_report[cumulative_report_columns],
        left_on=DB_REPORT_KEY,
        right_on=CUMULATIVE_REPORT_KEY,
        how='inner',
    )
    return merged_report


def apply_rules(merged_report):
    """Прогоняет строки по условиям."""
    actuals = merged_report['Факт СМР_1']
    hanks = merged_report['Длина бухт']
    terminations_count = merged_report['Всего расключений']

    # Задаем маски, по которым будут проводиться проверки:
    status_mask = merged_report['Статус на отч. дату'] != 0
    cable_mask = merged_report['Вид работ'].isin(INSTALLATION_KQS)
    termination_mask = merged_report['Вид работ'].isin(TERMINATION_KQS)

    # 1. Для кабеля. Если Факт СМР_1 > Статус на отч. дату то Статус
    # на отч. дату = Факт СМР_1:
    merged_report.loc[
        cable_mask & (actuals > merged_report['Статус на отч. дату']),
        'Статус на отч. дату'
    ] = actuals

    # 2. Для кабеля. Если Статус на отч. дату != 0 и Длина бухт == 0 то
    # Количество_корректировка = Статус на отч. дату:
    merged_report.loc[
        cable_mask & status_mask & (hanks == 0),
        'Количество_Корректировка'
    ] = merged_report['Статус на отч. дату']

    # 3. Для кабеля. Если Длина бухт != 0 то Количество_корректировка =
    # Статус на отч. дату + Длина бухт:
    merged_report.loc[
        cable_mask & status_mask & (hanks != 0),
        'Количество_Корректировка'
    ] = merged_report['Статус на отч. дату'] + hanks

    # 4. Для кабеля. Если Статус на отч. дату > Количество_Корректировка, то
    # Количество_Корректировка = Статус на отч. дату
    merged_report.loc[
        cable_mask & (merged_report['Статус на отч. дату'] >
                      merged_report['Количество_Корректировка']),
        'Количество_Корректировка'
    ] = merged_report['Статус на отч. дату']

    # 5. Для расключений. Если Всего расключений > Статус на отч. дату
    # то Статус на отч. дату = Всего расключений:
    merged_report.loc[
        termination_mask & (terminations_count >
                            merged_report['Статус на отч. дату']),
        'Статус на отч. дату'
    ] = terminations_count

    return merged_report
