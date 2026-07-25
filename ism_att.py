import streamlit as st
import pandas as pd
from datetime import datetime, date
import calendar
import io
import os
import base64
from sqlalchemy import create_engine, text

# --- 1. PAGE SETUP & SAFE CSS ---
st.set_page_config(layout="wide", page_title="ISM Attendance ERP", page_icon="🎓", initial_sidebar_state="expanded")

st.markdown("""<style>
/* Remove Top White Gap & Align Seamlessly with Sidebar */
header[data-testid="stHeader"] {
    background: transparent !important;
    height: 0px !important;
    min-height: 0px !important;
    padding: 0 !important;
}
.stApp {
    background: radial-gradient(circle at 50% 30%, #1e3a8a 0%, #0f172a 60%, #020617 100%) !important;
    margin-top: 0px !important;
    padding-top: 0px !important;
}
.block-container { 
    padding-top: 0.8rem !important; 
    padding-bottom: 2rem !important; 
    max-width: 98% !important; 
    margin-top: 0px !important;
}

/* Control Panel / Sidebar Perfect Alignment & Animation */
section[data-testid="stSidebar"] {
    background: radial-gradient(circle at 50% 20%, #1e3a8a 0%, #0f172a 70%, #020617 100%) !important;
    border-right: 2px solid #38bdf8 !important;
    box-shadow: 5px 0 25px rgba(0, 0, 0, 0.5) !important;
    margin-top: 0px !important;
}
section[data-testid="stSidebar"] > div {
    padding-top: 0.8rem !important;
}
section[data-testid="stSidebar"] * {
    color: #ffffff !important;
}
.sidebar-anim-container {
    position: absolute; top: 0; left: 0; width: 100%; height: 100%;
    pointer-events: none; overflow: hidden; z-index: 0;
}
.sb-icon {
    position: absolute; bottom: -80px; font-size: 32px; opacity: 0.25;
    animation: sbFloatUp 12s infinite linear;
    filter: drop-shadow(0 0 8px rgba(56, 189, 248, 0.8));
}
@keyframes sbFloatUp {
    0% { transform: translateY(0) rotate(0deg); opacity: 0; }
    20% { opacity: 0.35; }
    80% { opacity: 0.35; }
    100% { transform: translateY(-100vh) rotate(360deg); opacity: 0; }
}

/* Hide Streamlit branding, top-right menus, footers, and deploy buttons */
#MainMenu { visibility: hidden !important; display: none !important; }
[data-testid="stMainMenu"] { visibility: hidden !important; display: none !important; }
footer { visibility: hidden !important; display: none !important; }
[data-testid="stFooter"] { visibility: hidden !important; display: none !important; }
[data-testid="stDecoration"] { display: none !important; }
[data-testid="stDeployButton"] { display: none !important; }
.stAppDeployButton { display: none !important; }
[data-testid="stViewerBadge"] { display: none !important; }

/* Keep sidebar toggle arrow button visible across all versions */
[data-testid="collapsedControl"], 
[data-testid="stSidebarCollapsedControl"], 
[data-testid="stSidebarExpandButton"], 
[data-testid="stSidebarNavCollapseIcon"] {
    visibility: visible !important;
    display: flex !important;
    opacity: 1 !important;
    z-index: 999999 !important;
}

/* SIDEBAR NAVIGATION: UNIQUE VIBRANT COLORS FOR EACH ITEM */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    display: flex !important;
    flex-direction: column !important;
    gap: 10px !important;
    margin-bottom: 5px !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label {
    padding: 12px 16px !important;
    border-radius: 12px !important;
    font-weight: 900 !important;
    font-size: 15px !important;
    transition: all 0.3s ease !important;
    cursor: pointer !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.3) !important;
    border: 2px solid transparent !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(1) {
    background: linear-gradient(135deg, #1e40af 0%, #1d4ed8 100%) !important; border-color: #60a5fa !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(2) {
    background: linear-gradient(135deg, #065f46 0%, #047857 100%) !important; border-color: #34d399 !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(3) {
    background: linear-gradient(135deg, #5b21b6 0%, #6d28d9 100%) !important; border-color: #a78bfa !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(4) {
    background: linear-gradient(135deg, #92400e 0%, #b45309 100%) !important; border-color: #facc15 !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(5) {
    background: linear-gradient(135deg, #991b1b 0%, #b91c1c 100%) !important; border-color: #f87171 !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(6) {
    background: linear-gradient(135deg, #0e7490 0%, #0891b2 100%) !important; border-color: #38bdf8 !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(7) {
    background: linear-gradient(135deg, #831843 0%, #be185d 100%) !important; border-color: #f472b6 !important;
}

section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    transform: translateX(6px) !important;
    filter: brightness(1.2) !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"],
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
    border-color: #fcd34d !important;
    box-shadow: 0 0 20px rgba(252, 211, 77, 0.8) !important;
    transform: scale(1.03) !important;
    filter: brightness(1.3) !important;
}

/* LOGOUT BUTTON RAISED HIGHER */
div[class*="st-key-logout_btn"] button {
    background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%) !important;
    background-color: #dc2626 !important;
    color: #ffffff !important;
    border: 2px solid #f87171 !important;
    font-weight: 900 !important;
    font-size: 16px !important;
    padding: 12px !important;
    border-radius: 12px !important;
    box-shadow: 0 4px 15px rgba(220, 38, 38, 0.6) !important;
    margin-top: 5px !important;
}
div[class*="st-key-logout_btn"] button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(220, 38, 38, 0.9) !important;
}

/* UNIVERSAL SOLID GREEN & RED BUTTONS FOR MARK ATTENDANCE */
div[data-testid="stButton"] > button[kind="primary"],
button[kind="primary"] {
    background: #10b981 !important;
    background-color: #10b981 !important;
    color: #ffffff !important;
    border: 2px solid #34d399 !important;
    box-shadow: 0 6px 20px rgba(16, 185, 129, 0.6) !important;
    font-size: 18px !important;
    font-weight: 900 !important;
    padding: 16px 20px !important;
    min-height: 60px !important;
    width: 100% !important;
    border-radius: 12px !important;
}
div[data-testid="stButton"] > button[kind="primary"] *,
button[kind="primary"] * {
    color: #ffffff !important;
    font-weight: 900 !important;
}
div[data-testid="stButton"] > button[kind="primary"]:hover,
button[kind="primary"]:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0 10px 25px rgba(16, 185, 129, 0.8) !important;
    background: #059669 !important;
    background-color: #059669 !important;
}

div[data-testid="stButton"] > button[kind="secondary"],
button[kind="secondary"] {
    background: #ef4444 !important;
    background-color: #ef4444 !important;
    color: #ffffff !important;
    border: 2px solid #f87171 !important;
    box-shadow: 0 6px 20px rgba(239, 68, 68, 0.6) !important;
    font-size: 18px !important;
    font-weight: 900 !important;
    padding: 16px 20px !important;
    min-height: 60px !important;
    width: 100% !important;
    border-radius: 12px !important;
}
div[data-testid="stButton"] > button[kind="secondary"] *,
button[kind="secondary"] * {
    color: #ffffff !important;
    font-weight: 900 !important;
}
div[data-testid="stButton"] > button[kind="secondary"]:hover,
button[kind="secondary"]:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0 10px 25px rgba(239, 68, 68, 0.8) !important;
    background: #dc2626 !important;
    background-color: #dc2626 !important;
}

/* WHITE SEARCH BAR STYLING */
div[class*="st-key-reg_search_box"] input {
    background-color: #ffffff !important;
    color: #0f172a !important;
    border: 3px solid #38bdf8 !important;
    border-radius: 12px !important;
    font-size: 16px !important;
    font-weight: 900 !important;
    padding: 14px !important;
    box-shadow: 0 4px 15px rgba(56, 189, 248, 0.3) !important;
}
div[class*="st-key-reg_search_box"] input::placeholder {
    color: #64748b !important;
    font-weight: 600 !important;
}
div[class*="st-key-reg_search_box"] label {
    color: #ffffff !important;
    font-size: 16px !important;
    font-weight: 900 !important;
    text-shadow: 0 0 10px rgba(56, 189, 248, 0.6) !important;
}

/* LIGHT SKY BLUE FORM BOXES & HIGH VISIBILITY LABELS */
.stTextInput input, .stSelectbox [data-baseweb="select"] > div, .stDateInput input, .stNumberInput input {
    background-color: #e0f2fe !important; 
    color: #0f172a !important; 
    border: 2px solid #38bdf8 !important;
    border-radius: 10px !important;
    font-weight: 800 !important;
}
[data-baseweb="select"] * {
    color: #0f172a !important;
    font-weight: 800 !important;
}
.stTextInput label, .stSelectbox label, .stDateInput label, .stFileUploader label, .stRadio label {
    color: #38bdf8 !important;
    font-size: 15px !important;
    font-weight: 900 !important;
    text-shadow: 0 0 10px rgba(56, 189, 248, 0.4);
}

/* FORM & TAB RADIOGROUPS (RED TO GREEN INTERACTIVE TILES) */
div[role="radiogroup"]:not(section[data-testid="stSidebar"] div[role="radiogroup"]) {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: wrap !important;
    gap: 15px !important;
    margin-top: 8px !important;
    margin-bottom: 18px !important;
    width: 100% !important;
}
div[role="radiogroup"]:not(section[data-testid="stSidebar"] div[role="radiogroup"]) > label {
    background: linear-gradient(135deg, #ef4444 0%, #991b1b 100%) !important;
    background-color: #ef4444 !important;
    border: 2px solid #f87171 !important;
    padding: 15px 20px !important;
    border-radius: 14px !important;
    color: #ffffff !important;
    font-weight: 900 !important;
    font-size: 15px !important;
    cursor: pointer !important;
    box-shadow: 0 6px 18px rgba(239, 68, 68, 0.4) !important;
    transition: all 0.3s ease !important;
    flex: 1 1 45% !important;
    text-align: center !important;
    justify-content: center !important;
    opacity: 1 !important;
}
div[role="radiogroup"]:not(section[data-testid="stSidebar"] div[role="radiogroup"]) > label * {
    color: #ffffff !important;
    font-weight: 900 !important;
}
div[role="radiogroup"]:not(section[data-testid="stSidebar"] div[role="radiogroup"]) > label[data-checked="true"], 
div[role="radiogroup"]:not(section[data-testid="stSidebar"] div[role="radiogroup"]) > label:has(input:checked) {
    background: linear-gradient(135deg, #10b981 0%, #047857 100%) !important;
    background-color: #10b981 !important;
    border: 2px solid #34d399 !important;
    color: #ffffff !important;
    box-shadow: 0 0 25px rgba(16, 185, 129, 0.8) !important;
    transform: scale(1.03) !important;
}
div[role="radiogroup"]:not(section[data-testid="stSidebar"] div[role="radiogroup"]) > label[data-checked="true"] *, 
div[role="radiogroup"]:not(section[data-testid="stSidebar"] div[role="radiogroup"]) > label:has(input:checked) * {
    color: #ffffff !important;
    font-weight: 900 !important;
}

.metric-card-animated {
    transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}
.metric-card-animated:hover {
    transform: translateY(-5px) scale(1.01) !important;
    box-shadow: 0 15px 35px rgba(56, 189, 248, 0.25) !important;
}

/* TABLES: ROYAL BLUE GRADIENT HEADERS & SKY BLUE STUDENT DATA CELLS */
.excel-table-container { overflow-x: auto; max-height: 620px; border: 2px solid #38bdf8; border-radius: 12px; box-shadow: 0 10px 30px rgba(0,0,0,0.4); }
.excel-table { width: 100%; border-collapse: collapse; background: #e0f2fe; font-size: 14px; white-space: nowrap; }
.excel-table th { 
    background: linear-gradient(135deg, #1e3a8a 0%, #0284c7 100%) !important; 
    color: #ffffff !important; 
    padding: 14px 12px; 
    position: sticky; top: 0; z-index: 2; 
    text-align: center; 
    font-weight: 900 !important; 
    font-size: 15px !important;
    border: 1px solid #38bdf8 !important;
    text-shadow: 0 0 8px rgba(0,0,0,0.5);
}
.excel-table td { 
    padding: 12px 10px; 
    border: 1px solid #7dd3fc !important; 
    text-align: center; 
    color: #0f172a !important; 
    font-weight: 800 !important; 
    font-size: 14px !important;
    transition: background-color 0.2s ease; 
}
.excel-table tr:hover td { background-color: #bae6fd !important; }
.sticky-col-1 { position: sticky; left: 0; width: 120px; min-width: 120px; z-index: 3; background-color: #e0f2fe !important; }
.sticky-col-2 { position: sticky; left: 120px; width: 80px; min-width: 80px; z-index: 3; background-color: #e0f2fe !important; }
.sticky-col-3 { position: sticky; left: 200px; width: 280px; min-width: 280px; z-index: 3; background-color: #e0f2fe !important; border-right: 3px solid #0284c7 !important; }
.excel-table th.sticky-col-1 { left: 0; z-index: 4; background: linear-gradient(135deg, #1e3a8a 0%, #0284c7 100%) !important; border-right: 1px solid #38bdf8 !important;}
.excel-table th.sticky-col-2 { left: 120px; z-index: 4; background: linear-gradient(135deg, #1e3a8a 0%, #0284c7 100%) !important; border-right: 1px solid #38bdf8 !important;}
.excel-table th.sticky-col-3 { left: 200px; z-index: 4; background: linear-gradient(135deg, #1e3a8a 0%, #0284c7 100%) !important; border-right: 3px solid #f59e0b !important;}
.row-even td { background-color: #e0f2fe !important; }
.row-odd td { background-color: #f0f9ff !important; }
.status-p { background: #10b981 !important; color: white !important; font-weight: 900 !important; border-radius: 4px; }
.status-a { background: #ef4444 !important; color: white !important; font-weight: 900 !important; border-radius: 4px; }

.inner-bg-animation {
    position: fixed;
    top: 0; left: 0; width: 100vw; height: 100vh;
    z-index: 0; pointer-events: none; overflow: hidden;
}
.inner-icon {
    position: absolute; bottom: -150px; font-size: 80px;
    opacity: 0.45;
    animation: floatUpwardInner 15s infinite linear;
    filter: drop-shadow(0 0 15px rgba(56, 189, 248, 0.75));
}
@keyframes floatUpwardInner {
    0% { transform: translateY(0) rotate(0deg) scale(0.85); opacity: 0; }
    15% { opacity: 0.5; }
    85% { opacity: 0.5; }
    100% { transform: translateY(-115vh) rotate(360deg) scale(1.25); opacity: 0; }
}
</style>

<div class="inner-bg-animation">
<div class="inner-icon" style="left: 5%; animation-delay: 0s; font-size: 80px;">📅</div>
<div class="inner-icon" style="left: 17%; animation-delay: 5s; font-size: 70px;">✅</div>
<div class="inner-icon" style="left: 30%; animation-delay: 2s; font-size: 85px;">📊</div>
<div class="inner-icon" style="left: 45%; animation-delay: 8s; font-size: 75px;">⏰</div>
<div class="inner-icon" style="left: 60%; animation-delay: 1s; font-size: 90px;">🎓</div>
<div class="inner-icon" style="left: 75%; animation-delay: 6s; font-size: 80px;">📈</div>
<div class="inner-icon" style="left: 88%; animation-delay: 3s; font-size: 75px;">⭐</div>
<div class="inner-icon" style="left: 24%; animation-delay: 10s; font-size: 85px;">🏆</div>
<div class="inner-icon" style="left: 68%; animation-delay: 4s; font-size: 80px;">✅</div>
</div>""", unsafe_allow_html=True)

