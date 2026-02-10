import streamlit as st
import pandas as pd
import json
import os
import requests
from datetime import datetime
from streamlit_gsheets import GSheetsConnection

# --- НАСТРОЙКА СТРАНИЦЫ ---
st.set_page_config(
    page_title="Amigo Bot | Workana AI Sniper",
    page_icon="🎯",
    layout="centered"
)

# --- НОВЫЕ ФУНКЦИИ (TELEGRAM & GSHEETS) ---

def notify_telegram(lead_data):
    """Отправка мгновенного уведомления тебе в Telegram"""
    try:
        token = st.secrets["TELEGRAM_BOT_TOKEN"]
        chat_id = st.secrets["TELEGRAM_CHAT_ID"]
        
        msg = f"""
🎯 **AMIGO BOT: NEW LEAD!**
---
📧 **Email:** {lead_data['Email']}
📱 **WhatsApp:** {lead_data['WhatsApp']}
🔗 **Workana:** {lead_data['Workana_Link']}
🌍 **Lang:** {lead_data['Language']}
💬 **Channel:** {lead_data['Channel']}
        """
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        requests.post(url, json={"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"}, timeout=5)
    except:
        pass # Не ломаем сайт, если телеграм не ответил

# Инициализация подключения к Google Sheets
try:
    conn = st.connection("gsheets", type=GSheetsConnection)
except:
    conn = None

