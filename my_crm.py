import streamlit as st
import pandas as pd
import json
import os

# --- КОНФИГУРАЦИЯ ---
LEADS_FILE = "leads_ready_for_crm.csv"
STATS_FILE = "market_stats.json"

st.set_page_config(layout="wide", page_title="Sniper CRM", page_icon="🔫")

# --- ЗАГРУЗКА ДАННЫХ ---
if not os.path.exists(LEADS_FILE) or not os.path.exists(STATS_FILE):
    st.error("Файлы данных не найдены! Проверь leads_ready_for_crm.csv и market_stats.json")
    st.stop()

df = pd.read_csv(LEADS_FILE)
with open(STATS_FILE, "r", encoding="utf-8") as f:
    market_stats = json.load(f)

# --- ЛОГИКА НИШИ ---
def detect_lead_niche(skills_str, title_str):
    """Guesstimates niche based on strings"""
    text = (str(skills_str) + " " + str(title_str)).lower()
    
    if any(x in text for x in ['php', 'react', 'dev', 'web', 'app', 'program', 'wordpress', 'full stack']):
        return "IT & Programming"
    if any(x in text for x in ['design', 'logo', 'video', 'art', 'ilustra', 'adobe', 'ux', 'ui']):
        return "Design & Multimedia"
    if any(x in text for x in ['marketing', 'seo', 'ads', 'trafego', 'social', 'vendas']):
        return "Marketing & Sales"
    
    return "IT & Programming" # Default fallback (самая денежная)

# --- ИНТЕРФЕЙС ---
st.title("🔫 SniperBid CRM: The Outreach Machine")
st.write(f"Total Leads: **{len(df)}** | Priority: WhatsApp First")

# Выбор лида
lead_index = st.number_input("Select Lead Index", 0, len(df)-1, 0)
lead = df.iloc[lead_index]

# Определение параметров лида
niche = detect_lead_niche(lead.get('Skills', ''), lead.get('Title', ''))
is_brazil = str(lead.get('Country', '')).lower() in ['br', 'brasil', 'brazil']
lang = "PT" if is_brazil else "ES"

# Получение статистики для этого лида
stats = market_stats.get(niche, market_stats["IT & Programming"])
stat_msg = stats["hot_msg_pt"] if lang == "PT" else stats["hot_msg_es"]

# --- ОТОБРАЖЕНИЕ ЛИДА ---
col_info, col_action = st.columns([1, 2])

with col_info:
    st.info(f"👤 **{lead['Clean_Name']}**")
    if pd.notna(lead.get('Photo_Path')) and str(lead['Photo_Path']).startswith('http'):
        st.image(lead['Photo_Path'], width=100)
    
    st.write(f"**Channel:** {lead['Best_Channel']}")
    st.write(f"**Niche:** {niche}")
    st.write(f"**Lang:** {lang}")
    
    # Кнопки быстрого доступа
    if pd.notna(lead.get('Clean_Whatsapp')):
        st.link_button("📲 Open WhatsApp", lead['Clean_Whatsapp'])
    if pd.notna(lead.get('Linkedin')):
        st.link_button("🔗 Open LinkedIn", lead['Linkedin'])
    if pd.notna(lead.get('email')):
        st.code(lead['email'], language="text")

# --- ГЕНЕРАТОР СООБЩЕНИЙ ---
with col_action:
    st.subheader("✉️ Message Templates")
    
    tabs = st.tabs(["WhatsApp (Short)", "LinkedIn (Connect)", "Email (Cold)"])
    
    # Текст для вставки (можно менять ссылку на свой лендинг)
    LANDING_URL = "https://workana-sniper.streamlit.app" # Замени на свой URL если есть, или удали
    
    with tabs[0]:
        st.caption("Для WhatsApp. Быстро, по делу, с цифрами.")
        if lang == "PT":
            msg_wa = f"Olá {lead['Clean_Name']}! Vi seu perfil de {niche} no Workana. Estou rodando uma análise de mercado: {stat_msg}. A maioria fecha em 30min. Criei um bot que avisa na hora. Quer testar de graça?"
        else:
            msg_wa = f"Hola {lead['Clean_Name']}! Vi tu perfil de {niche} en Workana. Estoy analizando el mercado: {stat_msg}. La mayoría cierra en 30min. Creé un bot que te avisa al instante. ¿Te interesa probarlo gratis?"
        
        st.code(msg_wa, language="text")

    with tabs[1]:
        st.caption("Para LinkedIn Note (max 300 chars).")
        if lang == "PT":
            msg_li = f"Olá {lead['Clean_Name']}, vi que você é top em {niche}. {stat_msg}. Criei uma ferramenta para pegar esses projetos antes de todos. Posso te mandar o beta?"
        else:
            msg_li = f"Hola {lead['Clean_Name']}, vi que eres top en {niche}. {stat_msg}. Creé una herramienta para ganar esos proyectos antes que nadie. ¿Te paso la beta?"
        st.code(msg_li, language="text")
        st.caption(f"Length: {len(msg_li)} chars")

    with tabs[2]:
        st.caption("Полное письмо с болями.")
        if lang == "PT":
            msg_mail = f"""Assunto: {stat_msg} - Você viu isso?

Olá {lead['Clean_Name']},

Analisei sua atividade no Workana em {niche} e notei algo crítico.

{stat_msg}.
O problema? A maioria desses projetos recebe 10 propostas nos primeiros 20 minutos. Se você não está online na hora, você perde dinheiro.

Eu sou desenvolvedor e criei o **SniperBid**. É um alerta em tempo real (WhatsApp) para projetos de alto valor.

Estou liberando acesso gratuito para 50 freelancers de elite testarem.
Sem cartão, sem compromisso. Só quero feedback.

Tem interesse em ver?

Abs,
[Seu Nome]"""
        else:
            msg_mail = f"""Asunto: {stat_msg} - ¿Viste esto?

Hola {lead['Clean_Name']},

Analicé tu actividad en Workana en {niche} y noté algo crítico.

{stat_msg}.
¿El problema? La mayoría recibe 10 propuestas en los primeros 20 minutos. Si no estás online, pierdes dinero.

Soy desarrollador y creé **SniperBid**. Una alerta en tiempo real (WhatsApp) para proyectos de alto valor.

Estoy dando acceso gratis a 50 freelancers top para probarlo.
Sin tarjeta, sin compromiso. Solo quiero feedback.

¿Te interesa ver cómo funciona?

Saludos,
[Tu Nombre]"""
        st.code(msg_mail, language="text")

    st.success(f"Market Insight: Average Bids for {niche} is **{stats['avg_bids']}**. Mentioning this adds urgency!")