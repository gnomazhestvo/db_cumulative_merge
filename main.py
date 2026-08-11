from google.colab import files
import pandas as pd

# Установка pyxlsb для чтения xlsb в текущей сессии (только для Google Colab).
!pip install pyxlsb

# ==============================================================================
# Константы.

BD_REPORT_KEY = 'ТЭГ (ПНР)'
CUMULATIVE_REPORT_KEY = 'Тег кабеля'

BD_REPORT_COLUMNS = [
    'UniqueWorkCode v.34',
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
    'UniqueWorkCode v.34',
    BD_REPORT_KEY,
    'Количество_Корректировка',
    'Статус на отч. дату'
]

INSTALLATION_KQS = ['KQ-48-01', 'KQ-49-01', 'KQ-48-02', 'KQ-49-02']
TERMINATION_KQS = ['KQ-48-04', 'KQ-49-04', 'KQ-48-05', 'KQ-49-05']

BD_REPORT_SHEET_NAME = 'БД_КИП'
BD_REPORT_HEADER_NO = 2

CUMULATIVE_REPORT_SHEET_NAME = 'Кабель'
CUMULATIVE_REPORT_HEADER_NO = 2



# ==============================================================================
# Работа с отчетом подрядчика - накопительная кабель.

class CumulativeReportTransformer:
    """Работа с отчетом подрядчика - 'накопительная кабель'."""

    def __init__(self):
        """Инициализация атрибутов."""
        self.df_cumulative_report_result = None

    def load_report(self):
        """Загрузка отчета в среду GoogleColab."""
        print('Ожидание файла "накопительная_кабель"')
        uploaded = files.upload()

        if not uploaded:
            raise ValueError('Файл не загружен.')

        file_name = list(uploaded.keys())[0]
        allowed_extensions = ('.xlsx', '.xlsb')
        if not file_name.lower().endswith(allowed_extensions):
            raise ValueError('Загруженный файл не является отчетом в формате .xlsx / .xlsb')
        
        try:
            sheet_names = pd.ExcelFile(file_name).sheet_names
            if not CUMULATIVE_REPORT_SHEET_NAME in sheet_names:
                raise ValueError(f'Лист {CUMULATIVE_REPORT_SHEET_NAME} не найден в документе.')
        except Exception as e:
            raise ValueError('Не удалось прочитать файл.')

        self.df_cumulative_report_result = pd.read_excel(
            file_name,
            sheet_name=CUMULATIVE_REPORT_SHEET_NAME,
            header=CUMULATIVE_REPORT_HEADER_NO
        )
        return self

    def _is_termination_valid(self, value_in_cell, actual_installed_length):
        """
        Вспомогательная функция проверки. Возвращает False, если:
        а) ячейка пуста;
        б) ячейка содержит шляпу;
        в) ячейка содержит инфо по непроложенному патч-корду.
        В иных случаях возвращает True. Далее инфо передается для счета подключений.
        """
        if pd.isna(value_in_cell):
            return False

        formatted_value_in_cell = str(value_in_cell).strip().lower().replace('.','')
        if formatted_value_in_cell in ['подз', 'надз']:
            return False
        if formatted_value_in_cell == 'патч-корд':
            return actual_installed_length > 0
        return True

    def _count_termination(self, row):
        """
        Считает количество расключений по двум столбцам.
        Возвращает 1 или 2 в зависимости от значения в ячейке.
        """
        row_from = row['Мастер подкл. From ']
        row_to = row['Мастер подкл. TO']
        row_installed_length = row['Факт СМР']

        return self._is_termination_valid(row_from, row_installed_length) + self._is_termination_valid(row_to, row_installed_length)

    def add_needed_rows(self):
        """
        Добавляет результирующие столбцы в отчет:
        - Факт СМР_1;
        - Длина бухт;
        - Количество подключений.
        """
        df = self.df_cumulative_report_result

        df['Факт СМР_1'] = df['Факт СМР']

        df['Длина бухт'] = df['Тек. Бухта From'] + df['Тек. Бухта To']
        df.loc[df['Длина бухт'] < 0, 'Факт СМР_1'] = df['Факт СМР'] + df['Длина бухт']
        df.loc[df['Длина бухт'] < 0, 'Длина бухт'] = 1

        df['Всего расключений'] = df.apply(self._count_termination, axis=1)

        return self

    def get_cumulative_result(self):
        """Возвращает результат работы."""
        return self.df_cumulative_report_result


# ==============================================================================
# Работа с отчетом заказчика - БД.

