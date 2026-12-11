import pandas as pd


def load_excel(path, sheet=0, header=0, skiprows=None):
    """Читает лист Excel, убирает пробелы по краям в названиях колонок."""
    df = pd.read_excel(
        path,
        sheet_name=sheet,
        header=header,
        skiprows=skiprows,
    )
    df.columns = df.columns.astype(str).str.strip()
    return df


def save_report(df, output_path):
    """Сохраняет датафрейм в Excel."""
    df.to_excel(output_path, index=False)