# --- 2. CLOUD DATABASE CONNECTION (Neon DB / PostgreSQL) ---
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    try:
        DATABASE_URL = st.secrets["DATABASE_URL"]
    except:
        pass

if not DATABASE_URL:
    st.error("❌ DATABASE_URL is missing! Please set it in environment variables or Streamlit secrets.")
    st.stop()

if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

engine = create_engine(DATABASE_URL)

def init_master_db():
    with engine.begin() as conn:
        conn.execute(text('''
            CREATE TABLE IF NOT EXISTS master_users (
                username TEXT PRIMARY KEY, 
                password TEXT
            )
        '''))

init_master_db()

# =========================================================================
# 3. SAFE LOGIN & REGISTRATION SCREEN
# =========================================================================
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.current_user = ""

if not st.session_state.logged_in:
    st.markdown("""<style>
.stApp {
    background: radial-gradient(circle at 50% 20%, #0c1a30 0%, #070d18 60%, #030710 100%) !important;
    overflow-x: hidden;
}
.block-container { padding-top: 3.5rem !important; max-width: 1050px !important; position: relative; z-index: 10; }

[data-testid="stHorizontalBlock"] {
    background: rgba(15, 23, 42, 0.85);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(56, 189, 248, 0.3);
    border-radius: 24px;
    box-shadow: 0 25px 60px rgba(0, 0, 0, 0.7), 0 0 30px rgba(56, 189, 248, 0.15);
    padding: 35px 25px;
    align-items: center;
}

.stTabs [data-baseweb="tab-list"] { background-color: rgba(7, 13, 24, 0.8); padding: 6px; border-radius: 12px; border: 1px solid rgba(56, 189, 248, 0.2); }
.stTabs [data-baseweb="tab"] { color: #94a3b8 !important; font-weight: 700; font-size: 14px; }
.stTabs [aria-selected="true"] { background: linear-gradient(135deg, #0284c7, #06b6d4) !important; color: #ffffff !important; border-radius: 8px; font-weight: 900 !important; box-shadow: 0 0 15px rgba(6, 182, 212, 0.4); }

.stTextInput label { color: #38bdf8 !important; font-weight: 800 !important; font-size: 15px !important; }
.stTextInput input { background-color: #e0f2fe !important; color: #0f172a !important; font-weight: 800 !important; border: 2px solid #38bdf8 !important; border-radius: 10px; padding: 12px !important; }
.stTextInput input:focus { border-color: #0284c7 !important; box-shadow: 0 0 15px rgba(56, 189, 248, 0.7) !important; }

.stFormSubmitButton button { background: linear-gradient(135deg, #0284c7, #06b6d4) !important; color: #ffffff !important; font-weight: 900 !important; font-size: 16px !important; border: none !important; border-radius: 10px; padding: 12px !important; box-shadow: 0 4px 20px rgba(6, 182, 212, 0.4); transition: all 0.3s ease; width: 100% !important; }
.stFormSubmitButton button:hover { transform: translateY(-2px); box-shadow: 0 6px 25px rgba(6, 182, 212, 0.6); }

.grad-bg-animation {
    position: fixed;
    top: 0; left: 0; width: 100vw; height: 100vh;
    z-index: 0; pointer-events: none; overflow: hidden;
}
.grad-icon {
    position: absolute; bottom: -150px; 
    opacity: 0.55;
    animation: floatUpward 14s infinite linear;
    filter: drop-shadow(0 0 18px rgba(56, 189, 248, 0.85));
}
@keyframes floatUpward {
    0% { transform: translateY(0) rotate(0deg) scale(0.85); opacity: 0; }
    15% { opacity: 0.65; }
    85% { opacity: 0.65; }
    100% { transform: translateY(-120vh) rotate(360deg) scale(1.3); opacity: 0; }
}
</style>

<div class="grad-bg-animation">
<div class="grad-icon" style="left: 6%; animation-delay: 0s; font-size: 85px;">🎓</div>
<div class="grad-icon" style="left: 18%; animation-delay: 4s; font-size: 70px;">📜</div>
<div class="grad-icon" style="left: 33%; animation-delay: 2s; font-size: 95px;">🎓</div>
<div class="grad-icon" style="left: 48%; animation-delay: 7s; font-size: 75px;">🏛️</div>
<div class="grad-icon" style="left: 63%; animation-delay: 1s; font-size: 100px;">🎓</div>
<div class="grad-icon" style="left: 78%; animation-delay: 5s; font-size: 70px;">📚</div>
<div class="grad-icon" style="left: 89%; animation-delay: 3s; font-size: 80px;">✨</div>
<div class="grad-icon" style="left: 12%; animation-delay: 9s; font-size: 75px;">💎</div>
<div class="grad-icon" style="left: 72%; animation-delay: 6s; font-size: 90px;">🎓</div>
</div>""", unsafe_allow_html=True)

    col1, col2 = st.columns([1.2, 1], gap="large")
    
    with col1:
        st.markdown("""<div style="padding: 15px 10px; color: white;">
<div style="display: inline-block; background: rgba(56, 189, 248, 0.15); border: 1px solid #38bdf8; color: #7dd3fc; padding: 6px 16px; border-radius: 20px; font-size: 12px; font-weight: 800; letter-spacing: 1.5px; margin-bottom: 15px; box-shadow: 0 0 10px rgba(56, 189, 248, 0.2);">
✨ ENTERPRISE CLOUD PORTAL
</div>
<h1 style="font-size: 46px; font-weight: 900; margin: 0; color: #ffffff; letter-spacing: -1px; text-shadow: 0 0 20px rgba(56, 189, 248, 0.3);">🎓 ISM PATNA</h1>
<h3 style="color: #38bdf8; font-weight: 700; margin-top: 5px; font-size: 18px; letter-spacing: 0.5px;">ATTENDANCE ERP SYSTEM</h3>
<p style="margin-top: 25px; line-height: 1.8; font-size: 15px; color: #cbd5e1;">
Welcome to the professional Multi-Tenant Attendance ERP Platform. This portal provides complete data isolation, analytical insights, automated reports, and secure image profile mapping for individual courses and classes.
</p>
<div style="background: rgba(7, 13, 24, 0.7); padding: 20px; border-radius: 14px; border-left: 4px solid #38bdf8; margin-top: 30px; border: 1px solid rgba(56, 189, 248, 0.15); box-shadow: inset 0 0 15px rgba(0,0,0,0.5);">
<b style="color: #38bdf8; font-size: 15px;">💡 Multi-Tenant Isolation Feature:</b><br>
<span style="font-size: 13px; color: #e2e8f0; display: inline-block; margin-top: 8px; line-height: 1.6;">Every class, course coordinator, or administrator can register a custom User ID to instantiate a clean, completely independent cloud database schema.</span>
</div>
</div>""", unsafe_allow_html=True)
        
    with col2:
        st.markdown("<h2 style='text-align:center; color: #ffffff; font-weight: 900; margin-bottom: 20px; text-shadow: 0 0 10px rgba(255,255,255,0.2);'>🔐 Access Portal</h2>", unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["🔐 LOGIN", "📝 REGISTER NEW CLASS"])
        
        with tab1:
            with st.form("login_form"):
                l_user = st.text_input("User ID", placeholder="Enter User ID")
                l_pass = st.text_input("Password", type="password", placeholder="Enter Password")
                submitted = st.form_submit_button("SECURE LOGIN", type="primary", use_container_width=True)
                
                if submitted:
                    with engine.begin() as conn:
                        res = conn.execute(text("SELECT * FROM master_users WHERE username=:u AND password=:p"), {"u": l_user.strip(), "p": l_pass}).fetchone()
                    if res:
                        st.session_state.logged_in = True
                        st.session_state.current_user = l_user.strip()
                        st.rerun()
                    else:
                        st.error("❌ Invalid User ID or Password!")
                    
        with tab2:
            with st.form("register_form"):
                n_user = st.text_input("User ID", placeholder="Choose User ID (e.g., BCA_Sem1)")
                n_pass = st.text_input("Password", type="password", placeholder="Create Password")
                reg_submitted = st.form_submit_button("REGISTER ACCOUNT", type="primary", use_container_width=True)
                
                if reg_submitted:
                    if n_user and n_pass:
                        try:
                            with engine.begin() as conn:
                                conn.execute(text("INSERT INTO master_users (username, password) VALUES (:u, :p)"), {"u": n_user.strip(), "p": n_pass})
                            st.success(f"✅ Registered '{n_user}' successfully! Please switch to the Login tab.")
                        except Exception:
                            st.error("⚠️ This User ID already exists. Try another name.")
                    else:
                        st.error("Both fields are required.")
    st.stop()

