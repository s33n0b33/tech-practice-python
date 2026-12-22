"""Данные варианта 05 и текстовая сводка для отчёта."""
from io import StringIO
from pathlib import Path

import pandas as pd

DATASET = Path(__file__).with_name("dataset.csv")
MEASURES = ("Import", "Export", "Production", "Consumption")
LABELS = {
    "Индекс записи": "Индекс записи",
    "Domain Code": "Код раздела",
    "Domain": "Раздел",
    "Area Code (M49)": "Код территории",
    "Area": "Территория",
    "Element Code": "Код показателя",
    "Item Code (CPC)": "Код товара",
    "Item": "Товар",
    "Year": "Год",
    "Unit": "Единица измерения",
    "Import": "Импорт",
    "Export": "Экспорт",
    "Production": "Производство",
    "Consumption": "Потребление",
}


def load_dataset(path=DATASET):
    frame = pd.read_csv(path, encoding="utf-8-sig", dtype="string")
    frame.columns = frame.columns.str.strip()
    frame = frame.rename(columns={"Unnamed: 0": "Индекс записи"})
    missing = (set(LABELS) - {"Индекс записи"}) - set(frame.columns)
    if missing:
        raise ValueError(f"В CSV нет обязательных столбцов: {', '.join(sorted(missing))}")
    for column in MEASURES:
        frame[column] = pd.to_numeric(frame[column], errors="raise")
    if "Индекс записи" in frame:
        frame["Индекс записи"] = pd.to_numeric(frame["Индекс записи"], errors="raise")
    return frame


df = load_dataset()
numeric_columns = tuple(column for column in df if column in MEASURES)
categorical_columns = tuple(column for column in df
                            if column not in numeric_columns and column != "Индекс записи")


def describe(frame):
    report = StringIO()
    print("Размер набора данных:", frame.shape, file=report)
    print("\nТипы столбцов:", file=report)
    frame.info(buf=report, show_counts=True)
    print("\nПустые ячейки:", file=report)
    print(frame.isna().sum().to_string(), file=report)
    print("\nСтолбец\tСреднее\tМедиана\tСтандартное отклонение", file=report)
    for column in numeric_columns:
        values = frame[column]
        print(f"{column}\t{values.mean():.2f}\t{values.median():.2f}\t{values.std():.2f}", file=report)
    print("\nЧастоты категорий:", file=report)
    for column in categorical_columns:
        print(f"\n{column}\n{frame[column].value_counts(dropna=True).to_string()}", file=report)
    return report.getvalue()


if __name__ == "__main__":
    text = describe(df)
    print(text, end="")
    DATASET.with_name("report.txt").write_text(text, encoding="utf-8")
