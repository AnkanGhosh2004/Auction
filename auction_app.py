import streamlit as st
import pandas as pd
import os
import base64

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="RCT Auction 2026", 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# --- CONFIG & PATHS ---
CSV_PATH = "data/registrations.csv"
RESULT_PATH = "data/auction_results.csv"
IMAGE_FOLDER = "assets/images"
LOGO_PATH = "assets/logo.jpeg"

TEAM_PURSE_DEFAULT = {
    "MI WARRIORS": 5000,
    "THUNDER WOLVES": 5000,
    "DOMINATORS": 5000,
    "KOLKATA WARRIORS": 5000,
    "MULTIVERSE DYNASTY": 5000,
}

# --- SCROLL-KILLING COMPACT CSS SUITE ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;900&display=swap');
    
    /* 1. Global Viewport Constraints */
    html, body, [data-testid="stAppViewContainer"], [data-testid="stMainSpaceContainer"] {
        font-family: 'Inter', sans-serif;
        background-color: #0E1117;
        color: #F0F2F6;
        overflow: hidden !important; /* Hard-lock view to prevent all scrolling */
        height: 100vh !important;
    }
    
    header[data-testid="stHeader"] {
        background-color: rgba(0,0,0,0) !important;
        height: 0px !important;
    }
    
    .block-container {
        padding-top: 0rem !important;
        padding-bottom: 0rem !important;
        max-width: 98% !important;
        height: 100vh;
        display: flex;
        flex-direction: column;
    }

    /* 2. Compact Centered Header */
    .header-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        background: linear-gradient(135deg, #1E1E2F 0%, #11111E 100%);
        padding: 8px 15px;
        border-radius: 12px;
        margin-top: 5px;
        margin-bottom: 10px;
        border: 1px solid #2D2D44;
        box-shadow: 0 4px 15px rgba(0,0,0,0.4);
        flex-shrink: 0;
    }
    .header-logo-container {
        margin-bottom: 2px;
    }
    .header-logo-container img {
        border-radius: 50%;
        border: 2px solid #FFD700;
    }
    .header-text h1 {
        font-size: 2.35rem !important;
        font-weight: 900 !important;
        background: linear-gradient(45deg, #FFD700, #FFA500);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 !important;
        line-height: 1.1;
        letter-spacing: 1px;
    }
    .header-text h3 {
        font-size: 1rem !important;
        color: #A0A0B8 !important;
        margin: 2px 0 0 0 !important;
        font-weight: 400;
        letter-spacing: 2px;
    }

    /* 3. Streamlined Dynamic Cards */
    
    .player-name {
        font-size: 3.5rem !important;
        font-weight: 900 !important;
        color: #FFFFFF;
        line-height: 1.1;
        margin: 2px 0 !important;
        letter-spacing: -1px;
    }

    .player-title-row {
        display: flex;
        align-items: center;
        gap: 16px;
        flex-wrap: wrap;
        margin: 2px 0 8px;
    }
    
    .cat-badge {
        display: inline-block;
        background: rgba(255, 215, 0, 0.15);
        color: #FFD700;
        padding: 7px 14px;
        border-radius: 50px;
        font-weight: 800;
        font-size: 1rem;
        border: 1px solid rgba(255, 215, 0, 0.3);
        text-transform: uppercase;
        width: fit-content;
    }
    
    /* 4. Compressed Price Display Panel */
    .price-box-container {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 22px;
        margin: 14px 0 24px;
    }
    .price-card {
        min-height: 145px;
        padding: 28px 18px; 
        border-radius: 10px;
        text-align: center;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .price-card.base {
        background: rgba(25, 135, 84, 0.12);
        border: 1px solid rgba(25, 135, 84, 0.25);
    }
    .price-card.current {
        background: rgba(13, 110, 253, 0.18);
        border: 1px solid rgba(13, 110, 253, 0.4);
        box-shadow: 0 0 15px rgba(13, 110, 253, 0.2);
    }
    .price-label {
        font-size: 1.15rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: #A0A0B8;
        margin-bottom: 12px;
    }
    .price-value {
        font-size: 4.8rem; 
        font-weight: 900;
        line-height: 1;
    }
    .price-card.base .price-value { color: #2ecc71; }
    .price-card.current .price-value { color: #38b6ff; }

    /* 5. Fluid Responsive Image Frame */
    .clean-image-frame {
        box-shadow: 0 10px 30px rgba(0,0,0,0.6); 
        border-radius: 16px; 
        overflow: hidden; 
        height: 72vh; /* Synchronized to match text panel perfectly */
        display: flex; 
        justify-content: center; 
        align-items: center; 
        background-color: #161624;
        border: 1px solid #2A2A40;
    }
    .clean-image-frame img {
        max-width: 100%;
        max-height: 100%;
        object-fit: contain;
    }

    /* 6. Button Interface Refinements */
    div.stButton > button {
        border-radius: 8px !important;
        font-weight: 700 !important;
        font-size: 1.55rem !important;
        min-height: 100px !important;
        padding: 18px 18px !important; 
    }
    div.stButton > button p,
    div.stButton > button span {
        font-size: 1.55rem !important;
        font-weight: 800 !important;
    }
    div[data-testid="stVerticalBlock"] > div:has(.sold-button-marker) + div div.stButton > button {
        background-color: #ff4b4b !important;
        border-color: #ff4b4b !important;
        color: #ffffff !important;
    }
    div[data-testid="stVerticalBlock"] > div:has(.sold-button-marker) + div div.stButton > button p {
        color: #ffffff !important;
    }
    div[data-testid="stVerticalBlock"] > div:has(.skip-button-marker) + div div.stButton > button {
        background-color: #ffd43b !important;
        border-color: #ffd43b !important;
        color: #111827 !important;
    }
    div[data-testid="stVerticalBlock"] > div:has(.skip-button-marker) + div div.stButton > button p {
        color: #111827 !important;
    }
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        min-height: 100px !important;
        border-radius: 8px !important;
    }
    div[data-testid="stSelectbox"] div[data-baseweb="select"] span {
        font-size: 1.9rem !important;
        font-weight: 900 !important;
    }
    div[data-testid="stSelectbox"] div[data-baseweb="select"] div {
        font-size: 1.9rem !important;
        font-weight: 900 !important;
    }
    div[data-testid="stSelectbox"] svg {
        width: 22px !important;
        height: 22px !important;
    }
    hr {
        margin: 18px 0 !important;
        border-color: #2A2A40 !important;
    }
    div[data-testid="stSidebar"] {
        background-color: #0B0C10 !important;
        border-right: 1px solid #1F232D;
    }
</style>
""", unsafe_allow_html=True)

# --- DATA STORAGE ENGINE ---
def load_data():
    if os.path.exists(CSV_PATH):
        df = pd.read_csv(CSV_PATH)
        df.columns = df.columns.str.strip()
        if "Auction Status" not in df.columns:
            df["Auction Status"] = "Available"
            df.to_csv(CSV_PATH, index=False)
        return df
    else:
        return pd.DataFrame(columns=["Full Name", "Class Roll Number", "BASE PRICE", "Playing Category", "Auction Status"])

df = load_data()

NAME_COL = "Full Name"
ROLL_COL = "Class Roll Number"
PRICE_COL = "BASE PRICE"
CATEGORY_COL = "Playing Category"
STATUS_COL = "Auction Status"

if "sold" not in st.session_state:
    if os.path.exists(RESULT_PATH) and os.path.getsize(RESULT_PATH) > 0:
        try:
            st.session_state.sold = pd.read_csv(RESULT_PATH).to_dict(orient="records")
        except Exception:
            st.session_state.sold = []
    else:
        st.session_state.sold = []

if "unsold" not in st.session_state:
    st.session_state.unsold = df[df[STATUS_COL] == "Skipped"].to_dict(orient="records")
if "current" not in st.session_state: st.session_state.current = None
if "bid" not in st.session_state: st.session_state.bid = 0

if "purse" not in st.session_state:
    st.session_state.purse = TEAM_PURSE_DEFAULT.copy()
    for record in st.session_state.sold:
        tm = record.get("Team")
        prc = record.get("Price", 0)
        if tm in st.session_state.purse:
            st.session_state.purse[tm] -= int(prc)

def get_img(roll):
    roll = str(roll).strip().lower()
    if not os.path.exists(IMAGE_FOLDER):
        return None
    for f in os.listdir(IMAGE_FOLDER):
        if os.path.splitext(f)[0].strip().lower() == roll:
            return os.path.join(IMAGE_FOLDER, f)
    return None

def inc(v):
    if v < 100: return 10
    if v < 300: return 20
    return 50

available = df[df[STATUS_COL] == "Available"]

def load_next():
    remaining = available.copy()
    if len(remaining) > 0:
        p = remaining.sample(1).iloc[0]
        st.session_state.current = p.to_dict()
        st.session_state.bid = int(p[PRICE_COL])
    elif st.session_state.unsold:
        p = pd.DataFrame(st.session_state.unsold).sample(1).iloc[0].to_dict()
        st.session_state.unsold = [
            player for player in st.session_state.unsold
            if str(player[ROLL_COL]).strip() != str(p[ROLL_COL]).strip()
        ]
        st.session_state.current = p
        st.session_state.bid = int(p[PRICE_COL])
    else:
        st.session_state.current = None

if st.session_state.current is None:
    load_next()

# --- SIDEBAR INTERFACE CONTROL ROOM ---
with st.sidebar:
    st.markdown("<h2 style='margin-top:0; color:#FFF; font-size:1.4rem;'>📊 Franchise Hub</h2>", unsafe_allow_html=True)
    st.markdown("---")
    
    for t, v in st.session_state.purse.items():
        color = "#ff4b4b" if v < 500 else "#2ecc71"
        st.markdown(f"""
        <div style='background:#161624; padding:8px 12px; border-radius:8px; margin-bottom:8px; border:1px solid #232334; display:flex; justify-content:between; align-items:center;'>
            <span style='font-size:0.9rem; font-weight:600; color:#FFF;'>{t}</span>
            <span style='font-weight:800; color:{color}; font-size:1.05rem; margin-left:auto;'>${v}</span>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    with st.expander("⚙️ System Control Suite"):
        if st.button("🚨 Reset Complete System", use_container_width=True, type="primary"):
            st.session_state.sold = []
            st.session_state.unsold = []
            st.session_state.current = None
            st.session_state.bid = 0
            st.session_state.purse = TEAM_PURSE_DEFAULT.copy()
            
            if os.path.exists(RESULT_PATH):
                os.remove(RESULT_PATH)
            pd.DataFrame(columns=["Roll Number","Name","Category","Team","Price"]).to_csv(RESULT_PATH, index=False)
            
            main_df = pd.read_csv(CSV_PATH)
            main_df.columns = main_df.columns.str.strip()
            main_df["Auction Status"] = "Available"
            main_df.to_csv(CSV_PATH, index=False)
            st.rerun()
            
    if st.session_state.sold:
        st.markdown("---")
        st.markdown("<h4 style='color:#FFF; font-size:0.9rem; margin-bottom:4px;'>📋 Recent Drafts</h4>", unsafe_allow_html=True)
        mini_df = pd.DataFrame(st.session_state.sold)[["Name", "Team", "Price"]]
        st.dataframe(mini_df, height=120, use_container_width=True, hide_index=True)

# --- MAIN BRANDING HEADER ---
def get_image_base64(path):
    if os.path.exists(path):
        with open(path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    return None

logo_b64 = get_image_base64(LOGO_PATH)
logo_html = f'<div class="header-logo-container"><img src="data:image/jpeg;base64,{logo_b64}" width="55"></div>' if logo_b64 else ''

st.markdown(f"""
<div class="header-container">
    {logo_html}
    <div class="header-text">
        <h1>RCT CHAMPIONS TROPHY</h1>
        <h3>LIVE AUCTION DECISION SUITE • 2026</h3>
    </div>
</div>
""", unsafe_allow_html=True)

if st.session_state.current is None:
    st.balloons()
    st.success("🎉 Pool Clear! All players assigned successfully.")
    st.stop()

p = st.session_state.current
img = get_img(p[ROLL_COL])

# --- ZERO-SCROLL CONDITIONAL GRID SYSTEM ---
if img:
    col_img, col_info = st.columns([1.1, 1.7], gap="large")
    with col_img:
        st.markdown(f"""
        <div class="clean-image-frame">
            <img src="data:image/jpeg;base64,{get_image_base64(img)}">
        </div>
        """, unsafe_allow_html=True)
else:
    # If image file is missing, info card fills full screen width with zero gray gaps
    col_info = st.container()

with col_info:
    
    
    # [Top Content Group]
    st.markdown(f"""
    <div class="player-title-row">
        <div class="player-name">{p[NAME_COL]}</div>
        <div class="cat-badge">🏏 {p[CATEGORY_COL]}</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"""
        <div class="price-box-container">
            <div class="price-card base">
                <div class="price-label">Base Valuation</div>
                <div class="price-value">{int(p[PRICE_COL])}</div>
            </div>
            <div class="price-card current">
                <div class="price-label">Current Live Bid</div>
                <div class="price-value">{st.session_state.bid}</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown('</div><div>', unsafe_allow_html=True) 
    
    # [Bidding Increments Row]
    btn_a, btn_b, btn_c = st.columns(3)
    with btn_a:
        if st.button("➕ Raise Bid", use_container_width=True, type="primary"):
            st.session_state.bid += inc(st.session_state.bid)
            st.rerun()
    with btn_b:
        if st.button("↩️ Step Back", use_container_width=True):
            st.session_state.bid = max(int(p[PRICE_COL]), st.session_state.bid - inc(max(int(p[PRICE_COL]), st.session_state.bid-1)))
            st.rerun()
    with btn_c:
        if st.button("🔄 Clear Base", use_container_width=True):
            st.session_state.bid = int(p[PRICE_COL])
            st.rerun()

    st.markdown("<hr>", unsafe_allow_html=True)

    # [Transaction Finalization Panel]
    deal_col1, deal_col2 = st.columns([1.1, 1.9])
    with deal_col1:
        team = st.selectbox("Assign Winner", list(st.session_state.purse.keys()), label_visibility="collapsed")
    
    with deal_col2:
        can_afford = st.session_state.purse[team] >= st.session_state.bid
        sold_label = "🔨 SOLD " if can_afford else "⚠️ Limit Exceeded"
        
        st.markdown('<span class="sold-button-marker"></span>', unsafe_allow_html=True)
        if st.button(sold_label, use_container_width=True, disabled=not can_afford):
            st.session_state.purse[team] -= st.session_state.bid
            st.session_state.sold.append({
                "Roll Number": p[ROLL_COL],
                "Name": p[NAME_COL],
                "Category": p[CATEGORY_COL],
                "Team": team,
                "Price": st.session_state.bid
            })
            pd.DataFrame(st.session_state.sold).to_csv(RESULT_PATH, index=False)
            
            master_df = pd.read_csv(CSV_PATH)
            master_df.columns = master_df.columns.str.strip()
            master_df.loc[master_df[ROLL_COL].astype(str).str.strip() == str(p[ROLL_COL]).strip(), STATUS_COL] = "Sold"
            master_df.to_csv(CSV_PATH, index=False)
            
            st.session_state.current = None
            st.rerun()

    st.markdown("<div style='margin-bottom:6px;'></div>", unsafe_allow_html=True)
    st.markdown('<span class="skip-button-marker"></span>', unsafe_allow_html=True)
    if st.button("⏭ SKIP ", use_container_width=True):
        existing_unsold_rolls = {
            str(player[ROLL_COL]).strip() for player in st.session_state.unsold
        }
        if str(p[ROLL_COL]).strip() not in existing_unsold_rolls:
            st.session_state.unsold.append(p)

        master_df = pd.read_csv(CSV_PATH)
        master_df.columns = master_df.columns.str.strip()
        master_df.loc[
            master_df[ROLL_COL].astype(str).str.strip() == str(p[ROLL_COL]).strip(),
            STATUS_COL
        ] = "Skipped"
        master_df.to_csv(CSV_PATH, index=False)

        st.session_state.current = None
        st.rerun()
        
    st.markdown('</div></div>', unsafe_allow_html=True)