# =========================================================================
# TENANT SPACE ISOLATION CONFIGURATION (AFTER LOGIN)
# =========================================================================
USER_ID = st.session_state.current_user

def get_safe_prefix(uid):
    return "".join(c for c in uid if c.isalnum() or c == '_').lower()

safe_uid = get_safe_prefix(USER_ID)
t_students = f"{safe_uid}_students"
t_subjects = f"{safe_uid}_subjects"
t_attendance = f"{safe_uid}_attendance"
t_settings = f"{safe_uid}_settings"
t_details = f"{safe_uid}_student_details"

def init_user_db():
    with engine.begin() as conn:
        conn.execute(text(f'CREATE TABLE IF NOT EXISTS {t_students} (id SERIAL PRIMARY KEY, reg_no TEXT UNIQUE, roll_no TEXT, name TEXT)'))
        conn.execute(text(f'CREATE TABLE IF NOT EXISTS {t_subjects} (id SERIAL PRIMARY KEY, subject_name TEXT UNIQUE)'))
        conn.execute(text(f'CREATE TABLE IF NOT EXISTS {t_attendance} (id SERIAL PRIMARY KEY, student_id INTEGER, subject_id INTEGER, date TEXT, status TEXT, UNIQUE(student_id, subject_id, date))'))
        conn.execute(text(f'CREATE TABLE IF NOT EXISTS {t_settings} (key TEXT PRIMARY KEY, value TEXT)'))
        conn.execute(text(f'''CREATE TABLE IF NOT EXISTS {t_details} (
            reg_no TEXT PRIMARY KEY,
            email TEXT,
            contact TEXT,
            parent_name TEXT,
            parent_contact TEXT,
            res_type TEXT,
            photo_data TEXT
        )'''))
        try:
            conn.execute(text(f'ALTER TABLE {t_details} ADD COLUMN IF NOT EXISTS photo_data TEXT'))
        except:
            pass
        
        res = conn.execute(text(f"SELECT COUNT(*) FROM {t_subjects}")).fetchone()[0]
        if res == 0:
            for sub in ['SAD', 'PST&PC', 'NT', 'BE', 'OS&UNIX LAB', 'PROG IN C LAB']:
                conn.execute(text(f"INSERT INTO {t_subjects} (subject_name) VALUES (:sub) ON CONFLICT DO NOTHING"), {"sub": sub})

