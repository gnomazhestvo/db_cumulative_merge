import argparse
import sys

from cumulative import add_columns_to_cumulative_report
from final_report import apply_rules, merge_reports
from io_excel import save_report

from config import (
    INPUT_DIR,
    OUTPUT_DIR,
    PROJECT_DIR,
    DB_REPORT_SHEET_NAME,
    DB_REPORT_HEADER_NO,
    CUMULATIVE_REPORT_SHEET_NAME,
    CUMULATIVE_REPORT_HEADER_NO,
    RESULT_COLUMNS,
)

from io_excel import load_excel


def parse_args():
    """Читает аргументы командной строки для открытия конкретного отчета."""
    parser = argparse.ArgumentParser(
        description='Объединение накопительной с БД.',
    )
    parser.add_argument(
        '--week',
        type=int,
        required=True,
        help='номер КН - например, 48',
    )
    return parser.parse_args()


def main():
    # Задаем пути исходя из номера недели:
    args = parse_args()

    # TODO: подумать как дойти до файла - название может меняться.
    db_report_path = (
        INPUT_DIR / f'График СМР КИПЭМ в конец ноября_{args.week}КН.xlsb'
    )
    cumulative_report_path = (
        INPUT_DIR / 'Накопительная ведомость кабель 06.12.2026.xlsb'
    )
    output_path = OUTPUT_DIR / f'Результат сверки_{args.week}.xlsx'

    if not db_report_path.exists():
        sys.exit(
            f'Нет отчета (графика) на {args.week}'
            f'КН: {db_report_path.relative_to(PROJECT_DIR)}'
        )
    if not cumulative_report_path.exists():
        sys.exit(
            f'Нет отчета подрядчика на {args.week}'
            f'КН: {cumulative_report_path.relative_to(PROJECT_DIR)}'
        )

    # Загружаем файлы:
    db_report = load_excel(
        db_report_path,
        sheet=DB_REPORT_SHEET_NAME,
        header=DB_REPORT_HEADER_NO,
    )
    cumulative_report = load_excel(
        cumulative_report_path,
        sheet=CUMULATIVE_REPORT_SHEET_NAME,
        header=CUMULATIVE_REPORT_HEADER_NO,
    )

    # Логика:
    cumulative_report = add_columns_to_cumulative_report(cumulative_report)
    merged_report = merge_reports(db_report, cumulative_report)
    merged_report = apply_rules(merged_report)
    result = merged_report[RESULT_COLUMNS].copy()

    # Summary:
    print(f'Количество строк в отчете БД: {len(db_report)}')
    print(f'Количество строк в накопительной: {len(cumulative_report)}')
    print(f'Количество строк в объединенном отчете: {len(merged_report)}')

    # Save:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    save_report(result, output_path)
    print(f'Сохранено: {output_path.relative_to(PROJECT_DIR)}')


if __name__ == '__main__':
    main()