# --- СЛОВАРЬ ПЕРЕВОДОВ (БЕЗ ИЗМЕНЕНИЙ) ---
LANGS = {
    "Português": {
        "hero_title": "Pare de perder dinheiro no Workana. A corrida do ouro está acontecendo sem você.",
        "hero_sub": "Nos últimos 7 dias, nosso sniper detectou {count} projetos valendo mais de {val}.",
        "hero_sub2": "A maioria recebeu 10+ propostas nos primeiros 20 minutos. Se você foi lento, você perdeu.",
        "social_proof": "🔥 {n} conversas iniciadas por usuários do Amigo nos últimos 3 dias",
        "live_pulse": "📡 Detectado pelo Amigo Sniper nas últimas horas:",
        "problem_h": "Por que os freelancers sofrem?",
        "p1": "🏃 **Você é muito lento**",
        "p1_sub": "Quando você vê a notificação por e-mail, a vaga já era.",
        "p2": "📝 **Você é genérico**",
        "p2_sub": "Copiar e colar propostas faz você ser ignorado.",
        "p3": "🙈 **Você está cego**",
        "p3_sub": "Filtros estáticos mostram lixo e escondem os diamantes.",
        "solution_h": "Conheça o Amigo Bot",
        "solution_sub": "O primeiro Sniper com IA para Workana que encontra, analisa e cria propostas para você.",
        "f1_h": "🧠 Filtragem por IA",
        "f1_sub": "A IA do Amigo lê a descrição como um humano. Filtra clientes ruins e foca no seu talento real.",
        "f2_h": "⚡ Notificações em Tempo Real",
        "f2_sub": "Alertas instantâneos via Telegram/E-mail. Aprove a proposta pelo celular em segundos.",
        "f3_h": "✍️ Gerador de Cover Letter",
        "f3_sub": "Propostas hiper-personalizadas baseadas no seu portfólio e na dor do cliente.",
        "f4_h": "📊 Análise Avançada",
        "f4_sub": "Acompanhe taxas de sucesso e gerencie múltiplas contas em um só painel.",
        "market_h": "Snapshot do Mercado (Últimos 7 dias)",
        "market_foot": "Não deixe seus concorrentes pegarem esse orçamento.",
        "offer_h": "Comece a ganhar hoje",
        "offer_sub": "Entre na Beta. Nossa IA analisará seu perfil e enviará alertas de 'Match Perfeito'.",
        "form_email": "E-mail (Para onde enviamos a análise)*",
        "form_wa": "WhatsApp (Para alertas instantâneos)",
        "form_link": "Link do Perfil Workana (Crítico para treinar a IA)*",
        "form_chan": "Canal de alerta preferido:",
        "form_btn": "ATIVAR AMIGO BOT (BETA GRÁTIS)",
        "footer_note": "Risco zero. Sem cartão de crédito. Beta privada: 50 vagas restantes."
    },
    "Español": {
        "hero_title": "Deja de perder dinero en Workana. La fiebre del oro está pasando sin ti.",
        "hero_sub": "En los últimos 7 días, nuestro sniper detectó {count} proyectos valorados en más de {val}.",
        "hero_sub2": "La mayoría recibió 10+ propuestas en los primeros 20 minutos. Si fuiste lento, perdiste.",
        "social_proof": "🔥 {n} conversaciones iniciadas por usuarios de Amigo en los últimos 3 días",
        "live_pulse": "📡 Detectado por Amigo Sniper en las últimas horas:",
        "problem_h": "¿Por qué sufren los freelancers?",
        "p1": "🏃 **Eres demasiado lento**",
        "p1_sub": "Cuando ves la notificación por correo, la vacante ya no existe.",
        "p2": "📝 **Eres genérico**",
        "p2_sub": "Copiar y pastear propuestas hace que te ignoren.",
        "p3": "🙈 **Estás ciego**",
        "p3_sub": "Los filtros estáticos muestran basura y ocultan los diamantes.",
        "solution_h": "Conoce a Amigo Bot",
        "solution_sub": "El primer Sniper con IA para Workana que encuentra, analiza y crea propuestas para ti.",
        "f1_h": "🧠 Filtrado por IA",
        "f1_sub": "La IA de Amigo lee la descripción como un humano. Filtra malos clientes y se enfoca en tu talento real.",
        "f2_h": "⚡ Notificaciones en Tiempo Real",
        "f2_sub": "Alertas instantáneas vía Telegram/Email. Aprueba la propuesta desde tu móvil en segundos.",
        "f3_h": "✍️ Gerador de Cover Letter",
        "f3_sub": "Propuestas hiper-personalizadas basadas en tu portafolio y la necesidad del cliente.",
        "f4_h": "📊 Análisis Avanzado",
        "f4_sub": "Sigue tus tasas de éxito y gestiona múltiples cuentas en un solo panel.",
        "market_h": "Snapshot del Mercado (Últimos 7 días)",
        "market_foot": "No dejes que tus competidores se queden con este presupuesto.",
        "offer_h": "Empieza a ganar hoy",
        "offer_sub": "Únete a la Beta. Nuestra IA analizará tu perfil y enviará alertas de 'Match Perfecto'.",
        "form_email": "Email (Donde enviamos el análisis)*",
        "form_wa": "WhatsApp (Para alertas instantáneas)",
        "form_link": "Link del Perfil Workana (Crítico para entrenar la IA)*",
        "form_chan": "Canal de alerta preferido:",
        "form_btn": "ACTIVAR AMIGO BOT (BETA GRATIS)",
        "footer_note": "Cero riesgo. Sin tarjeta de crédito. Beta privada: 50 cupos restantes."
    },
    "English": {
        "hero_title": "Stop Leaving Money on the Table. The Workana Gold Rush is Happening Without You.",
        "hero_sub": "In the last 7 days, our sniper detected {count} projects worth over {val}.",
        "hero_sub2": "Most received 10+ proposals in the first 20 minutes. If you were slow, you lost.",
        "social_proof": "🔥 {n} conversations started by Amigo users in the last 3 days",
        "live_pulse": "📡 Detected by Amigo Sniper in the last few hours:",
        "problem_h": "Why Freelancers Struggle",
        "p1": "🏃 **You are too slow**",
        "p1_sub": "By the time you see the email notification, the job is already gone.",
        "p2": "📝 **You are generic**",
        "p2_sub": "Copy-pasting proposals gets you ignored.",
        "p3": "🙈 **You are blind**",
        "p3_sub": "Static filters show you 'spam' jobs and hide the diamonds.",
        "solution_h": "Meet Amigo Bot",
        "solution_sub": "The first AI-Driven Sniper for Workana that finds, analyzes, and drafts proposals for you.",
        "f1_h": "🧠 AI Job Filtering",
        "f1_sub": "Amigo's AI reads descriptions like a human. Filters out bad clients and matches your true skills.",
        "f2_h": "⚡ Real-Time Notifications",
        "f2_sub": "Instant alerts via Telegram/Email. Approve proposals from your phone in seconds.",
        "f3_h": "✍️ Cover Letter AI",
        "f3_sub": "Hyper-personalized proposals based on your portfolio and client pain points.",
        "f4_h": "📊 Advanced Analytics",
        "f4_sub": "Track success rates and manage multiple accounts in one dashboard.",
        "market_h": "Market Snapshot (Last 7 days)",
        "market_foot": "Don't let your competitors take this budget.",
        "offer_h": "Start Winning Today",
        "offer_sub": "Join the Beta. Our AI will analyze your profile and send 'Perfect Match' alerts.",
        "form_email": "Email (Where we send analysis)*",
        "form_wa": "WhatsApp (For instant alerts)",
        "form_link": "Workana Profile Link (Critical for AI training)*",
        "form_chan": "Preferred Alert Channel:",
        "form_btn": "ACTIVATE AMIGO BOT (FREE BETA)",
        "footer_note": "Zero risk. No credit card required. Private Beta: 50 seats remaining."
    }
}