init_user_db()

def get_student_details(reg_no):
    with engine.begin() as conn:
        res = conn.execute(text(f"SELECT email, contact, parent_name, parent_contact, res_type FROM {t_details} WHERE reg_no=:r"), {"r": reg_no}).fetchone()
    if res:
        return {
            "email": res[0] if res[0] else f"student@{reg_no.lower()}.ism.ac.in",
            "contact": res[1] if res[1] else "+91 85000 00000",
            "parent_name": res[2] if res[2] else "Parent / Guardian",
            "parent_contact": res[3] if res[3] else "+91 98000 00000",
            "res_type": res[4] if res[4] else "🏠 HOSTELER (Hostel Resident)"
        }
    return {
        "email": f"student@{reg_no.lower()}.ism.ac.in",
        "contact": "+91 85000 00000",
        "parent_name": "Parent / Guardian",
        "parent_contact": "+91 98000 00000",
        "res_type": "🏠 HOSTELER (Hostel Resident)"
    }

def get_setting(key, default_val):
    with engine.begin() as conn:
        res = conn.execute(text(f"SELECT value FROM {t_settings} WHERE key=:k"), {"k": key}).fetchone()
    return res[0] if res else default_val

def set_setting(key, value):
    with engine.begin() as conn:
        conn.execute(text(f"INSERT INTO {t_settings} (key, value) VALUES (:k, :v) ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value"), {"k": key, "v": value})

def get_college_logo():
    return get_setting('college_logo', '')

def get_subjects():
    with engine.begin() as conn:
        rows = conn.execute(text(f"SELECT subject_name FROM {t_subjects} ORDER BY subject_name")).fetchall()
    return [r[0] for r in rows] if rows else ["No Subjects Found"]

def get_student_photo_url(reg_no):
    reg_str = str(reg_no).strip()
    if reg_str.endswith('.0'): reg_str = reg_str[:-2]
    try:
        with engine.begin() as conn:
            res = conn.execute(text(f"SELECT photo_data FROM {t_details} WHERE reg_no=:r"), {"r": reg_str}).fetchone()
        if res and res[0]:
            return res[0]
    except:
        pass
    return "https://cdn-icons-png.flaticon.com/512/3135/3135715.png"

# --- HEADER SECTION ---
logo_b64_str = get_college_logo()
logo_html = ""
if logo_b64_str:
    logo_html = f"<img src='{logo_b64_str}' style='max-width:80px; max-height:80px; object-fit:contain; margin-right:15px; border-radius:8px;'>"

c_name = get_setting('college_name', 'INTERNATIONAL SCHOOL OF MANAGEMENT (ISM)')
c_sub = get_setting('app_subtitle', 'ATTENDANCE MANAGEMENT SYSTEM')
c_course = get_setting('course_name', 'BCA')
c_sec = get_setting('section_name', 'Semester 1')

st.markdown(f"""<div style="display:flex; align-items:center; background: #0f172a; padding: 14px 25px; border-radius: 14px; box-shadow: 0 8px 25px rgba(0,0,0,0.5); border-bottom: 4px solid #f59e0b; margin-bottom: 18px;">
{logo_html}
<div>
<h1 style="margin: 0; font-size: 26px; font-weight: 900; color: white;">{c_name}</h1>
<h3 style="margin: 3px 0 0 0; font-size: 15px; color: #fcd34d;">{c_sub} &nbsp;|&nbsp; {c_course} &nbsp;|&nbsp; {c_sec}</h3>
</div>
</div>""", unsafe_allow_html=True)

# --- SIDEBAR NAV WITH BIG LOGO & MULTI-COLORED MENU ITEMS ---
st.sidebar.markdown("""
<div class="sidebar-anim-container">
    <div class="sb-icon" style="left: 10%; animation-delay: 0s;">🎓</div>
    <div class="sb-icon" style="left: 55%; animation-delay: 4s;">🏆</div>
    <div class="sb-icon" style="left: 25%; animation-delay: 8s;">✨</div>
    <div class="sb-icon" style="left: 70%; animation-delay: 2s;">📚</div>
</div>
""", unsafe_allow_html=True)

if logo_b64_str:
    st.sidebar.markdown(f"<div style='text-align:center; margin-bottom:8px;'><img src='{logo_b64_str}' style='max-width:145px; max-height:145px; object-fit:contain; background:white; padding:6px; border-radius:50%; border:3.5px solid #38bdf8; box-shadow:0 0 20px rgba(56,189,248,0.8);'></div>", unsafe_allow_html=True)
else:
    st.sidebar.markdown("<div style='text-align:center; font-size:60px; margin-bottom:5px;'>🌳</div>", unsafe_allow_html=True)

st.sidebar.markdown(f"<h3 style='text-align:center; color:#ffffff; font-weight:bold; margin-top:0; margin-bottom:10px;'>👤 User: {USER_ID}</h3>", unsafe_allow_html=True)

menu = st.sidebar.radio("Navigate Pages:", [
    "📊 Dashboard", 
    "📝 Mark Attendance", 
    "📅 Attendance Table", 
    "📑 Monthly Compile Report", 
    "🧹 Reset / Clear Attendance", 
    "👥 Manage Students",
    "🏢 College Profile"
])

st.sidebar.markdown("<hr style='margin: 8px 0; border-color: rgba(255,255,255,0.2);'>", unsafe_allow_html=True)
if st.sidebar.button("🚪 LOGOUT FROM PORTAL", type="primary", use_container_width=True, key="logout_btn"):
    st.session_state.logged_in = False
    st.session_state.current_user = ""
    st.rerun()

if 'current_idx' not in st.session_state: st.session_state.current_idx = 0

# =========================================================================
# TAB 1: DASHBOARD
# =========================================================================
if menu == "📊 Dashboard":
    st.markdown("<h3 style='color:white;'>📈 Monthly Overview & Daily Status</h3>", unsafe_allow_html=True)
    
    col_a, col_b, col_c, col_d = st.columns(4)
    now = datetime.now()
    sel_month = col_a.selectbox("Month", list(calendar.month_name)[1:], index=now.month-1)
    sel_year = col_b.selectbox("Year", [now.year-1, now.year, now.year+1], index=1)
    sel_sub = col_c.selectbox("Subject", get_subjects())
    target_date = col_d.date_input("Select Date", date.today())
    
    month_num = list(calendar.month_name).index(sel_month)
    date_pattern = f"{sel_year}-{month_num:02d}-%"
    
    with engine.begin() as conn:
        total_students = conn.execute(text(f"SELECT COUNT(id) FROM {t_students}")).fetchone()[0] or 0
        sub_id_res = conn.execute(text(f"SELECT id FROM {t_subjects} WHERE subject_name=:s"), {"s": sel_sub}).fetchone()
        sub_id = sub_id_res[0] if sub_id_res else None
        
        tc_count = 0
        present_today = 0
        if sub_id:
            tc_count = conn.execute(text(f"SELECT COUNT(DISTINCT date) FROM {t_attendance} WHERE subject_id=:sid AND date LIKE :d"), {"sid": sub_id, "d": date_pattern}).fetchone()[0] or 0
            present_today = conn.execute(text(f"SELECT COUNT(date) FROM {t_attendance} WHERE subject_id=:sid AND date=:dt AND status='Present'"), {"sid": sub_id, "dt": str(target_date)}).fetchone()[0] or 0
    
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    
    def metric_card(title, value, border_color, bg_color, text_color):
        return f"""<div class="metric-card-animated" style="background: {bg_color}; border-radius: 14px; padding: 22px; text-align: center; border-top: 5px solid {border_color}; box-shadow: 0 8px 20px rgba(0,0,0,0.3);"><h4 style="margin:0; color:#475569; font-size:15px; font-weight:700;">{title}</h4><h2 style="margin:10px 0 0 0; color:{text_color}; font-size:34px; font-weight:900;">{value}</h2></div>"""
        
    c1.markdown(metric_card("Total Students", total_students, "#3b82f6", "#eff6ff", "#1e3a8a"), unsafe_allow_html=True)
    c2.markdown(metric_card("Classes Conducted", tc_count, "#8b5cf6", "#f5f3ff", "#4c1d95"), unsafe_allow_html=True)
    c3.markdown(metric_card("Selected Subject", sel_sub, "#10b981", "#ecfdf5", "#065f46"), unsafe_allow_html=True)
    c4.markdown(metric_card(f"Present on {target_date.strftime('%d %b')}", present_today, "#f59e0b", "#fffbeb", "#78350f"), unsafe_allow_html=True)

