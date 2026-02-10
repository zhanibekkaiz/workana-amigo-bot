import pandas as pd
import json
import os

# --- КОНФИГУРАЦИЯ ---
LEADS_FILE = "leads_ready_for_crm.csv"
STATS_FILE = "market_stats.json"
OUTPUT_FILE = "READY_MESSAGES.txt"

# Тексты (PT/ES) - без изменений, как в прошлом шаге
MESSAGES = {
    "PT": {
        "subject": "Automação para {name} no Workana",
        "body": """Olá {name}! ... (текст выше) ..."""
    },
    "ES": {
        "subject": "Automatización para {name} en Workana",
        "body": """¡Hola {name}! ... (текст выше) ..."""
    }
}

def get_language(row):
    country = str(row.get('Country', '')).lower()
    langs = str(row.get('Languages', '')).lower()
    if 'brasil' in country or 'brazil' in country or 'portugu' in langs: return "PT"
    return "ES"

def get_niche(row):
    skills = (str(row.get('Skills', '')) + " " + str(row.get('Title', ''))).lower()
    if any(x in skills for x in ['design', 'logo', 'video', 'ilustra', 'ux', 'ui']): return "Design & Multimedia"
    if any(x in skills for x in ['marketing', 'seo', 'ads', 'social', 'vendas']): return "Marketing & Sales"
    return "IT & Programming"

def main():
    if not os.path.exists(LEADS_FILE): return
    df = pd.read_csv(LEADS_FILE)
    
    with open(STATS_FILE, "r", encoding="utf-8") as f:
        stats_data = json.load(f)

    # Проверяем, кто уже есть в файле сообщений
    processed_urls = []
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            content = f.read()
            # Ищем ссылки Workana в уже созданном файле
            processed_urls = re.findall(r'https://www.workana.com/freelancer/\w+', content)

    new_messages_count = 0
    with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
        for i, row in df.iterrows():
            if row['URL'] in processed_urls: continue # Пропускаем старых

            name = row['Clean_Name']
            lang = get_language(row)
            niche = get_niche(row)
            niche_stats = stats_data.get(niche, stats_data["IT & Programming"])
            
            # Генерация досье контактов
            contacts = []
            for col in ['whatsapp', 'email', 'Linkedin', 'telegram', 'instagram', 'twiter', 'facebook', 'website', 'git', 'behance']:
                val = row.get(col)
                if pd.notna(val): contacts.append(f"{col.upper()}: {val}")

            template = MESSAGES[lang]
            text = template["body"].format(name=name, niche=niche, count=niche_stats['count'], val=niche_stats['val'])
            
            # Запись
            f.write(f"#{i+1} | {name} | {lang} | NICHE: {niche}\n")
            f.write("📡 ALL CONTACTS:\n" + " | ".join(contacts) + "\n")
            f.write(f"URL: {row['URL']}\n")
            f.write("-" * 20 + " MESSAGE " + "-" * 20 + "\n")
            f.write(text)
            f.write("\n" + "="*60 + "\n\n")
            new_messages_count += 1

    print(f"✅ Готово! Добавлено {new_messages_count} новых писем в {OUTPUT_FILE}")

if __name__ == "__main__":
    import re
    main()