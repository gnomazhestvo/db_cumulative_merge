from pathlib import Path

# Пути.
PROJECT_DIR = Path(__file__).parent
DATA_DIR = PROJECT_DIR / 'data'

INPUT_DIR = DATA_DIR / 'input'
OUTPUT_DIR = DATA_DIR / 'output'


DB_REPORT_KEY = 'ТЭГ (ПНР)'
CUMULATIVE_REPORT_KEY = 'Тег кабеля'

DB_REPORT_COLUMNS = [
    'UniqueWorkCode v.34(2)',
    DB_REPORT_KEY,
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
    DB_REPORT_KEY,
    'Количество_Корректировка',
    'Статус на отч. дату'
]

INSTALLATION_KQS = ['KQ-48-01', 'KQ-49-01', 'KQ-48-02', 'KQ-49-02']
TERMINATION_KQS = ['KQ-48-04', 'KQ-49-04', 'KQ-48-05', 'KQ-49-05']

DB_REPORT_SHEET_NAME = 'БД_КИП'
DB_REPORT_HEADER_NO = 2

CUMULATIVE_REPORT_SHEET_NAME = 'кж'
CUMULATIVE_REPORT_HEADER_NO = 2