# =========================================================================
# TAB 2: MARK ATTENDANCE
# =========================================================================
elif menu == "📝 Mark Attendance":
    col_a, col_b, col_c, col_d = st.columns(4)
    now = datetime.now()
    sel_month = col_a.selectbox("Month", list(calendar.month_name)[1:], index=now.month-1)
    sel_year = col_b.selectbox("Year", [now.year-1, now.year, now.year+1], index=1)
    sel_sub = col_c.selectbox("Subject", get_subjects())
    target_date = col_d.date_input("Date", date.today())

    students_df = pd.read_sql(f"SELECT id, reg_no, roll_no, name FROM {t_students} ORDER BY CAST(roll_no AS INTEGER) ASC", engine)
    student_list = students_df.values.tolist() if not students_df.empty else []
    
    if student_list:
        if st.session_state.current_idx >= len(student_list): st.session_state.current_idx = len(student_list) - 1
        curr_student = student_list[st.session_state.current_idx]
        s_id, s_reg, s_roll, s_name = curr_student
        photo_url = get_student_photo_url(s_reg)
        
        st_info = get_student_details(s_reg)
        
        st.markdown("<hr style='margin: 10px 0;'>", unsafe_allow_html=True)
        
        col_prof, col_space, col_btn = st.columns([1.2, 0.1, 1.6])
        
        with col_prof:
            logo_img_tag = f"<img src='{logo_b64_str}' style='width:36px; height:36px; object-fit:contain; background:white; border-radius:50%; padding:2px;'>" if logo_b64_str else "<div style='font-size:24px;'>🌳</div>"
            profile_html = f"""<div class="metric-card-animated" style="background: #ffffff; padding: 12px; border-radius: 20px; box-shadow: 0 15px 35px rgba(0,0,0,0.5); max-width: 310px; margin: 0 auto; border: 3px solid #cbd5e1; position: relative;">
<div style="width: 45px; height: 8px; background: #0f172a; border-radius: 10px; margin: 0 auto 10px auto; border: 1.5px solid #cbd5e1;"></div>
<div style="background: linear-gradient(135deg, #fefce8 0%, #ffffff 50%, #f0fdf4 100%); border-radius: 14px; border: 1.5px solid #cbd5e1; overflow: hidden; position: relative; padding-bottom: 10px;">
<div style="background: linear-gradient(90deg, #15803d 0%, #166534 100%); padding: 8px 6px; display: flex; align-items: center; justify-content: center; gap: 8px; border-bottom: 2.5px solid #f59e0b;">
{logo_img_tag}
<div style="text-align: left; color: white; line-height: 1.1;">
<div style="font-size: 11px; font-weight: 900; letter-spacing: 0.3px;">INTERNATIONAL SCHOOL OF</div>
<div style="font-size: 12px; font-weight: 900; color: #fcd34d;">MANAGEMENT PATNA</div>
</div>
</div>
<div style="padding: 12px 10px 6px 10px; position: relative; display: flex; justify-content: center; align-items: center;">
<div style="position: relative;">
<img src='{photo_url}' style='width: 100px; height: 100px; border-radius: 50%; object-fit: cover; border: 3px solid #0284c7; box-shadow: 0 5px 15px rgba(2, 132, 199, 0.3); transition: transform 0.3s ease;' onmouseover='this.style.transform="scale(1.05)"' onmouseout='this.style.transform="scale(1)"'>
</div>
<div style="position: absolute; right: 15px; bottom: 12px; text-align: center;">
<div style="font-size: 18px;">🩸</div>
<div style="font-size: 11px; font-weight: 900; color: #dc2626;">A +ve</div>
</div>
</div>
<div style="text-align: center; padding: 0 10px;">
<h2 style="color: #0f172a; font-size: 18px; font-weight: 900; margin: 3px 0 1px 0;">{s_name}</h2>
<div style="color: #334155; font-size: 12px; font-weight: 800;">ROLL NO : {s_roll}</div>
<div style="color: #475569; font-size: 11px; font-weight: 700; margin-bottom: 6px;">REG NO : {s_reg}</div>
</div>
<div style="background: #15803d; color: white; font-size: 12px; font-weight: 900; padding: 4px 0; letter-spacing: 0.8px; margin: 5px 0; text-align: center;">
{c_course} - {c_sec}
</div>
<div style="text-align: center; margin: 6px 0 8px 0;">
<span style="background: linear-gradient(135deg, #1e3a8a 0%, #0284c7 100%); color: #ffffff; font-size: 10.5px; font-weight: 900; letter-spacing: 1px; padding: 4px 12px; border-radius: 20px; border: 1.5px solid #38bdf8; box-shadow: 0 3px 8px rgba(2, 132, 199, 0.35); display: inline-block;">
{st_info['res_type']}
</span>
</div>
<div style="text-align: left; padding: 0 14px; font-size: 10px; color: #334155; line-height: 1.7; font-weight: 700;">
<div style="border-bottom: 1px dashed #cbd5e1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;"><b>Email :</b> {st_info['email']}</div>
<div style="border-bottom: 1px dashed #cbd5e1;"><b>Contact :</b> {st_info['contact']}</div>
<div style="border-bottom: 1px dashed #cbd5e1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;"><b>Guardian :</b> {st_info['parent_name']} ({st_info['parent_contact']})</div>
</div>
<div style="display: flex; justify-content: space-between; align-items: flex-end; padding: 10px 14px 2px 14px; font-size: 10px; font-weight: 800; color: #475569;">
<div>Valid till : <b>2028</b></div>
<div style="text-align: center;">
<div style="font-family: cursive; font-size: 12px; color: #0f172a; margin-bottom: -4px;">Principal</div>
<div style="border-top: 1px solid #475569; padding-top: 1px;">Principal</div>
</div>
</div>
</div>
</div>"""
            st.markdown(profile_html, unsafe_allow_html=True)
            
        with col_btn:
            st.markdown("<h4 style='color:#fcd34d; font-weight:900; margin-bottom: 12px;'>⚡ Action Controls:</h4>", unsafe_allow_html=True)
            
            b1, b2 = st.columns(2)
            with b1:
                if st.button("🟢 MARK PRESENT (P)", key="present_btn", type="primary", use_container_width=True):
                    with engine.begin() as conn:
                        sub_id_res = conn.execute(text(f"SELECT id FROM {t_subjects} WHERE subject_name=:s"), {"s": sel_sub}).fetchone()
                        sub_id = sub_id_res[0] if sub_id_res else None
                        if sub_id:
                            conn.execute(text(f"""
                                INSERT INTO {t_attendance} (student_id, subject_id, date, status) 
                                VALUES (:sid, :subid, :dt, 'Present')
                                ON CONFLICT (student_id, subject_id, date) 
                                DO UPDATE SET status = 'Present'
                            """), {"sid": s_id, "subid": sub_id, "dt": str(target_date)})
                    st.toast(f"{s_name} Marked PRESENT", icon="🟢")
                    if st.session_state.current_idx < len(student_list) - 1: st.session_state.current_idx += 1
                    st.rerun()
            with b2:
                if st.button("🔴 MARK ABSENT (A)", key="absent_btn", type="secondary", use_container_width=True):
                    with engine.begin() as conn:
                        sub_id_res = conn.execute(text(f"SELECT id FROM {t_subjects} WHERE subject_name=:s"), {"s": sel_sub}).fetchone()
                        sub_id = sub_id_res[0] if sub_id_res else None
                        if sub_id:
                            conn.execute(text(f"""
                                INSERT INTO {t_attendance} (student_id, subject_id, date, status) 
                                VALUES (:sid, :subid, :dt, 'Absent')
                                ON CONFLICT (student_id, subject_id, date) 
                                DO UPDATE SET status = 'Absent'
                            """), {"sid": s_id, "subid": sub_id, "dt": str(target_date)})
                    st.toast(f"{s_name} Marked ABSENT", icon="🔴")
                    if st.session_state.current_idx < len(student_list) - 1: st.session_state.current_idx += 1
                    st.rerun()
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            st.markdown("<label style='color:#ffffff; font-size:15px; font-weight:900; text-shadow:0 0 10px rgba(56,189,248,0.6);'>🔍 Search Student Directly by Reg No:</label>", unsafe_allow_html=True)
            search_val = st.text_input("Search Reg No", placeholder="Type exact Registration Number here...", label_visibility="collapsed", key="reg_search_box")
            
            if search_val:
                found_idx = -1
                for idx, s_row in enumerate(student_list):
                    if search_val.strip().lower() in str(s_row[1]).strip().lower():
                        found_idx = idx
                        break
                if found_idx != -1 and found_idx != st.session_state.current_idx:
                    st.session_state.current_idx = found_idx
                    st.rerun()
                elif found_idx == -1:
                    st.caption("⚠️ Reg No not found.")

            st.markdown("<br>", unsafe_allow_html=True)
            student_options = [f"{s[1]} - {s[3]}" for s in student_list]
            selected_student = st.selectbox("🔍 Quick Jump to Student", student_options, index=st.session_state.current_idx)
            if student_options.index(selected_student) != st.session_state.current_idx:
                st.session_state.current_idx = student_options.index(selected_student)
                st.rerun()
                
            st.markdown("<br>", unsafe_allow_html=True)
            n1, n2 = st.columns(2)
            if n1.button("◀ PREVIOUS", use_container_width=True):
                if st.session_state.current_idx > 0: st.session_state.current_idx -= 1; st.rerun()
            if n2.button("NEXT ▶", use_container_width=True):
                if st.session_state.current_idx < len(student_list) - 1: st.session_state.current_idx += 1; st.rerun()
                
    else:
        st.warning("No students available. Go to Manage Students to import records.")

