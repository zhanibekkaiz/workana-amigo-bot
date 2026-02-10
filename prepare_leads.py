import pandas as pd
import re
import os

# ================= КОНФИГУРАЦИЯ =================
INPUT_FILE = r"C:\Users\Jan\Desktop\IndiehackerZhan13\upwork_automation\28_jan_launch_process\Workana Freelancers\master_leads_enriched.csv"
OUTPUT_FILE = "leads_ready_for_crm.csv"

def clean_slug_name(text):
    if pd.isna(text) or str(text).lower() == 'nan': return ""
    text = str(text)
    if '-' in text and ' ' not in text:
        text = re.sub(r'-\d+$', '', text)
        return text.replace('-', ' ').title()
    return text

def clean_whatsapp(phone):
    if pd.isna(phone) or str(phone).strip() == "": return None
    phone_str = str(phone).lower()
    if "wa.me" in phone_str: return phone_str
    digits = re.sub(r'\D', '', phone_str)
    if len(digits) < 7: return None
    return f"https://wa.me/{digits}"

def determine_best_channel(row):
    # Приоритет для CRM отображения
    if pd.notna(row.get('Clean_Whatsapp')): return 'WhatsApp'
    if pd.notna(row.get('email')) and '@' in str(row['email']): return 'Email'
    if pd.notna(row.get('Linkedin')): return 'LinkedIn'
    return 'Other'

def main():
    print(f"📂 Читаю мастер-базу...")
    df_master = pd.read_csv(INPUT_FILE, sep=None, engine='python')
    
    # 1. Загружаем существующие лиды, чтобы не дублировать
    if os.path.exists(OUTPUT_FILE):
        df_existing = pd.read_csv(OUTPUT_FILE)
        existing_urls = set(df_existing['URL'].tolist())
        print(f"⏳ В CRM уже есть {len(existing_urls)} лидов. Ищу новых...")
    else:
        existing_urls = set()
        df_existing = pd.DataFrame()

    # 2. Фильтрация и очистка новых
    # Оставляем только тех, у кого есть хоть один контакт
    contact_cols = ['telegram', 'Linkedin', 'instagram', 'twiter', 'facebook', 'email', 'whatsapp', 'website', 'git', 'behance']
    df_master['has_contact'] = df_master[contact_cols].notna().any(axis=1)
    df_new = df_master[(df_master['has_contact'] == True) & (~df_master['URL'].isin(existing_urls))].copy()

    if df_new.empty:
        print("✅ Новых лидов с контактами не обнаружено.")
        return

    print(f"✨ Найдено новых лидов: {len(df_new)}")

    # 3. Обработка новых
    df_new['Clean_Name'] = df_new.apply(lambda x: clean_slug_name(x['full name']) if 'full name' in x and pd.notna(x['full name']) else x['Name'], axis=1)
    df_new['Clean_Whatsapp'] = df_new['whatsapp'].apply(clean_whatsapp)
    df_new['Best_Channel'] = df_new.apply(determine_best_channel, axis=1)

    # 4. Соединяем старое с новым
    df_final = pd.concat([df_existing, df_new], ignore_index=True)
    
    # Убираем лишние технические колонки
    cols_to_save = ['Clean_Name', 'Best_Channel', 'Clean_Whatsapp'] + contact_cols + ['Title', 'Country', 'Languages', 'Skills', 'URL', 'Photo_Path']
    df_final = df_final[[c for c in cols_to_save if c in df_final.columns]]

    df_final.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
    print(f"🚀 База CRM обновлена! Всего лидов: {len(df_final)}")

if __name__ == "__main__":
    main()