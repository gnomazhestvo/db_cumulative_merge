INPUT_DIR = ...
OUTPUT_DIR = ...

BD_REPORT_KEY = 'ТЭГ (ПНР)'
CUMULATIVE_REPORT_KEY = 'Тег кабеля'

BD_REPORT_COLUMNS = [
    'UniqueWorkCode v.34(2)',
    BD_REPORT_KEY,
    'Статус на отч. дату',
    'Вид работ',
    'Количество_Корректировка'
]
CUMULATIVE_REPORT_ADDED_COLUMNS = [
    'Факт СМР_1',
    'Длина бухт',
    'Всего расключений'
]
RESULT_COLUMNS = [
    'UniqueWorkCode v.34(2)',
    BD_REPORT_KEY,
    'Количество_Корректировка',
    'Статус на отч. дату'
]

INSTALLATION_KQS = ['KQ-48-01', 'KQ-49-01', 'KQ-48-02', 'KQ-49-02']
TERMINATION_KQS = ['KQ-48-04', 'KQ-49-04', 'KQ-48-05', 'KQ-49-05']

BD_REPORT_SHEET_NAME = 'БД_КИП'
BD_REPORT_HEADER_NO = 2

CUMULATIVE_REPORT_SHEET_NAME = 'кж'
CUMULATIVE_REPORT_HEADER_NO = 2