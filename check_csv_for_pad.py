import os

# ПУТЬ К ФАЙЛУ (используем r'' чтобы Windows-пути не ломались)
file_path = r"C:\Users\Jan\Desktop\IndiehackerZhan13\upwork_automation\28_jan_launch_process\Workana Freelancers\master_leads.csv"

print(f"📂 Ищу файл здесь: {file_path}")

if not os.path.exists(file_path):
    print("\n❌ ОШИБКА: Файл не найден по этому пути!")
    print("Проверь, правильно ли названа папка или сам файл.")
    exit()

# Пробуем разные кодировки, одна из них точно сработает
encodings = ['utf-8', 'utf-8-sig', 'cp1251', 'latin1']
content = None

for enc in encodings:
    try:
        with open(file_path, 'r', encoding=enc) as f:
            line = f.readline().strip()
            if line:
                content = line
                print(f"✅ Файл успешно прочитан в кодировке: {enc}")
                break
    except:
        continue

if content:
    print("\n" + "="*50)
    print("👀 ПЕРВАЯ СТРОКА ТВОЕГО ФАЙЛА:")
    print("="*50)
    print(content)
    print("="*50)

    # Простой анализ
    if ";" in content:
        print("\n👉 ВЫВОД: Разделитель — ТОЧКА С ЗАПЯТОЙ (;)")
        print("В PAD ставь: Semicolon")
    elif "," in content:
        print("\n👉 ВЫВОД: Разделитель — ЗАПЯТАЯ (,)")
        print("В PAD ставь: Comma")
    else:
        print("\n⚠️ Явный разделитель не найден. Посмотри на строку выше и выбери нужный в PAD.")
else:
    print("❌ Не удалось прочитать содержимое файла. Возможно, он пустой или заблокирован Excel.")