class FinalReportTransformer:
    """Работа с отчетом заказчика - БД."""

    def __init__(self):
        """Инициализация атрибутов."""
        self.df_cumulative_report_result = None  # Обработанный отчет подрядчика.
        self.df_bd_report = None  # Отчет заказчика.
        self.df_merged_report = None  # Объединенный отчет подрядчика и заказчика.
        self.df_result = None  # Результат.

    def load_report(self):
        """Загрузка БД в среду GoogleColab."""
        print('Ожидание отчета заказчика "БД".')
        uploaded = files.upload()
        if not uploaded:
            raise ValueError('Файл не загружен.')

        file_name = list(uploaded.keys())[0]
        allowed_extensions = ('.xlsx', '.xlsb')
        if not file_name.lower().endswith(allowed_extensions):
            raise ValueError('Загруженный файл не является отчетом в формате .xlsx / .xlsb')

        try:
            sheet_names = pd.ExcelFile(file_name).sheet_names
            if not BD_REPORT_SHEET_NAME in sheet_names:
                raise ValueError(f'Лист {BD_REPORT_SHEET_NAME} не найден в документе.')
        except Exception as e:
            raise ValueError('Не удалось прочитать файл.')

        self.df_bd_report = pd.read_excel(
            file_name,
            sheet_name=BD_REPORT_SHEET_NAME,
            header=BD_REPORT_HEADER_NO
        )
        return self

    def set_cumulative_result(self, df_cumulative):
        """Принимает результат работы класса-преобразователя накопительного отчета."""
        self.df_cumulative_report_result = df_cumulative
        return self

    def merge_cumulative_result_and_report(self, left_key=BD_REPORT_KEY, right_key=CUMULATIVE_REPORT_KEY):
        """Объединяет отчет-БД заказчика и результат работы класса-преобразователя накопительного отчета."""
        columns_from_cumulative_report = CUMULATIVE_REPORT_ADDED_COLUMNS + [right_key]
        self.df_merged_result = self.df_bd_report[BD_REPORT_COLUMNS].merge(
            self.df_cumulative_report_result[columns_from_cumulative_report],
            left_on = left_key,
            right_on = right_key,
            how = 'inner'
          )
        return self

    def _apply_masks(self):
        """Задает маски, по которым будет работать класс."""
        status_mask = self.df_merged_result['Статус на отч. дату'] != 0
        cable_mask = self.df_merged_result['Вид работ'].isin(INSTALLATION_KQS)
        termination_mask = self.df_merged_result['Вид работ'].isin(TERMINATION_KQS)
        return status_mask, cable_mask, termination_mask


    def apply_rules(self):
        """Прогоняет строки по условиям."""
        status_mask, cable_mask, termination_mask = self._apply_masks()

        # 1. Для кабеля. Если Факт СМР_1 > Статус на отч. дату то Статус на отч. дату = Факт СМР_1:
        self.df_merged_result.loc[
            cable_mask & (self.df_merged_result['Факт СМР_1'] > self.df_merged_result['Статус на отч. дату']),
            'Статус на отч. дату'
        ] = self.df_merged_result['Факт СМР_1']

        # 2. Для кабеля. Если Статус на отч. дату != 0 и Длина бухт == 0 то Количество_корректировка = Статус на отч. дату:
        self.df_merged_result.loc[
            cable_mask & status_mask & (self.df_merged_result['Длина бухт'] == 0),
            'Количество_Корректировка'
        ] = self.df_merged_result['Статус на отч. дату']

        # 3. Для кабеля. Если Длина бухт != 0 то Количество_корректировка = Статус на отч. дату + Длина бухт:
        self.df_merged_result.loc[
            cable_mask & status_mask & (self.df_merged_result['Длина бухт'] != 0),
            'Количество_Корректировка'
        ] = self.df_merged_result['Статус на отч. дату'] + self.df_merged_result['Длина бухт']

        # 4. Для кабеля. Если Статус на отч. дату > Количество_Корректировка, то Количество_Корректировка = Статус на отч. дату
        self.df_merged_result.loc[
            self.df_merged_result['Статус на отч. дату'] > self.df_merged_result['Количество_Корректировка'],
            'Количество_Корректировка'
        ] = self.df_merged_result['Статус на отч. дату']

        # 5. Для расключений. Если Всего расключений > Статус на отч. дату то Статус на отч. дату = Всего расключений:
        self.df_merged_result.loc[
            termination_mask & (self.df_merged_result['Всего расключений'] > self.df_merged_result['Статус на отч. дату']),
            'Статус на отч. дату'
        ] = self.df_merged_result['Всего расключений']

        return self

    def get_result(self):
        """Возвращает результат работы."""
        self.df_result = self.df_merged_result[RESULT_COLUMNS].copy()
        return self

    def download_final_result(self, output_path='результат_сверки.xlsx'):
        """Сохраняет финальный файл."""
        if self.df_result is None:
            self.get_result()
        self.df_result.to_excel(output_path, index=False)
        files.download(output_path)
        print('Завершено.')
        return self


# ==============================================================================
# main

def main():
    cum_transformer = CumulativeReportTransformer()
    rep_transformer = FinalReportTransformer()

    # Загрузка файлов.
    cum_transformer.load_report()
    rep_transformer.load_report()

    # Обработка cumulative_report.
    cum_transformer.add_needed_rows()
    df_cum_result = cum_transformer.get_cumulative_result()

    # Передаем результат работы класса cumulative и обрабатываем отчет.
    rep_transformer.set_cumulative_result(df_cum_result)
    rep_transformer.merge_cumulative_result_and_report()
    rep_transformer.apply_rules()
    rep_transformer.download_final_result()

if __name__ == '__main__':
    main()
