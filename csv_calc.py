import pandas as pd

# Укажи путь к файлу
file_path = r"C:\Users\Jan\Desktop\IndiehackerZhan13\upwork_automation\28_jan_launch_process\Workana Freelancers\master_leads_enriched.csv"

try:
    # Читаем CSV файл. 
    # sep=None и engine='python' позволяют pandas автоматически определить разделитель (запятая, точка с запятой и т.д.)
    df = pd.read_csv(file_path, sep=None, engine='python')

    # Логика выбора колонки:
    # Мы проверяем, есть ли у колонки заголовок "S". 
    # Если нет (что часто бывает, если "S" — это просто буква столбца в Excel), 
    # то берем 19-й столбец по счету (индекс 18), так как Excel считает 'A' за 1, 'S' — это 19.
    
    target_column = None
    
    if 'S' in df.columns:
        target_column = df['S']
        print("Обнаружена колонка с заголовком 'S'. Считаем её.")
    else:
        # Проверяем, есть ли 19-я колонка (индекс 18)
        if len(df.columns) > 18:
            target_column = df.iloc[:, 18]
            print(f"Колонка с заголовком 'S' не найдена. Считаем 19-ю колонку по счету (индекс 18). Её название: '{df.columns[18]}'")
        else:
            print("В файле меньше 19 колонок. Проверьте файл.")
            exit()

    # Считаем количество заполненных строк.
    # notna() — убирает пустые значения (NaN)
    # astype(str).str.strip() != '' — убирает строки, которые пустые или содержат только пробелы
    filled_count = target_column.notna() & (target_column.astype(str).str.strip() != '')

    result = filled_count.sum()

    print("-" * 30)
    print(f"Всего строк в файле: {len(df)}")
    print(f"Заполнено строк в колонке S: {result}")

except FileNotFoundError:
    print("Файл не найден. Проверьте путь к файлу.")
except Exception as e:
    print(f"Произошла ошибка: {e}")