# --- СТИЛИЗАЦИЯ (БЕЗ ИЗМЕНЕНИЙ) ---
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    h1, h2, h3 { text-align: center; }
    .job-card {
        background-color: #161b22;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #238636;
        margin-bottom: 15px;
    }
    .job-title { color: #58a6ff; font-weight: bold; font-size: 1.1em; }
    .job-meta { color: #8b949e; font-size: 0.9em; }
    .social-badge {
        text-align: center;
        background: #238636;
        color: white;
        padding: 5px 15px;
        border-radius: 20px;
        font-weight: bold;
        display: block;
        margin: 10px auto;
        width: fit-content;
    }
    </style>
    """, unsafe_allow_html=True)

# --- ЗАГРУЗКА ДАННЫХ (БЕЗ ИЗМЕНЕНИЙ) ---
def load_data():
    stats, raw_jobs = {}, pd.DataFrame()
    if os.path.exists("market_stats.json"):
        with open("market_stats.json", "r", encoding="utf-8") as f:
            stats = json.load(f)
    if os.path.exists("market_raw.csv"):
        raw_jobs = pd.read_csv("market_raw.csv")
    return stats, raw_jobs

stats, raw_jobs = load_data()

# --- ВЫБОР ЯЗЫКА ---
sel_lang = st.sidebar.selectbox("Language / Idioma", list(LANGS.keys()))
text = LANGS[sel_lang]

# --- 1. HERO SECTION ---
st.markdown(f"<h1>🎯 Amigo Bot</h1>", unsafe_allow_html=True)
st.markdown(f"## {text['hero_title']}")

if stats:
    total_c = sum(v['count'] for v in stats.values())
    total_v = sum(v['raw_val'] for v in stats.values())
    st.markdown(f"""
        <p style='text-align: center; font-size: 1.2em; color: #8b949e;'>
        {text['hero_sub'].format(count=total_c, val=f"USD {total_v:,.0f}")}
        <br>{text['hero_sub2']}
        </p>
    """, unsafe_allow_html=True)

st.markdown(f"<span class='social-badge'>{text['social_proof'].format(n=132)}</span>", unsafe_allow_html=True)
st.divider()

# --- LIVE PULSE ---
st.markdown(f"### {text['live_pulse']}")
if not raw_jobs.empty:
    for _, job in raw_jobs.head(5).iterrows():
        st.markdown(f"""
            <div class="job-card">
                <div class="job-title">{job['Title']}</div>
                <div class="job-meta">💰 {job['Budget_Text']} | ⚔️ {job['Bids']} | 🏷️ {job['Niche']}</div>
            </div>
        """, unsafe_allow_html=True)
st.divider()

# --- 2. PROBLEM ---
st.markdown(f"## {text['problem_h']}")
c1, c2, c3 = st.columns(3)
with c1:
    st.write(text['p1'])
    st.caption(text['p1_sub'])
with c2:
    st.write(text['p2'])
    st.caption(text['p2_sub'])
with c3:
    st.write(text['p3'])
    st.caption(text['p3_sub'])
st.divider()

# --- 3. SOLUTION & FEATURES ---
st.markdown(f"## {text['solution_h']}")
st.markdown(f"<p style='text-align: center;'>{text['solution_sub']}</p>", unsafe_allow_html=True)
f_col1, f_col2 = st.columns(2)
with f_col1:
    st.markdown(f"### {text['f1_h']}")
    st.write(text['f1_sub'])
    st.markdown(f"### {text['f2_h']}")
    st.write(text['f2_sub'])
with f_col2:
    st.markdown(f"### {text['f3_h']}")
    st.write(text['f3_sub'])
    st.markdown(f"### {text['f4_h']}")
    st.write(text['f4_sub'])
st.divider()

# --- 4. MARKET REALITY ---
st.markdown(f"## {text['market_h']}")
if stats:
    m1, m2, m3 = st.columns(3)
    m1.metric("💻 IT", stats['IT & Programming']['val'], f"{stats['IT & Programming']['count']} Proj")
    m2.metric("🎨 Design", stats['Design & Multimedia']['val'], f"{stats['Design & Multimedia']['count']} Proj")
    m3.metric("📈 Sales", stats['Marketing & Sales']['val'], f"{stats['Marketing & Sales']['count']} Proj")
st.divider()

# --- 5. THE OFFER (ОБНОВЛЕННАЯ ФОРМА) ---
st.markdown(f"## {text['offer_h']}")
st.markdown(f"<p style='text-align: center;'>{text['offer_sub']}</p>", unsafe_allow_html=True)

with st.form("main_lead_form", clear_on_submit=True):
    u_email = st.text_input(text['form_email'])
    u_whatsapp = st.text_input(text['form_wa'])
    u_workana = st.text_input(text['form_link'])
    
    u_channel = st.radio(
        text['form_chan'],
        ["Telegram Bot", "Email Digest"],
        horizontal=True
    )
    
    submit_btn = st.form_submit_button(text['form_btn'], use_container_width=True)
    
    if submit_btn:
        if u_email and u_workana:
            lead_row = {
                "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "Email": u_email,
                "WhatsApp": u_whatsapp,
                "Workana_Link": u_workana,
                "Channel": u_channel,
                "Language": sel_lang
            }
            
            # --- СОХРАНЕНИЕ ---
            # 1. Локальный бэкап
            file_path = "leads_captured.csv"
            pd.DataFrame([lead_row]).to_csv(file_path, mode='a', index=False, header=not os.path.exists(file_path), encoding='utf-8-sig')
            
            # 2. В Google Sheets
            try:
                if conn:
                    # Читаем старые данные
                    sheet_url = st.secrets["GSHEETS_URL"]
                    existing_df = conn.read(spreadsheet=sheet_url)
                    # Добавляем новые
                    updated_df = pd.concat([existing_df, pd.DataFrame([lead_row])], ignore_index=True)
                    # Обновляем
                    conn.update(spreadsheet=sheet_url, data=updated_df)
            except:
                pass # Если таблицы нет, просто идем дальше
            
            # 3. Уведомление в Telegram
            notify_telegram(lead_row)
            
            st.success("✅ Success! / Sucesso!")
            st.balloons()
        else:
            st.error("Email & Workana Link are required!")

# --- FOOTER ---
st.markdown("---")
st.markdown(f"<p style='text-align: center; color: #8b949e; font-size: 0.8em;'>{text['footer_note']}</p>", unsafe_allow_html=True)