# =========================================================================
# TAB 3: ATTENDANCE TABLE
# =========================================================================
elif menu == "📅 Attendance Table":
    st.markdown("<h3 style='color:white;'>📅 Monthly Register</h3>", unsafe_allow_html=True)
    
    c_m, c_y, c_s = st.columns(3)
    now = datetime.now()
    sel_month = c_m.selectbox("Select Month", list(calendar.month_name)[1:], index=now.month-1)
    sel_year = c_y.selectbox("Select Year", [now.year-1, now.year, now.year+1], index=1)
    sel_sub = c_s.selectbox("Select Subject", get_subjects())
    
    month_num = list(calendar.month_name).index(sel_month)
    date_pattern = f"{sel_year}-{month_num:02d}-%"
    
    students_df = pd.read_sql(f"SELECT id, reg_no, roll_no, name FROM {t_students} ORDER BY CAST(roll_no AS INTEGER) ASC", engine)
    
    if not students_df.empty:
        num_days = calendar.monthrange(sel_year, month_num)[1]
        with engine.begin() as conn:
            sub_id_res = conn.execute(text(f"SELECT id FROM {t_subjects} WHERE subject_name=:s"), {"s": sel_sub}).fetchone()
            sub_id = sub_id_res[0] if sub_id_res else None
            
            att_records = []
            if sub_id:
                att_records = conn.execute(text(f"""
                    SELECT s.reg_no, a.date, a.status FROM {t_attendance} a 
                    JOIN {t_students} s ON a.student_id = s.id
                    WHERE a.subject_id = :sid AND a.date LIKE :d
                """), {"sid": sub_id, "d": date_pattern}).fetchall()
                
                tc_count = conn.execute(text(f"SELECT COUNT(DISTINCT date) FROM {t_attendance} WHERE subject_id=:sid AND date LIKE :d"), {"sid": sub_id, "d": date_pattern}).fetchone()[0] or 0
            else:
                tc_count = 0
                
        att_map = {}
        for r_no, d_str, stat in att_records:
            try:
                day_idx = int(d_str.split('-')[2])
                if r_no not in att_map: att_map[r_no] = {}
                att_map[r_no][day_idx] = 'P' if stat == 'Present' else 'A'
            except: pass
            
        html_grid = '<div class="excel-table-container"><table class="excel-table">'
        html_grid += '<tr><th class="sticky-col-1">Reg No</th><th class="sticky-col-2">Roll</th><th class="sticky-col-3" style="text-align:left;">Student Name</th>'
        for d in range(1, num_days + 1): html_grid += f'<th>{d}</th>'
        html_grid += '<th>%</th></tr>'
        
        row_counter = 0
        for idx, row in students_df.iterrows():
            row_class = "row-even" if row_counter % 2 == 0 else "row-odd"
            row_counter += 1
            html_grid += f'<tr class="{row_class}">'
            
            html_grid += f'<td class="sticky-col-1">{row["reg_no"]}</td>'
            html_grid += f'<td class="sticky-col-2">{row["roll_no"]}</td>'
            html_grid += f'<td class="sticky-col-3" style="text-align: left !important;">{row["name"]}</td>'
            
            total_p = 0
            s_reg_str = row['reg_no']
            for d in range(1, num_days + 1):
                status_char = att_map.get(s_reg_str, {}).get(d, "")
                if status_char == 'P':
                    total_p += 1
                    html_grid += '<td class="status-p">P</td>'
                elif status_char == 'A':
                    html_grid += '<td class="status-a">A</td>'
                else:
                    html_grid += '<td></td>'
                    
            pct = (total_p / tc_count * 100) if tc_count > 0 else 0
            html_grid += f'<td style="color:#0f172a !important; font-weight:bold;">{pct:.0f}%</td></tr>'
            
        html_grid += '</table></div>'
        st.markdown(html_grid, unsafe_allow_html=True)
    else:
        st.info("No data found. Please add records.")

