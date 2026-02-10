import asyncio
import json
import re
from playwright.async_api import async_playwright

# ================= КОНФИГУРАЦИЯ =================
LANGUAGES = ['es', 'pt', 'en']
PAGES_PER_LANG = 40  
OUTPUT_JSON = "market_stats.json"
OUTPUT_CSV = "market_raw.csv"

# Словари для определения ниши
NICHES = {
    "IT & Programming": [
        "php", "java", "python", "node", "react", "flutter", "app", "site", "web", 
        "dev", "programador", "wordpress", "shopify", "woocommerce", "plugin", "api", 
        "bot", "scraper", "c#", "ios", "android", "html", "css", "fullstack", "sistema", 
        "software", "front-end", "back-end", "javascript", "typescript", "vue"
    ],
    "Design & Multimedia": [
        "design", "logo", "banner", "video", "edicao", "editor", "ilustracao", "ux", "ui", 
        "photoshop", "illustrator", "figma", "animacao", "3d", "instagram", "youtube", 
        "criativo", "arte", "flyer", "cartao", "identidade visual"
    ],
    "Marketing & Sales": [
        "seo", "marketing", "trafego", "facebook", "ads", "google", "copywriting", 
        "vendas", "lead", "email", "instagram", "social media", "gestao", "campanha",
        "community manager", "analytics"
    ]
}

# Карта бюджетов
BUDGET_MAP = {
    "Less than": 30, "Menos de": 30, "Menos que": 30,
    "50 - 100": 75,
    "100 - 250": 175,
    "250 - 500": 375,
    "500 - 1,000": 750, "500 - 1.000": 750,
    "1,000 - 3,000": 2000, "1.000 - 3.000": 2000,
    "Over": 3500, "Mais de": 3500, "Más de": 3500,
    "Hourly": 150, "Hora": 150
}

def clean_html(raw_html):
    """Убирает теги <b>, <span> и т.д."""
    if not raw_html: return ""
    cleanr = re.compile('<.*?>')
    cleantext = re.sub(cleanr, '', str(raw_html))
    return cleantext.strip()

def parse_budget(budget_str):
    if not budget_str: return 0
    budget_str = str(budget_str)
    for key, val in BUDGET_MAP.items():
        if key in budget_str:
            return val
    return 50

def detect_niche(text_list):
    """Ищет ключевые слова в Заголовке И Навыках"""
    # Собираем весь текст в одну кучу
    full_text = " ".join([str(t).lower() for t in text_list])
    
    for niche, keywords in NICHES.items():
        if any(k in full_text for k in keywords):
            return niche
    return "Other / Support"

async def harvest_market():
    print("🚀 ЗАПУСК СКАНИРОВАНИЯ V3 (Fix: Title + Skills)...")
    
    all_jobs = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        print("   🌍 Инициализация Workana...")
        try:
            await page.goto("https://www.workana.com/jobs", wait_until="domcontentloaded", timeout=60000)
        except:
            pass
        
        for lang in LANGUAGES:
            print(f"\n📡 Сканирую язык: {lang.upper()}")
            
            for i in range(1, PAGES_PER_LANG + 1):
                api_url = f"/jobs?language={lang}&page={i}"
                
                try:
                    js_code = f"""
                        fetch("{api_url}", {{
                            "headers": {{ "X-Requested-With": "XMLHttpRequest" }}
                        }}).then(res => res.json())
                    """
                    data = await page.evaluate(js_code)
                    
                    jobs = data.get('results', {}).get('results', [])
                    if not jobs:
                        print(f"      🛑 Пусто на стр. {i}. Переход к следующему.")
                        break
                    
                    for job in jobs:
                        # 1. Заголовок (чистим от HTML)
                        raw_title = job.get('title', '') or job.get('title_plain', '')
                        title = clean_html(raw_title)
                        if not title: title = "No Title"

                        # 2. Навыки (список строк)
                        # API может отдавать список объектов или строк
                        skills_raw = job.get('skills', [])
                        skills = []
                        for s in skills_raw:
                            if isinstance(s, dict): skills.append(s.get('name', ''))
                            else: skills.append(str(s))
                        
                        # 3. Бюджет
                        budget_text = job.get('budget', 'Hourly')
                        
                        # 4. Биды
                        raw_bids = str(job.get('totalBids', '0'))
                        clean_bids = re.sub(r'\D', '', raw_bids)
                        bids = int(clean_bids) if clean_bids else 0
                        
                        # Определяем нишу по Заголовку + Навыкам
                        niche = detect_niche([title] + skills)

                        all_jobs.append({
                            "Title": title,
                            "Skills": ", ".join(skills),
                            "Budget_Text": budget_text,
                            "Bids": bids,
                            "Lang": lang,
                            "Niche": niche,
                            "Budget_Val": parse_budget(budget_text)
                        })

                    print(f"   📄 Стр {i}/{PAGES_PER_LANG}: получено {len(jobs)} (Всего: {len(all_jobs)})", end="\r")
                    await asyncio.sleep(0.5)
                    
                except Exception as e:
                    await asyncio.sleep(1)
                    continue

        await browser.close()

    print(f"\n\n✅ Сбор завершен. Всего заказов: {len(all_jobs)}")
    return all_jobs

def generate_reports(jobs):
    if not jobs:
        print("❌ Нет данных.")
        return

    print("📊 Генерация отчетов...")
    
    # Сохраняем CSV для проверки
    try:
        import pandas as pd
        df = pd.DataFrame(jobs)
        df.to_csv(OUTPUT_CSV, index=False, encoding='utf-8-sig')
    except ImportError:
        print("Pandas не найден, CSV пропущен.")
    
    # JSON Статистика
    stats = {}
    for niche in NICHES.keys():
        niche_jobs = [j for j in jobs if j['Niche'] == niche]
        count = len(niche_jobs)
        
        if count == 0:
            stats[niche] = {"count": 0, "val": "$0", "avg_bids": 0}
            continue
            
        total_val = sum(j['Budget_Val'] for j in niche_jobs)
        avg_bids = int(sum(j['Bids'] for j in niche_jobs) / count)
        
        stats[niche] = {
            "count": count,
            "val": f"USD {total_val:,.0f}",
            "raw_val": total_val,
            "avg_bids": avg_bids,
            "hot_msg_pt": f"Nos últimos dias: {count} projetos (aprox. USD {total_val:,.0f})",
            "hot_msg_es": f"En los últimos días: {count} proyectos (aprox. USD {total_val:,.0f})"
        }

    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=4)

    print(f"🎉 Файл готов: {OUTPUT_JSON}")
    # Показываем результат, чтобы ты сразу увидел, что нулей нет
    print(json.dumps(stats, indent=2))

if __name__ == "__main__":
    jobs_data = asyncio.run(harvest_market())
    if jobs_data:
        generate_reports(jobs_data)