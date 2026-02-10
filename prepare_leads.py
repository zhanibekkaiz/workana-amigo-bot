import pandas as pd
import re
import os

# ================= КОНФИГУРАЦИЯ =================
# Твой реальный файл
INPUT_FILE = r"C:\Users\Jan\Desktop\IndiehackerZhan13\upwork_automation\28_jan_launch_process\Workana Freelancers\master_leads_enriched.csv"
# Файл, который мы создадим для CRM
OUTPUT_FILE = "leads_ready_for_crm.csv"

def clean_slug_name(text):
    """Превращает 'oscar-lima' -> 'Oscar Lima', убирает цифры"""
    if pd.isna(text) or str(text).lower() == 'nan':
        return ""
    text = str(text)
    # Если это похоже на slug (содержит дефисы и нет пробелов)
    if '-' in text and ' ' not in text:
        # Убираем цифры в конце (breno-2 -> breno)
        text = re.sub(r'-\d+$', '', text)
        return text.replace('-', ' ').title()
    return text

def clean_whatsapp(phone):
    """Чистит телефон и делает ссылку wa.me"""
    if pd.isna(phone) or str(phone).strip() == "":
        return None
    
    phone_str = str(phone).lower()
    
    # Если уже ссылка - возвращаем как есть
    if "wa.me" in phone_str:
        return phone_str
    
    # Оставляем только цифры
    digits = re.sub(r'\D', '', phone_str)
    
    # Фильтр мусора: если цифр меньше 7, это вряд ли номер
    if len(digits) < 7:
        return None
        
    return f"https://wa.me/{digits}"

def determine_best_channel(row):
    """Определяет приоритетный канал"""
    # 1. WhatsApp (Золото)
    if pd.notna(row.get('Clean_Whatsapp')): return 'WhatsApp'
    # 2. Email (Серебро)
    if pd.notna(row.get('email')) and '@' in str(row['email']): return 'Email'
    # 3. LinkedIn (Бронза)
    if pd.notna(row.get('Linkedin')) and len(str(row['Linkedin'])) > 5: return 'LinkedIn'
    # 4. Instagram (Запасной)
    if pd.notna(row.get('instagram')) and len(str(row['instagram'])) > 2: return 'Instagram'
    
    return None # Нет контактов

def main():
    print(f"📂 Загружаю файл: {INPUT_FILE} ...")
    
    if not os.path.exists(INPUT_FILE):
        print("❌ ФАЙЛ НЕ НАЙДЕН! Проверь путь.")
        return

    # 1. Читаем файл (пробуем разные разделители)
    try:
        df = pd.read_csv(INPUT_FILE)
        # Если загрузилось в 1 колонку, значит разделитель не запятая
        if len(df.columns) < 2:
            print("⚠️ Запятая не подошла, пробую точку с запятой (;)...")
            df = pd.read_csv(INPUT_FILE, sep=';')
    except:
        df = pd.read_csv(INPUT_FILE, sep=';')

    print(f"📊 Всего строк в базе: {len(df)}")

    # 2. Очистка Имен
    # Логика: Если есть 'full name', чистим его. Если нет - берем 'Name'
    print("🧹 Чистим имена...")
    if 'full name' in df.columns:
        df['Clean_Name'] = df.apply(
            lambda x: clean_slug_name(x['full name']) if pd.notna(x['full name']) and len(str(x['full name'])) > 2 else x['Name'], 
            axis=1
        )
    else:
        df['Clean_Name'] = df['Name']

    # 3. Очистка WhatsApp
    print("📱 Чистим телефоны...")
    if 'whatsapp' in df.columns:
        df['Clean_Whatsapp'] = df['whatsapp'].apply(clean_whatsapp)
    else:
        df['Clean_Whatsapp'] = None

    # 4. Приоритезация
    print("⭐ Расставляем приоритеты...")
    df['Best_Channel'] = df.apply(determine_best_channel, axis=1)

    # 5. Фильтрация (Оставляем только тех, у кого нашли контакты)
    df_crm = df.dropna(subset=['Best_Channel']).copy()
    
    # 6. Сортировка (WhatsApp -> Email -> LinkedIn)
    channel_rank = {'WhatsApp': 1, 'Email': 2, 'LinkedIn': 3, 'Instagram': 4}
    df_crm['Rank'] = df_crm['Best_Channel'].map(channel_rank)
    df_crm = df_crm.sort_values(by='Rank')

    # 7. Убираем лишние колонки (Unnamed и т.д.)
    cols = [c for c in df_crm.columns if 'Unnamed' not in c]
    df_crm = df_crm[cols]

    # 8. Сохраняем
    df_crm.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
    
    print("-" * 40)
    print(f"✅ ГОТОВО! Файл сохранен как: {OUTPUT_FILE}")
    print(f"🎯 Лидов готовых к атаке: {len(df_crm)}")
    print("-" * 40)
    print("Пример первых строк:")
    print(df_crm[['Clean_Name', 'Best_Channel', 'Clean_Whatsapp', 'email']].head(3))

if __name__ == "__main__":
    main()