# =========================================================================
# TAB 4: 📑 MONTHLY COMPILE REPORT
# =========================================================================
elif menu == "📑 Monthly Compile Report":
    st.markdown("<h3 style='color:white;'>📑 Consolidated Monthly Attendance & Percentage Report</h3>", unsafe_allow_html=True)
    
    c_m, c_y = st.columns(2)
    now = datetime.now()
    sel_month = c_m.selectbox("Select Month for Report", list(calendar.month_name)[1:], index=now.month-1)
    sel_year = c_y.selectbox("Select Year for Report", [now.year-1, now.year, now.year+1], index=1)
    
    month_num = list(calendar.month_name).index(sel_month)
    date_pattern = f"{sel_year}-{month_num:02d}-%"
    
    students_df = pd.read_sql(f"SELECT id, reg_no, roll_no, name FROM {t_students} ORDER BY CAST(roll_no AS INTEGER) ASC", engine)
    subjects = get_subjects()
    
    if not students_df.empty and subjects and subjects[0] != "No Subjects Found":
        sub_map = {}
        sub_total_classes = {}
        with engine.begin() as conn:
            for sub in subjects:
                res = conn.execute(text(f"SELECT id FROM {t_subjects} WHERE subject_name=:s"), {"s": sub}).fetchone()
                if res:
                    sub_id = res[0]
                    sub_map[sub] = sub_id
                    cnt = conn.execute(text(f"SELECT COUNT(DISTINCT date) FROM {t_attendance} WHERE subject_id=:sid AND date LIKE :d"), {"sid": sub_id, "d": date_pattern}).fetchone()[0] or 0
                    sub_total_classes[sub] = cnt
                    
            att_rows = conn.execute(text(f"""
                SELECT student_id, subject_id, COUNT(*) FROM {t_attendance} 
                WHERE status='Present' AND date LIKE :d 
                GROUP BY student_id, subject_id
            """), {"d": date_pattern}).fetchall()
            
        present_map = {}
        for s_id, sub_id, cnt in att_rows:
            present_map[(s_id, sub_id)] = cnt
            
        report_data = []
        for idx, row in students_df.iterrows():
            st_id = row['id']
            row_dict = {
                "Reg No": row['reg_no'],
                "Roll No": row['roll_no'],
                "Student Name": row['name']
            }
            total_p_all = 0
            total_c_all = 0
            
            for sub in subjects:
                sub_id = sub_map.get(sub)
                tot_c = sub_total_classes.get(sub, 0)
                tot_p = present_map.get((st_id, sub_id), 0)
                total_p_all += tot_p
                total_c_all += tot_c
                pct = (tot_p / tot_c * 100) if tot_c > 0 else 0
                row_dict[f"{sub} (P/T)"] = f"{tot_p}/{tot_c}"
                row_dict[f"{sub} (%)"] = f"{pct:.0f}%"
                
            overall_pct = (total_p_all / total_c_all * 100) if total_c_all > 0 else 0
            row_dict["Total Present"] = total_p_all
            row_dict["Total Classes"] = total_c_all
            row_dict["Overall %"] = f"{overall_pct:.1f}%"
            report_data.append(row_dict)
            
        report_df = pd.DataFrame(report_data)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        html_report = '<div class="excel-table-container"><table class="excel-table"><tr>'
        for col_idx, col_name in enumerate(report_df.columns):
            if col_idx == 0: html_report += f'<th class="sticky-col-1">{col_name}</th>'
            elif col_idx == 1: html_report += f'<th class="sticky-col-2">{col_name}</th>'
            elif col_idx == 2: html_report += f'<th class="sticky-col-3" style="text-align:left;">{col_name}</th>'
            else: html_report += f'<th>{col_name}</th>'
        html_report += '</tr>'
        
        for r_idx, r_val in report_df.iterrows():
            r_class = "row-even" if r_idx % 2 == 0 else "row-odd"
            html_report += f'<tr class="{r_class}">'
            for col_idx, val in enumerate(r_val.values):
                val_str = str(val)
                if col_idx == 0: html_report += f'<td class="sticky-col-1">{val_str}</td>'
                elif col_idx == 1: html_report += f'<td class="sticky-col-2">{val_str}</td>'
                elif col_idx == 2: html_report += f'<td class="sticky-col-3" style="text-align:left !important;">{val_str}</td>'
                elif "%" in str(report_df.columns[col_idx]) or col_idx == len(r_val.values)-1:
                    html_report += f'<td style="color:#0284c7 !important; font-weight:900 !important; background-color:rgba(56,189,248,0.18) !important;">{val_str}</td>'
                else: html_report += f'<td>{val_str}</td>'
            html_report += '</tr>'
        html_report += '</table></div>'
        st.markdown(html_report, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        c_ex, c_pdf = st.columns(2)
        
        excel_buf = io.BytesIO()
        with pd.ExcelWriter(excel_buf, engine='openpyxl') as writer:
            report_df.to_excel(writer, index=False, sheet_name=f"{sel_month}_{sel_year}")
        c_ex.download_button(
            label="📊 DOWNLOAD EXCEL REPORT (.XLSX)",
            data=excel_buf.getvalue(),
            file_name=f"Attendance_Report_{sel_month}_{sel_year}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
            use_container_width=True
        )
        
        try:
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.platypus import SimpleDocTemplate, Table as RLTable, TableStyle, Paragraph, Spacer
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            
            pdf_buf = io.BytesIO()
            doc = SimpleDocTemplate(pdf_buf, pagesize=landscape(A4), rightMargin=15, leftMargin=15, topMargin=15, bottomMargin=15)
            elements = []
            styles = getSampleStyleSheet()
            
            title_style = ParagraphStyle('HeaderTitle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=15, textColor=colors.HexColor('#0f172a'), alignment=1)
            sub_style = ParagraphStyle('HeaderSub', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, textColor=colors.HexColor('#d97706'), alignment=1)
            
            elements.append(Paragraph(f"{c_name}", title_style))
            elements.append(Paragraph(f"CONSOLIDATED ATTENDANCE REPORT — {sel_month.upper()} {sel_year} | {c_course} | {c_sec}", sub_style))
            elements.append(Spacer(1, 12))
            
            headers = list(report_df.columns)
            table_data = [headers]
            for _, r_val in report_df.iterrows():
                table_data.append([str(v) for v in r_val.values])
                
            col_count = len(headers)
            avail_w = 790
            col_w = max(40, avail_w / col_count) if col_count > 0 else 50
            
            t = RLTable(table_data, colWidths=[col_w]*col_count, repeatRows=1)
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f172a')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8fafc')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 7),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f1f5f9')])
            ]))
            elements.append(t)
            doc.build(elements)
            
            c_pdf.download_button(
                label="📥 DOWNLOAD PDF REPORT (.PDF)",
                data=pdf_buf.getvalue(),
                file_name=f"Attendance_Report_{sel_month}_{sel_year}.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )
        except ImportError:
            c_pdf.info("💡 To enable direct .PDF downloads, run: pip install reportlab")
            
    else:
        st.info("No records or subjects found for the selected period.")

# =========================================================================
# TAB 5: 🧹 RESET / CLEAR ATTENDANCE
# =========================================================================
elif menu == "🧹 Reset / Clear Attendance":
    st.markdown("<h3 style='color:white;'>🧹 Reset / Clear Attendance Logs (Student & Class Level)</h3>", unsafe_allow_html=True)
    
    with st.form("sidebar_reset_att_form"):
        r_type = st.radio("Select Reset Scope:", [
            "👤 Single Student Reset (By Reg No & Subject)",
            "🏫 Entire Class Bulk Reset (All Students for Selected Subject)",
            "📅 Specific Date Reset (Clear Attendance Marked on a Wrong Date)"
        ], horizontal=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        rc1, rc2, rc3 = st.columns(3)
        
        students_df = pd.read_sql(f"SELECT reg_no, name FROM {t_students} ORDER BY name ASC", engine)
        
        st_opts = [f"{r['reg_no']} - {r['name']}" for _, r in students_df.iterrows()]
        sel_reset_st = rc1.selectbox("Select Student (For Single Student Reset)", ["--- Select Student ---"] + st_opts)
        
        clr_sub = rc2.selectbox("Select Subject", ["All Subjects"] + get_subjects())
        clr_date = rc3.date_input("Select Date (For Date Reset)", date.today())
        
        if st.form_submit_button("⚠️ Execute Purge / Reset Records", type="primary"):
            with engine.begin() as conn:
                if "Single Student" in r_type:
                    if sel_reset_st != "--- Select Student ---":
                        clr_reg = sel_reset_st.split(" - ")[0].strip()
                        s_res = conn.execute(text(f"SELECT id FROM {t_students} WHERE reg_no=:r"), {"r": clr_reg}).fetchone()
                        if s_res:
                            s_id = s_res[0]
                            if clr_sub == "All Subjects":
                                res_del = conn.execute(text(f"DELETE FROM {t_attendance} WHERE student_id=:sid"), {"sid": s_id})
                            else:
                                sub_res = conn.execute(text(f"SELECT id FROM {t_subjects} WHERE subject_name=:s"), {"s": clr_sub}).fetchone()
                                if sub_res:
                                    res_del = conn.execute(text(f"DELETE FROM {t_attendance} WHERE student_id=:sid AND subject_id=:subid"), {"sid": s_id, "subid": sub_res[0]})
                            st.success(f"✅ Purged attendance logs for Student Reg No: {clr_reg}.")
                        else: st.error("❌ Student Reg No not found.")
                    else: st.error("⚠️ Please select a Student from the dropdown first.")
                    
                elif "Entire Class" in r_type:
                    if clr_sub == "All Subjects":
                        conn.execute(text(f"DELETE FROM {t_attendance}"))
                        st.warning("🚨 Wiped ALL attendance logs across ALL subjects.")
                    else:
                        sub_res = conn.execute(text(f"SELECT id FROM {t_subjects} WHERE subject_name=:s"), {"s": clr_sub}).fetchone()
                        if sub_res:
                            conn.execute(text(f"DELETE FROM {t_attendance} WHERE subject_id=:subid"), {"subid": sub_res[0]})
                            st.success(f"✅ Bulk reset complete! Purged attendance logs for entire class in subject '{clr_sub}'.")
                        
                elif "Specific Date" in r_type:
                    target_d_str = str(clr_date)
                    if clr_sub == "All Subjects":
                        conn.execute(text(f"DELETE FROM {t_attendance} WHERE date=:dt"), {"dt": target_d_str})
                    else:
                        sub_res = conn.execute(text(f"SELECT id FROM {t_subjects} WHERE subject_name=:s"), {"s": clr_sub}).fetchone()
                        if sub_res:
                            conn.execute(text(f"DELETE FROM {t_attendance} WHERE date=:dt AND subject_id=:subid"), {"dt": target_d_str, "subid": sub_res[0]})
                    st.success(f"✅ Deleted attendance logs recorded on date {target_d_str}.")

# =========================================================================
# TAB 6: MANAGE STUDENTS
# =========================================================================
elif menu == "👥 Manage Students":
    st.markdown("<h3 style='color:white;'>👥 Database Management</h3>", unsafe_allow_html=True)
    
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("<h4 style='color:white;'>➕ Add New Student</h4>", unsafe_allow_html=True)
        with st.form("add_student_form"):
            new_reg = st.text_input("Registration No")
            new_roll = st.text_input("Roll No")
            new_name = st.text_input("Full Name")
            if st.form_submit_button("Save Student", type="primary"):
                if new_reg and new_name:
                    try:
                        with engine.begin() as conn:
                            conn.execute(text(f"INSERT INTO {t_students} (reg_no, roll_no, name) VALUES (:r, :ro, :n)"), {"r": new_reg.strip(), "ro": new_roll.strip(), "n": new_name.strip()})
                        st.success("Student added successfully!")
                    except Exception:
                        st.error("⚠️ Student with this Reg No already exists.")
                else: st.error("Reg No and Name are required.")

    with c2:
        st.markdown("<h4 style='color:white;'>🗑️ Delete Student</h4>", unsafe_allow_html=True)
        with st.form("delete_student_form"):
            del_reg = st.text_input("Enter Reg No to Delete")
            if st.form_submit_button("Delete Student", type="primary"):
                if del_reg:
                    with engine.begin() as conn:
                        res_del = conn.execute(text(f"DELETE FROM {t_students} WHERE reg_no=:r"), {"r": del_reg.strip()})
                        if res_del.rowcount > 0: st.success("Record deleted.")
                        else: st.warning("Record not found.")

    st.markdown("<br>", unsafe_allow_html=True)
    c3, c4 = st.columns(2)
    with c3:
        st.markdown("<h4 style='color:white;'>📥 Bulk Import (Excel/CSV)</h4>", unsafe_allow_html=True)
        with st.form("bulk_import_form"):
            uploaded_file = st.file_uploader("Upload File", type=["csv", "xlsx"])
            if st.form_submit_button("Import Data", type="primary"):
                if uploaded_file is not None:
                    try:
                        if uploaded_file.name.endswith('.csv'): df_raw = pd.read_csv(uploaded_file)
                        else: df_raw = pd.read_excel(uploaded_file)
                        if len(df_raw.columns) >= 3:
                            df_clean = df_raw.iloc[:, :3].copy()
                            df_clean.columns = ['reg_no', 'roll_no', 'name']
                            df_clean = df_clean.dropna(subset=['reg_no', 'name'])
                            with engine.begin() as conn:
                                for _, row in df_clean.iterrows():
                                    reg = str(row['reg_no']).strip()
                                    if reg.endswith('.0'): reg = reg[:-2]
                                    roll = str(row['roll_no']).strip()
                                    if roll.endswith('.0'): roll = roll[:-2]
                                    name = str(row['name']).strip()
                                    if reg and name and reg.lower() != 'nan':
                                        conn.execute(text(f"INSERT INTO {t_students} (reg_no, roll_no, name) VALUES (:r, :ro, :n) ON CONFLICT (reg_no) DO NOTHING"), {"r": reg, "ro": roll, "n": name})
                            st.success("Imported successfully!")
                    except Exception: st.error("Error reading file.")
                else:
                    st.warning("Please select a file first.")

    with c4:
        st.markdown("<h4 style='color:white;'>📸 Upload Photo & Student Profile Details (Cloud Secured)</h4>", unsafe_allow_html=True)
        
        st_list_db = pd.read_sql(f"SELECT reg_no, name FROM {t_students} ORDER BY name ASC", engine)
        st_dropdown_opts = [f"{r['reg_no']} - {r['name']}" for _, r in st_list_db.iterrows()]
        
        with st.form("photo_upload_form"):
            st.markdown("<div style='color:#fcd34d; font-size:14px; font-weight:800;'>📌 Select Existing Student (Or type Reg No manually below):</div>", unsafe_allow_html=True)
            sel_student_drop = st.selectbox("Select Student", ["--- Select From List ---"] + st_dropdown_opts, label_visibility="collapsed")
            reg_input = st.text_input("Or Type Student Reg No Manually", placeholder="e.g. 25303313001")
            
            photo_file = st.file_uploader("Select New Photo (JPG, PNG)", type=["jpg", "png", "jpeg", "webp"])
            
            email_input = st.text_input("Email ID", placeholder="student@ism.ac.in")
            contact_input = st.text_input("Student Contact No", placeholder="+91 85000 00000")
            p_name_input = st.text_input("Parent / Guardian Name", placeholder="Parent Name")
            p_contact_input = st.text_input("Parent Contact No", placeholder="+91 98000 00000")
            
            st.markdown("<div style='color:#fcd34d; font-size:15px; font-weight:900; margin-top:8px;'>📌 Select Student Residence Type:</div>", unsafe_allow_html=True)
            res_input = st.radio("Residence Type", ["🏠 HOSTELER (Hostel Resident)", "🚌 DAY SCHOLAR (Regular / Up-Down)"], horizontal=True, label_visibility="collapsed")
            
            if st.form_submit_button("Save Complete Profile & Cloud Photo", type="primary"):
                target_reg = ""
                if sel_student_drop != "--- Select From List ---":
                    target_reg = sel_student_drop.split(" - ")[0].strip()
                elif reg_input:
                    target_reg = reg_input.strip()
                    
                if target_reg:
                    encoded_img = None
                    if photo_file:
                        ext = photo_file.name.split('.')[-1].lower()
                        encoded_img = f"data:image/{ext};base64,{base64.b64encode(photo_file.getbuffer()).decode('utf-8')}"
                    
                    with engine.begin() as conn:
                        if encoded_img:
                            conn.execute(text(f"""
                                INSERT INTO {t_details} (reg_no, email, contact, parent_name, parent_contact, res_type, photo_data) 
                                VALUES (:r, :e, :c, :pn, :pc, :rt, :pd)
                                ON CONFLICT (reg_no) 
                                DO UPDATE SET email = EXCLUDED.email, contact = EXCLUDED.contact, parent_name = EXCLUDED.parent_name, parent_contact = EXCLUDED.parent_contact, res_type = EXCLUDED.res_type, photo_data = EXCLUDED.photo_data
                            """), {"r": target_reg, "e": email_input.strip(), "c": contact_input.strip(), "pn": p_name_input.strip(), "pc": p_contact_input.strip(), "rt": res_input, "pd": encoded_img})
                        else:
                            conn.execute(text(f"""
                                INSERT INTO {t_details} (reg_no, email, contact, parent_name, parent_contact, res_type) 
                                VALUES (:r, :e, :c, :pn, :pc, :rt)
                                ON CONFLICT (reg_no) 
                                DO UPDATE SET email = EXCLUDED.email, contact = EXCLUDED.contact, parent_name = EXCLUDED.parent_name, parent_contact = EXCLUDED.parent_contact, res_type = EXCLUDED.res_type
                            """), {"r": target_reg, "e": email_input.strip(), "c": contact_input.strip(), "pn": p_name_input.strip(), "pc": p_contact_input.strip(), "rt": res_input})
                    
                    st.success(f"✅ Complete profile & cloud photo permanently locked for Reg No: {target_reg}!")
                    st.rerun()
                else: 
                    st.error("⚠️ Please select a student from the list or enter Reg No.")

# =========================================================================
# TAB 7: COLLEGE PROFILE SETTINGS
# =========================================================================
elif menu == "🏢 College Profile":
    st.markdown("<h3 style='color:white;'>🏢 Core Settings</h3>", unsafe_allow_html=True)
    
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("<h4 style='color:white;'>🏫 Institutional Config</h4>", unsafe_allow_html=True)
        with st.form("college_profile_form"):
            new_c_name = st.text_input("College Name", get_setting('college_name', 'INTERNATIONAL SCHOOL OF MANAGEMENT (ISM)'))
            new_c_sub = st.text_input("Subtitle", get_setting('app_subtitle', 'ATTENDANCE MANAGEMENT SYSTEM'))
            new_course = st.text_input("Course", get_setting('course_name', 'BCA'))
            new_sec = st.text_input("Semester", get_setting('section_name', 'Semester 1'))
            if st.form_submit_button("Save Metadata", type="primary"):
                set_setting('college_name', new_c_name); set_setting('app_subtitle', new_c_sub)
                set_setting('course_name', new_course); set_setting('section_name', new_sec)
                st.success("Saved!")
                st.rerun()

    with c2:
        st.markdown("<h4 style='color:white;'>🔐 Security Access</h4>", unsafe_allow_html=True)
        with st.form("login_creds_form"):
            new_admin_pass = st.text_input(f"New Password for {USER_ID}", type="password")
            if st.form_submit_button("Update Password", type="primary"):
                if new_admin_pass:
                    with engine.begin() as conn:
                        conn.execute(text("UPDATE master_users SET password=:p WHERE username=:u"), {"p": new_admin_pass, "u": USER_ID})
                    st.success("Updated safely.")
                else: st.error("Cannot be empty.")
        
    st.markdown("<br>", unsafe_allow_html=True)
    c3, c4 = st.columns(2)
    with c3:
        st.markdown("<h4 style='color:white;'>📚 Add Subject</h4>", unsafe_allow_html=True)
        with st.form("add_sub_form"):
            n_sub = st.text_input("Subject Name")
            if st.form_submit_button("Add Subject", type="primary"):
                if n_sub:
                    with engine.begin() as conn:
                        conn.execute(text(f"INSERT INTO {t_subjects} (subject_name) VALUES (:s) ON CONFLICT DO NOTHING"), {"s": n_sub.strip()})
                    st.success("Added!")
                    st.rerun()
        
    with c4:
        st.markdown("<h4 style='color:white;'>🖼️ College Logo (Cloud Secured)</h4>", unsafe_allow_html=True)
        with st.form("logo_form"):
            logo_file_new = st.file_uploader("Select PNG/JPG", type=["png", "jpg", "jpeg"])
            if st.form_submit_button("Upload Logo to Cloud", type="primary"):
                if logo_file_new:
                    ext = logo_file_new.name.split('.')[-1].lower()
                    logo_b64_val = f"data:image/{ext};base64,{base64.b64encode(logo_file_new.getbuffer()).decode('utf-8')}"
                    set_setting('college_logo', logo_b64_val)
                    st.success("Logo permanently saved to cloud database!")
                    st.rerun()
                else: st.error("No file selected.")
        
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<h4 style='color:white;'>🗑️ Delete Subject</h4>", unsafe_allow_html=True)
    with st.form("del_sub_form"):
        d_sub = st.selectbox("Select Subject", get_subjects())
        if st.form_submit_button("Delete Subject", type="primary"):
            if d_sub:
                with engine.begin() as conn:
                    conn.execute(text(f"DELETE FROM {t_subjects} WHERE subject_name=:s"), {"s": d_sub})
                st.success("Removed.")
                st.rerun()