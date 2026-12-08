import io
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import altair as alt
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime, date
import html
import json
import re
import time

# --- PENGATURAN TAMPILAN & TEMA BAJAK LAUT ---
st.set_page_config(
    page_title="WHS Monitoring Sistem",
    page_icon="🏴‍☠️",
    layout="wide"
)

BG_THEME_SVG = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='1600' height='900' viewBox='0 0 1600 900'%3E"
    "%3Cdefs%3E"
    "%3ClinearGradient id='sky' x1='0%25' y1='0%25' x2='100%25' y2='100%25'%3E"
    "%3Cstop offset='0%25' stop-color='%23050811'/%3E"
    "%3Cstop offset='48%25' stop-color='%230b1528'/%3E"
    "%3Cstop offset='100%25' stop-color='%23050d1a'/%3E"
    "%3C/linearGradient%3E"
    "%3CradialGradient id='goldGlow' cx='78%25' cy='24%25' r='44%25'%3E"
    "%3Cstop offset='0%25' stop-color='%23f59e0b' stop-opacity='0.34'/%3E"
    "%3Cstop offset='55%25' stop-color='%23d4af37' stop-opacity='0.11'/%3E"
    "%3Cstop offset='100%25' stop-color='%23d4af37' stop-opacity='0'/%3E"
    "%3C/radialGradient%3E"
    "%3CradialGradient id='seaGlow' cx='26%25' cy='78%25' r='48%25'%3E"
    "%3Cstop offset='0%25' stop-color='%230ea5e9' stop-opacity='0.26'/%3E"
    "%3Cstop offset='100%25' stop-color='%230ea5e9' stop-opacity='0'/%3E"
    "%3C/radialGradient%3E"
    "%3Cpattern id='mapGrid' width='80' height='80' patternUnits='userSpaceOnUse'%3E"
    "%3Cpath d='M 80 0 L 0 0 0 80' fill='none' stroke='%23d4af37' stroke-opacity='0.06' stroke-width='1'/%3E"
    "%3C/pattern%3E"
    "%3C/defs%3E"
    "%3Crect width='1600' height='900' fill='url(%23sky)'/%3E"
    "%3Crect width='1600' height='900' fill='url(%23mapGrid)'/%3E"
    "%3Crect width='1600' height='900' fill='url(%23goldGlow)'/%3E"
    "%3Crect width='1600' height='900' fill='url(%23seaGlow)'/%3E"
    "%3Cg stroke='%23eab308' stroke-opacity='0.28' fill='none'%3E"
    "%3Ccircle cx='1240' cy='230' r='215' stroke-width='2.2'/%3E"
    "%3Ccircle cx='1240' cy='230' r='175' stroke-width='1.4' stroke-dasharray='10 6'/%3E"
    "%3Ccircle cx='1240' cy='230' r='125' stroke-width='1.5'/%3E"
    "%3Ccircle cx='1240' cy='230' r='34' stroke-width='1.8'/%3E"
    "%3Cline x1='1240' y1='5' x2='1240' y2='455' stroke-width='1.4'/%3E"
    "%3Cline x1='1015' y1='230' x2='1465' y2='230' stroke-width='1.4'/%3E"
    "%3Cline x1='1081' y1='71' x2='1399' y2='389' stroke-width='1.1'/%3E"
    "%3Cline x1='1399' y1='71' x2='1081' y2='389' stroke-width='1.1'/%3E"
    "%3Cpolygon points='1240,18 1258,230 1240,442 1222,230' fill='%23eab308' fill-opacity='0.20'/%3E"
    "%3Cpolygon points='1028,230 1240,212 1452,230 1240,248' fill='%2338bdf8' fill-opacity='0.18'/%3E"
    "%3C/g%3E"
    "%3Cg stroke='%23facc15' stroke-opacity='0.20' stroke-width='2.2' fill='none'%3E"
    "%3Ccircle cx='340' cy='235' r='118' stroke-dasharray='7 6'/%3E"
    "%3Ccircle cx='340' cy='205' r='34'/%3E"
    "%3Ccircle cx='324' cy='201' r='6' fill='%23facc15' fill-opacity='0.22'/%3E"
    "%3Ccircle cx='356' cy='201' r='6' fill='%23facc15' fill-opacity='0.22'/%3E"
    "%3Cpath d='M326 222 Q340 214 354 222'/%3E"
    "%3Cline x1='282' y1='255' x2='398' y2='305' stroke-width='3'/%3E"
    "%3Cline x1='398' y1='255' x2='282' y2='305' stroke-width='3'/%3E"
    "%3C/g%3E"
    "%3Cg fill='%23eab308' fill-opacity='0.12' stroke='%23eab308' stroke-opacity='0.25' stroke-width='1.6'%3E"
    "%3Cpath d='M670 615 L930 615 L905 660 L695 660 Z'/%3E"
    "%3Cline x1='800' y1='455' x2='800' y2='615' stroke-width='3'/%3E"
    "%3Cpath d='M800 472 Q885 510 875 595 L800 595 Z'/%3E"
    "%3Cpath d='M800 482 Q725 518 732 595 L800 595 Z'/%3E"
    "%3Cpath d='M800 455 L852 468 L800 482 Z'/%3E"
    "%3C/g%3E"
    "%3Cg fill='%23fde68a' fill-opacity='0.42'%3E"
    "%3Ccircle cx='140' cy='95' r='2.8'/%3E%3Ccircle cx='490' cy='65' r='2.2'/%3E"
    "%3Ccircle cx='760' cy='125' r='2.8'/%3E%3Ccircle cx='980' cy='75' r='2.2'/%3E"
    "%3Ccircle cx='1510' cy='110' r='2.8'/%3E%3Ccircle cx='220' cy='420' r='2.2'/%3E"
    "%3Ccircle cx='610' cy='360' r='2.5'/%3E%3Ccircle cx='920' cy='440' r='2.2'/%3E"
    "%3C/g%3E"
    "%3Cg stroke='%2338bdf8' stroke-opacity='0.28' stroke-width='2.4' fill='none'%3E"
    "%3Cpath d='M-40 665 Q 160 622, 360 665 T 760 665 T 1160 665 T 1640 665'/%3E"
    "%3Cpath d='M-40 715 Q 200 672, 440 715 T 920 715 T 1400 715 T 1680 715'/%3E"
    "%3Cpath d='M-40 765 Q 180 722, 400 765 T 840 765 T 1280 765 T 1660 765'/%3E"
    "%3Cpath d='M-40 815 Q 220 775, 480 815 T 1000 815 T 1520 815 T 1700 815'/%3E"
    "%3C/g%3E"
    "%3C/svg%3E"
)

st.markdown(f"""
    <style>
    .stApp {{
        background-color: #050811;
        background-image:
            linear-gradient(180deg, rgba(5, 8, 17, 0.36) 0%, rgba(5, 8, 17, 0.56) 100%),
            url("{BG_THEME_SVG}");
        background-size: cover, cover;
        background-position: center center, center center;
        background-repeat: no-repeat, no-repeat;
        background-attachment: fixed, fixed;
    }}
    .main .block-container {{
        position: relative;
        z-index: 1;
        background: rgba(8, 13, 24, 0.42);
        border-radius: 16px;
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }}
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, rgba(11, 18, 32, 0.96) 0%, rgba(8, 12, 20, 0.98) 100%);
        border-right: 1px solid rgba(212, 175, 55, 0.28);
    }}
    .stButton>button {{
        background-color: #d4af37;
        color: #000000;
        font-weight: bold;
        border-radius: 8px;
        border: 1px solid #b8860b;
    }}
    .stButton>button:hover {{
        background-color: #f1c40f;
        color: #000000;
    }}
    .sub-menu-label {{
        font-size: 0.75rem;
        letter-spacing: 0.08em;
        color: #94a3b8;
        font-weight: 700;
        margin-top: 0.4rem;
        margin-bottom: 0.2rem;
    }}
    .cons-badge {{
        background-color: #eab308;
        color: #000000;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 800;
        display: inline-block;
        margin-bottom: 8px;
    }}
    </style>
""", unsafe_allow_html=True)

# --- KONEKSI GOOGLE SHEETS ---
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

@st.cache_resource(ttl=600)
def init_spreadsheet():
    for attempt in range(3):
        try:
            if hasattr(st, "secrets") and "gcp_service_account" in st.secrets:
                creds_dict = dict(st.secrets["gcp_service_account"])
                creds_dict["private_key"] = creds_dict["private_key"].replace("\\n", "\n")
                creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
            else:
                creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)

            client = gspread.authorize(creds)
            return client.open("Monitoring Serah Terima Part Service")
        except gspread.exceptions.APIError:
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
            else:
                return None
        except Exception:
            return None
    return None

spreadsheet = init_spreadsheet()

def get_part_ws_safe(ss):
    if ss is None:
        return None
    for attempt in range(3):
        try:
            return ss.get_worksheet(0)
        except gspread.exceptions.APIError:
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
            else:
                return None
        except Exception:
            return None
    return None

STOCK_HEADERS = [
    "Tanggal Update", "Sub Area", "Kategori", "Material",
    "Material Description", "Fisik", "SAP / CONS", "Deviasi", "BUn", "KET"
]

REPAIR_HEADERS = [
    "TANGGAL", "VENDOR", "WORK ORDER", "GI", "NOMOR RO",
    "PURCHASE REQUEST", "Material", "Material Description", "QTY", "BUN",
    "STATUS", "NO SPB OUT", "TGL KIRIM", "PIC KIRIM",
    "TGL DITERIMA", "PIC PENERIMA LOG", "PIC PENERIMA PLANT"
]

STOCK_SUB_AREAS = ["Oli & Storage", "Tabung Gas", "Area GET"]
CONS_SUB_AREAS = ["Consignment Oli & Grease", "Consignment GET & Komponen"]
ALL_SUB_AREAS = STOCK_SUB_AREAS + CONS_SUB_AREAS

SUB_AREA_THEME = {
    "Oli & Storage": {
        "row_bg": "rgba(56, 189, 248, 0.11)",
        "row_border": "#38bdf8",
        "badge_bg": "#0284c7",
        "badge_fg": "#ffffff",
        "group_bg": "#0c4a6e",
        "group_fg": "#e0f2fe",
        "icon": "🛢️"
    },
    "Tabung Gas": {
        "row_bg": "rgba(52, 211, 153, 0.11)",
        "row_border": "#34d399",
        "badge_bg": "#059669",
        "badge_fg": "#ffffff",
        "group_bg": "#064e3b",
        "group_fg": "#d1fae5",
        "icon": "🧪"
    },
    "Area GET": {
        "row_bg": "rgba(192, 132, 252, 0.12)",
        "row_border": "#c084fc",
        "badge_bg": "#7e22ce",
        "badge_fg": "#ffffff",
        "group_bg": "#3b0764",
        "group_fg": "#f3e8ff",
        "icon": "⛏️"
    },
    "Consignment Oli & Grease": {
        "row_bg": "rgba(250, 204, 21, 0.14)",
        "row_border": "#facc15",
        "badge_bg": "#eab308",
        "badge_fg": "#000000",
        "group_bg": "#713f12",
        "group_fg": "#fef08a",
        "icon": "🟡"
    },
    "Consignment GET & Komponen": {
        "row_bg": "rgba(251, 146, 60, 0.14)",
        "row_border": "#fb923c",
        "badge_bg": "#ea580c",
        "badge_fg": "#ffffff",
        "group_bg": "#7c2d12",
        "group_fg": "#ffedd5",
        "icon": "🟠"
    },
}

DEFAULT_STOCK_ITEMS = [
    # ================= 1. OLI & STORAGE (STOCK) =================
    ("Oli & Storage", "STOCK", "1400000133", "SUPER COOLANT, KOMATSU SYCG-AF-NACDM", "800", "L", ""),
    ("Oli & Storage", "STOCK", "1400000014", "GREASE EP2 GADUS S2 V220_2 (DRUM)", "2160", "KG", ""),
    ("Oli & Storage", "STOCK", "1400000290", "GREASE GADUS S2 MOLY V460D_2 (DRUM)", "1080", "KG", ""),
    ("Oli & Storage", "STOCK", "437-8211", "COOLANT CAT ELC DRUM @200 LITER", "0", "L", ""),
    ("Oli & Storage", "STOCK", "365-8397", "COOLANT CAT DRUM @200 LITER", "200", "L", ""),
    ("Oli & Storage", "STOCK", "1400000164", "GREASE EP2 GADUS S2 V220_2 (BIN)", "0", "KG", ""),
    ("Oli & Storage", "STOCK", "1400000289", "GREASE GADUS S2 MOLY V460D_2 (BIN)", "1620", "KG", ""),
    ("Oli & Storage", "STOCK", "3658396:AA", "COOLANT CAT (PAIL)", "0", "L", ""),
    ("Oli & Storage", "STOCK", "1400000085", "OLI SHELL CORENA S4 R46", "120", "L", ""),
    ("Oli & Storage", "STOCK", "1400000269", "OLI TRANSLIK HD 50 MIN 50 (IBC)", "641", "L", "820 DRAIN DARI LS02"),
    ("Oli & Storage", "STOCK", "1400000248", "BLUE CLEANER RR DEGREASER", "0", "L", ""),
    ("Oli & Storage", "STOCK", "1400000171", "DUSTBLOCK 901 @1.000 LITER", "1000", "L", ""),
    ("Oli & Storage", "STOCK", "-", "IBC KOSONG", "", "PC", ""),
    ("Oli & Storage", "STOCK", "-", "GREASE BIN KOSONG 220", "", "PC", ""),
    ("Oli & Storage", "STOCK", "-", "GREASE BIN KOSONG 460", "", "PC", ""),

    # ================= 2. TABUNG GAS (STOCK) =================
    ("Tabung Gas", "STOCK", "1200000021", "ACETYLENE", "10", "TBG", ""),
    ("Tabung Gas", "STOCK", "1200000259", "OKSIGEN", "16", "TBG", ""),
    ("Tabung Gas", "STOCK", "1200000468", "NITROGEN", "5", "TBG", "2 TABUNG ITME"),
    ("Tabung Gas", "STOCK", "1200002131", "KARBONDIOKSIDA (CO2)", "3", "TBG", ""),
    ("Tabung Gas", "STOCK", "1200000021", "TABUNG KOSONG - ACETYLENE", "", "TBG", "3 TABUNG ITME"),
    ("Tabung Gas", "STOCK", "1200000259", "TABUNG KOSONG - OKSIGEN", "", "TBG", ""),
    ("Tabung Gas", "STOCK", "1200000468", "TABUNG KOSONG - NITROGEN", "", "TBG", "3 TABUNG ITME"),
    ("Tabung Gas", "STOCK", "1200002131", "TABUNG KOSONG - KARBONDIOKSIDA (CO2)", "", "TBG", ""),

    # ================= 3. AREA GET (STOCK) =================
    ("Area GET", "STOCK", "235-785-1310", "POINT RIPPER GD825 (ITC 235-785-1260)", "0", "PC", ""),
    ("Area GET", "STOCK", "775-78-A1220", "POINT RIPPER D155 (ITC 175-78-31230)", "0", "PC", ""),
    ("Area GET", "STOCK", "175-78-31230", "POINT RIPPER D155 (ITC 775-78-A1220)", "0", "PC", ""),
    ("Area GET", "STOCK", "P200T", "TOOTH BUCKET PC2000 (K PRIME)", "0", "PC", ""),
    ("Area GET", "STOCK", "P200P", "PIN TOOTH PC2000 (K PRIME)", "0", "PC", ""),
    ("Area GET", "STOCK", "P050T", "TOOTH BUCKET PC500 (K PRIME)", "25", "PC", ""),
    ("Area GET", "STOCK", "P050P", "PIN TOOTH BUCKET KPRIME PC500", "25", "PC", ""),
    ("Area GET", "STOCK", "P120P", "PIN TOOTH BUCKET KPRIME PC1250", "0", "PC", ""),
    ("Area GET", "STOCK", "P120T", "TIGER TOOTH PC1250 KPRIME", "0", "PC", ""),
    ("Area GET", "STOCK", "208-30-00140", "RECOIL SPRING ASSY PC400-8", "2", "PC", ""),
    ("Area GET", "STOCK", "20Y-30-00660", "RECOIL SPRING ASSY PC200", "2", "PC", ""),
    ("Area GET", "STOCK", "234-70-12710", "CUTTING EDGE 705", "0", "PC", ""),
    ("Area GET", "STOCK", "KOM-1507021356", "END BIT LH D85", "0", "PC", ""),
    ("Area GET", "STOCK", "14X-30-00531", "RECOIL SPRING ASSY D85", "1", "PC", ""),
    ("Area GET", "STOCK", "627-1304", "PUMP-GP", "1", "PC", "PART FREE (GET AREA)"),
    ("Area GET", "STOCK", "591-0774", "MOTOR SWING", "1", "PC", "PART FREE (GET AREA)"),
    ("Area GET", "STOCK", "607-5657", "SWING FRONT WITHOUT MOTOR", "0", "PC", "PART DI PINJAM AMM SITE MIP"),
    ("Area GET", "STOCK", "587-4966", "MOTOR-GP", "1", "PC", "PART FREE (GET AREA)"),
    ("Area GET", "STOCK", "1500002069", "TRANSMISSION S/N KYD 777E", "0", "PC", "REBUILD TU"),
    ("Area GET", "STOCK", "1500002069", "TRANSMISSION S/N KYD 777E (DOOM)", "1", "PC", "PART FREE (DOOM SHELTER)"),
    ("Area GET", "STOCK", "-", "ENGINE C777", "0", "PC", "REPAIR TU"),
    ("Area GET", "STOCK", "590-3903", "DRIVE GP-FINAL -WITH MOTOR, RH", "0", "PC", "SUDAH DI AMBIL PAK BENI"),
    ("Area GET", "STOCK", "590-3901", "DRIVE GP-FINAL -WITH MOTOR, LH", "0", "PC", "SUDAH DI AMBIL PAK BENI"),
    ("Area GET", "STOCK", "-", "FINAL DRIVE C777", "0", "PC", "REBUILD TU"),
    ("Area GET", "STOCK", "607-5658", "SWING REAR WITHOUT MOTOR", "0", "PC", "PART DI PINJAM PPA SITE MIP"),
    ("Area GET", "STOCK", "1500001995", "FRONT DOOR", "1", "PC", ""),
    ("Area GET", "STOCK", "1500000278", "CYLINDER STEERING LH 785", "1", "PC", ""),
    ("Area GET", "STOCK", "1500001995", "CYLINDER STEERING RH 785", "1", "PC", ""),
    ("Area GET", "STOCK", "1500002640", "CYLINDER BOM CAT 395 (1)", "1", "PC", ""),
    ("Area GET", "STOCK", "1500002640", "CYLINDER BOM CAT 395 (2)", "1", "PC", ""),
    ("Area GET", "STOCK", "-", "STEERING CYLINDER DA54864", "1", "PC", "WO : 250000048426"),
    ("Area GET", "STOCK", "-", "DIFFERENTIAL RATING DA54879", "1", "PC", "WO : 250000046733"),
    ("Area GET", "STOCK", "-", "CYLINDER BUCKET LONG ARM PC 210", "0", "PC", "PART READY DI LAYDOWN TRACK DOOM"),
    ("Area GET", "STOCK", "227-6099", "SWING CIRCLE E395", "0", "PC", "PART WARANTI E395"),
    ("Area GET", "STOCK", "1500002640", "CYLINDER BOOM CAT395 (564-4924)", "1", "PC", "PART WARANTI E395"),

    # ================= 4. CONSIGNMENT OLI & GREASE =================
    ("Consignment Oli & Grease", "CONSIGNMENT", "1400000344", "ADBLUE (LB-DEF1000) @200L DRUM", "0", "L", "CONSIGNMENT SWI"),
    ("Consignment Oli & Grease", "CONSIGNMENT", "1400000100", "DEGREASER / EONWASH 500", "8000", "L", "CONSIGNMENT EON"),
    ("Consignment Oli & Grease", "CONSIGNMENT", "1400000088", "OLI MEDITRAN SX PLUS 15W-40 CI4 (IBC)", "15000", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment Oli & Grease", "CONSIGNMENT", "1400000270", "OLI TRANSLIK HD 30 MIN 30 (IBC)", "12000", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment Oli & Grease", "CONSIGNMENT", "1400000263", "OLI RORED HDA MIN 85W-140 GL-5 (IBC)", "5000", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment Oli & Grease", "CONSIGNMENT", "1400000291", "OLI TURALIK XT 46 (IBC)", "8000", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment Oli & Grease", "CONSIGNMENT", "1400000269", "OLI TRANSLIK HD 50 MIN 50 (IDRUM)", "209", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment Oli & Grease", "CONSIGNMENT", "1400000269", "OLI TRANSLIK HD 50 MIN 50 (IBC)", "4000", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment Oli & Grease", "CONSIGNMENT", "1400000317", "OLI TRANSLIK FD 1 SAE 60", "7000", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment Oli & Grease", "CONSIGNMENT", "1400000262", "OLI MEDITRAN S MIN 10W CF-2/SF (IBC)", "3000", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment Oli & Grease", "CONSIGNMENT", "1400000306", "OLI RORED EPA MIN 90 GL-4 209L (DRUM)", "209", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment Oli & Grease", "CONSIGNMENT", "1400000318", "OLI TRANSLIK FD 1 SAE 60 (DRUM)", "1400", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment Oli & Grease", "CONSIGNMENT", "365-8397", "COOLANT CAT DRUM @200 LITER", "600", "L", "CONSIGNMENT TU"),

    # ================= 5. CONSIGNMENT GET & KOMPONEN =================
    ("Consignment GET & Komponen", "CONSIGNMENT", "KOM-2357012140", "CUTTING EDGE 825", "2", "PC", "CONSIGNMENT BP"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "UTP-T2057019570", "TOOTH BUCKET PC 200", "0", "PC", "CONSIGNMENT BP"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "UTP-0924402496", "PIN TOOTH BUCKET PC 200", "0", "PC", "CONSIGNMENT BP"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "UTP-20Y7014520", "ADAPTER PC200", "14", "PC", "CONSIGNMENT BP"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "KOM-1757026310", "CUTTING EDGE D155", "0", "PC", "CONSIGNMENT BP"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "KOM-1757122272", "END BIT LH D155", "1", "PC", "CONSIGNMENT BP"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "KOM-1757122282", "END BIT RH D155", "1", "PC", "CONSIGNMENT BP"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "KOM-1507021346", "END BIT RH D85", "0", "PC", "CONSIGNMENT BP"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "KOM-1507021356", "END BIT LH D85", "2", "PC", "CONSIGNMENT BP"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "KOM-1547011314", "CUTTING EDGE D85", "8", "PC", "CONSIGNMENT BP"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "1500001908", "TOOTH K-PRIME P200T PC2000", "36", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "1000002502", "PIN TOOTH PC 2000 NON GENUINE", "34", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "924402496", "PIN ASSY (USE 09244-02496L)", "49", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "205-70-19570", "TOOTH BUCKET PC200", "54", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "1500002856", "TOOTH PC1250 KPRIME NON GEN (P120T)", "25", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "1000006006", "PIN TOOTH PC1250 KPRIME NON GEN (P120P)", "24", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "368-3868", "TOOTH BUCKET PENETRATION CAT395", "21", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "235-785-1310", "POINT RIPPER GD825 (ITC 235-785-1260)", "2", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "234-785-1121", "POINT REAPER GD705", "6", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "113-78-21170", "PIN REAPER GD705", "2", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "195-78-71320", "POINT RIPPER D375", "4", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "175-78-31230", "POINT RIPPER D155 (ITC 775-78-A1220)", "3", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "195-78-71360", "PIN", "2", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "20Y-70-14520", "ADAPTER PC200", "0", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "20Y-30-00323", "IDLER PC200", "0", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "09244-02508", "PIN ASSY POINT RIPPER", "4", "PC", "CONSIGNMENT KJD"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "1500002566", "CYL BUCKET PC1250SP-8R LH (707-01-0J750)", "1", "PC", "CONSIGMENT DUMA"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "1500002567", "CYL BUCKET PC1250SP-8R RH (707-01-0J760)", "2", "PC", "CONSIGMENT DUMA"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "1500000244", "CYL BUCKET LH-RH PC2000-8 (707-01-0K790)", "0", "PC", "CONSIGMENT DUMA"),
    ("Consignment GET & Komponen", "CONSIGNMENT", "1500000241", "CYL BOOM LH PC2000-8 (707-01-0K751)", "1", "PC", "CONSIGMENT DUMA"),
]

def _buka_worksheet_aman(ss, nama_ws, rows=400, cols=20):
    for percobaan in range(3):
        try:
            return ss.worksheet(nama_ws)
        except gspread.WorksheetNotFound:
            try:
                return ss.add_worksheet(title=nama_ws, rows=rows, cols=cols)
            except gspread.exceptions.APIError:
                if percobaan < 2:
                    time.sleep(1.5 * (percobaan + 1))
        except gspread.exceptions.APIError:
            if percobaan < 2:
                time.sleep(1.5 * (percobaan + 1))
    return None

def get_or_create_stock_ws(ss):
    if ss is None:
        return None
    today_str = datetime.today().strftime("%d-%m-%Y")
    try:
        ws = _buka_worksheet_aman(ss, "Monitoring Oli Tabung & GET", rows=300, cols=15)
        if ws is None:
            return None
        existing = ws.get_all_values()
        if not existing or existing[0][:10] != STOCK_HEADERS:
            ws.clear()
            ws.append_row(STOCK_HEADERS)
            existing = [STOCK_HEADERS]

        if len(existing) == 1:
            seed_rows = [
                [
                    today_str, sub_area, kat, mat, desc,
                    "", ref_val, "", bun, ket
                ]
                for sub_area, kat, mat, desc, ref_val, bun, ket in DEFAULT_STOCK_ITEMS
            ]
            if seed_rows:
                ws.append_rows(seed_rows, value_input_option="USER_ENTERED")
        else:
            migrate_updates = []
            for idx, r in enumerate(existing[1:], start=2):
                bersih = [str(x).strip() for x in r]
                while len(bersih) < 10:
                    bersih.append("")
                sub_lama = bersih[1]
                kat_lama = bersih[2]
                bun_lama = bersih[8].upper()
                ket_lama = bersih[9].upper()

                if sub_lama == "Consignment" or "CONSIGNMENT" in kat_lama.upper():
                    if sub_lama == "Consignment":
                        if bun_lama in ("L", "KG") or any(k in ket_lama for k in ("SWI", "EON", "ELNUSA", "TU")):
                            bersih[1] = "Consignment Oli & Grease"
                        else:
                            bersih[1] = "Consignment GET & Komponen"
                    bersih[2] = "CONSIGNMENT"
                    if bersih[:10] != r[:10]:
                        migrate_updates.append({
                            "range": f"A{idx}:J{idx}",
                            "values": [bersih[:10]]
                        })
            if migrate_updates:
                ws.batch_update(migrate_updates, value_input_option="USER_ENTERED")
        return ws
    except gspread.exceptions.APIError as e:
        st.warning(f"⚠️ Google Sheets API sedang padat/terbatas sesaat ({e}). Tunggu sebentar lalu klik **Refresh Data**.")
        return None
    except Exception as e:
        st.error(f"Gagal menyiapkan sheet stok: {e}")
        return None

def get_or_create_repair_ws(ss):
    if ss is None:
        return None
    try:
        ws = _buka_worksheet_aman(ss, "Monitoring Part Repair", rows=400, cols=20)
        if ws is None:
            return None
        existing = ws.get_all_values()
        if not existing or existing[0][:len(REPAIR_HEADERS)] != REPAIR_HEADERS:
            ws.clear()
            ws.append_row(REPAIR_HEADERS)
        return ws
    except gspread.exceptions.APIError as e:
        st.warning(f"⚠️ Google Sheets API sedang padat/terbatas sesaat ({e}). Tunggu sebentar lalu klik **Refresh Data**.")
        return None
    except Exception as e:
        st.error(f"Gagal menyiapkan sheet Part Repair: {e}")
        return None

@st.cache_data(ttl=90)
def baca_baris_stock_cached(_cache_bust):
    if spreadsheet is None:
        return []
    for attempt in range(3):
        try:
            ws = _buka_worksheet_aman(spreadsheet, "Monitoring Oli Tabung & GET", rows=300, cols=15)
            return ws.get_all_values() if ws is not None else []
        except gspread.exceptions.APIError:
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
        except Exception:
            return []
    return []

@st.cache_data(ttl=90)
def baca_baris_part_cached(_cache_bust):
    ws0 = get_part_ws_safe(spreadsheet)
    if ws0 is None:
        return []
    for attempt in range(3):
        try:
            return ws0.get_all_values()
        except gspread.exceptions.APIError:
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
        except Exception:
            return []
    return []

@st.cache_data(ttl=90)
def baca_baris_repair_cached(_cache_bust):
    if spreadsheet is None:
        return []
    for attempt in range(3):
        try:
            ws_r = _buka_worksheet_aman(spreadsheet, "Monitoring Part Repair", rows=400, cols=20)
            return ws_r.get_all_values() if ws_r is not None else []
        except gspread.exceptions.APIError:
            if attempt < 2:
                time.sleep(1.5 * (attempt + 1))
        except Exception:
            return []
    return []

def bust_cache():
    st.session_state.cache_bust = st.session_state.get("cache_bust", 0) + 1
    baca_baris_stock_cached.clear()
    baca_baris_part_cached.clear()
    baca_baris_repair_cached.clear()

def buat_file_excel_bytes(df, sheet_name="Data"):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name[:31])
    output.seek(0)
    return (
        output.getvalue(),
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ".xlsx"
    )

# --- FUNGSI SERAGAMKAN FORMAT TANGGAL (DD-MM-YYYY) ---
BULAN_ID = {
    "januari": "01", "februari": "02", "maret": "03", "april": "04",
    "mei": "05", "juni": "06", "juli": "07", "agustus": "08",
    "september": "09", "oktober": "10", "november": "11", "desember": "12",
    "jan": "01", "feb": "02", "mar": "03", "apr": "04",
    "jun": "06", "jul": "07", "agu": "08", "ags": "08",
    "sep": "09", "okt": "10", "nov": "11", "des": "12"
}

def format_tanggal_seragam(val):
    if val is None:
        return ""
    if isinstance(val, (datetime, date)):
        return val.strftime("%d-%m-%Y")

    teks = str(val).strip()
    if not teks or teks.lower() in ("nan", "nat", "none", "-"):
        return ""

    teks_clean = teks.lower()
    for nama_bln, angka_bln in BULAN_ID.items():
        if f" {nama_bln} " in f" {teks_clean} ":
            parts = teks_clean.split()
            if len(parts) == 3 and parts[0].isdigit() and parts[2].isdigit():
                hari = parts[0].zfill(2)
                tahun = parts[2]
                return f"{hari}-{angka_bln}-{tahun}"

    format_coba = [
        "%d-%m-%Y", "%d-%m-%y",
        "%d/%m/%Y", "%d/%m/%y",
        "%Y-%m-%d", "%Y/%m/%d",
        "%d %b %Y", "%d %B %Y"
    ]
    for fmt in format_coba:
        try:
            dt = datetime.strptime(teks, fmt)
            return dt.strftime("%d-%m-%Y")
        except ValueError:
            continue

    return teks

def parse_angka(val):
    if val is None:
        return None
    s = str(val).strip().replace(",", ".")
    if not s or s.lower() in ("nan", "none", "-"):
        return None
    try:
        num = float(s)
        return int(num) if num.is_integer() else num
    except ValueError:
        return None

def hitung_deviasi(fisik_val, ref_val):
    f_num = parse_angka(fisik_val)
    r_num = parse_angka(ref_val)
    if f_num is not None and r_num is not None:
        diff = f_num - r_num
        return int(diff) if isinstance(diff, float) and diff.is_integer() else diff
    return ""

def lampirkan_penginput_ket(ket_val, username):
    bersih = str(ket_val or "").strip()
    nama = str(username or "").strip()
    if not nama:
        return bersih
    tag_pattern = re.compile(r"\s*\[Input:\s*[^\]]+\]\s*$", re.IGNORECASE)
    bersih_tanpa_tag = tag_pattern.sub("", bersih).strip()
    tag_baru = f"[Input: {nama}]"
    return f"{bersih_tanpa_tag} {tag_baru}".strip() if bersih_tanpa_tag else tag_baru

def ekstrak_penginput_ket(ket_val):
    teks = str(ket_val or "").strip()
    match = re.search(r"\[Input:\s*([^\]]+)\]", teks, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return "-"

def susun_baris_sheet(vals_tanpa_section):
    bersih = [str(v).strip() for v in vals_tanpa_section]
    while len(bersih) < 10:
        bersih.append("")

    return [
        format_tanggal_seragam(bersih[0]),
        bersih[1],
        bersih[2],
        "",
        bersih[3],
        format_tanggal_seragam(bersih[4]),
        bersih[5],
        bersih[6],
        bersih[7],
        bersih[8],
        bersih[9]
    ]

def susun_baris_repair(vals):
    bersih = [str(v).strip() for v in vals]
    while len(bersih) < len(REPAIR_HEADERS):
        bersih.append("")
    return [
        format_tanggal_seragam(bersih[0]),
        bersih[1],
        bersih[2],
        bersih[3],
        bersih[4],
        bersih[5],
        bersih[6],
        bersih[7],
        bersih[8],
        bersih[9],
        bersih[10].upper() if bersih[10] else "OPEN",
        bersih[11],
        format_tanggal_seragam(bersih[12]),
        bersih[13],
        format_tanggal_seragam(bersih[14]),
        bersih[15],
        bersih[16],
    ]

def is_row_open(row_vals):
    status = str(row_vals[8]).strip().upper() if len(row_vals) > 8 else ""
    selesai_tags = {"DONE", "COMPLETED", "CLOSE", "CLOSED", "SELESAI"}
    return status not in selesai_tags

def is_repair_open(row_vals):
    status = str(row_vals[10]).strip().upper() if len(row_vals) > 10 else ""
    selesai_tags = {"DONE", "COMPLETED", "CLOSE", "CLOSED", "SELESAI"}
    return status not in selesai_tags

# --- HELPER RENDER SUB-HALAMAN OLI, TABUNG, GET & CONSIGNMENT ---
def render_sub_stok(ws_stock, raw_stock, target_sub_area, judul, subjudul, is_consignment=False):
    st.title(judul)
    st.caption(subjudul)
    if is_consignment:
        st.markdown('<div class="cons-badge">🟡 ITEM CONSIGNMENT (PEMBANDING KOLOM CONS)</div>', unsafe_allow_html=True)
    st.divider()

    if not raw_stock:
        st.warning("Data stok belum tersedia atau sedang terkena batas kuota API. Tunggu sebentar lalu klik **Refresh Data**.")
        return

    today_now = datetime.today().strftime("%d-%m-%Y")
    records = []
    for idx, r in enumerate(raw_stock[1:], start=2):
        bersih = [str(x).strip() for x in r]
        while len(bersih) < 10:
            bersih.append("")
        if bersih[1] == target_sub_area:
            records.append({
                "_sheet_row": idx,
                "Tanggal Update": today_now,
                "Sub Area": bersih[1],
                "Material": bersih[3],
                "Material Description": bersih[4],
                "Fisik (Input Jumlah)": bersih[5],
                "CONS" if is_consignment else "SAP": bersih[6],
                "Deviasi": bersih[7] if bersih[7] != "" else str(hitung_deviasi(bersih[5], bersih[6])),
                "BUn": bersih[8],
                "KET": bersih[9],
            })

    if not records:
        st.info("Belum ada daftar item untuk sub area ini.")
        return

    df_sub = pd.DataFrame(records)
    sudah_diisi = int((df_sub["Fisik (Input Jumlah)"].astype(str).str.strip() != "").sum())
    total_item = len(df_sub)

    m1, m2 = st.columns(2)
    m1.metric("📦 Total Item Sub Area", total_item)
    m2.metric("✅ Sudah Diinput Fisik", f"{sudah_diisi} / {total_item}")

    cari = st.text_input("🔍 Cari Material / Nama Item / KET:", key=f"cari_{target_sub_area}")
    if cari.strip():
        mask = (
            df_sub["Material"].astype(str).str.contains(cari.strip(), case=False, na=False)
            | df_sub["Material Description"].astype(str).str.contains(cari.strip(), case=False, na=False)
            | df_sub["KET"].astype(str).str.contains(cari.strip(), case=False, na=False)
        )
        df_sub = df_sub[mask].copy()

    ref_col_name = "CONS" if is_consignment else "SAP"

    edited = st.data_editor(
        df_sub,
        hide_index=True,
        num_rows="fixed",
        use_container_width=True,
        column_config={
            "_sheet_row": None,
            "Tanggal Update": st.column_config.TextColumn("Tanggal Update", disabled=True),
            "Sub Area": st.column_config.TextColumn("Sub Area", disabled=True),
            "Material": st.column_config.TextColumn("Material", disabled=True),
            "Material Description": st.column_config.TextColumn("Material Description", disabled=True),
            "Fisik (Input Jumlah)": st.column_config.TextColumn("Fisik (Input Jumlah)"),
            ref_col_name: st.column_config.TextColumn(ref_col_name),
            "Deviasi": st.column_config.TextColumn("Deviasi", disabled=True),
            "BUn": st.column_config.TextColumn("BUn", disabled=True),
            "KET": st.column_config.TextColumn("KET"),
        },
        key=f"editor_{target_sub_area}"
    )

    if st.button(f"💾 Simpan Update {target_sub_area}", key=f"btn_save_{target_sub_area}"):
        if ws_stock is None:
            st.error("Koneksi worksheet stok tidak tersedia saat ini.")
            return
        try:
            batch_updates = []
            updated_count = 0
            penginput_aktif = st.session_state.get("username", "")

            for _, r_ed in edited.iterrows():
                target_row = int(r_ed["_sheet_row"])
                lama = raw_stock[target_row - 1] if target_row - 1 < len(raw_stock) else []
                while len(lama) < 10:
                    lama.append("")

                fisik_val = str(r_ed.get("Fisik (Input Jumlah)") or "").strip()
                ref_val = str(r_ed.get(ref_col_name) if r_ed.get(ref_col_name) is not None else lama[6]).strip()
                dev_val = str(hitung_deviasi(fisik_val, ref_val))
                ket_input = str(r_ed.get("KET") or "").strip()

                baris_tanpa_ket_baru = [
                    today_now,
                    str(lama[1]).strip(),
                    str(lama[2]).strip(),
                    str(lama[3]).strip(),
                    str(lama[4]).strip(),
                    fisik_val,
                    ref_val,
                    dev_val,
                    str(lama[8]).strip(),
                ]

                ket_lama_bersih = str(lama[9]).strip()
                data_berubah = (baris_tanpa_ket_baru != lama[:9]) or (ket_input != ket_lama_bersih)
                ket_final = lampirkan_penginput_ket(ket_input, penginput_aktif) if data_berubah else ket_lama_bersih

                baris_baru = baris_tanpa_ket_baru + [ket_final]

                if baris_baru != lama[:10]:
                    batch_updates.append({
                        "range": f"A{target_row}:J{target_row}",
                        "values": [baris_baru]
                    })
                    updated_count += 1

            if batch_updates:
                with st.spinner(f"Menyimpan {updated_count} baris perubahan sekaligus..."):
                    ws_stock.batch_update(batch_updates, value_input_option="USER_ENTERED")
                bust_cache()
                st.success(f"🎉 Berhasil menyimpan **{updated_count}** baris {target_sub_area} oleh **{penginput_aktif}** (Tanggal: **{today_now}**)! Tekan **R** untuk memuat ulang Deviasi terbaru.")
            else:
                st.info("Tidak ada perubahan jumlah stok yang perlu disimpan.")
        except Exception as e:
            st.error(f"Gagal menyimpan data: {e}")

# --- HELPER RENDER LAPORAN TERPISAH (STOCK VS CONSIGNMENT) ---
def render_laporan_stok(raw_stock, mode_consignment=False):
    if mode_consignment:
        st.title("🟡 Laporan — CONSIGNMENT")
        st.caption("Warna pembeda: Kuning Emas (Consignment Oli & Grease) & Oranye (Consignment GET & Komponen). Klik Salin Gambar / Unduh PNG HD / Salin Teks.")
        sub_options = ["Semua Consignment"] + CONS_SUB_AREAS
        ref_header = "CONS"
        key_prefix = "lap_cons"
    else:
        st.title("📦 Laporan — STOCK (SAP)")
        st.caption("Warna pembeda: Biru (Oli & Storage), Hijau (Tabung Gas), Ungu (Area GET). Klik Salin Gambar / Unduh PNG HD / Salin Teks.")
        sub_options = ["Semua Stock (SAP)"] + STOCK_SUB_AREAS
        ref_header = "SAP"
        key_prefix = "lap_stock"

    st.divider()

    if len(raw_stock) <= 1:
        st.info("Belum ada data stok tersimpan.")
        return

    df_rekap = pd.DataFrame(raw_stock[1:], columns=STOCK_HEADERS)
    df_rekap["Tanggal Update"] = df_rekap["Tanggal Update"].apply(format_tanggal_seragam)

    if mode_consignment:
        df_rekap = df_rekap[
            (df_rekap["Kategori"].astype(str).str.upper().str.contains("CONSIGNMENT"))
            | (df_rekap["Sub Area"].isin(CONS_SUB_AREAS))
        ].copy()
    else:
        df_rekap = df_rekap[
            (~df_rekap["Kategori"].astype(str).str.upper().str.contains("CONSIGNMENT"))
            & (df_rekap["Sub Area"].isin(STOCK_SUB_AREAS))
        ].copy()

    c_flt1, c_flt2 = st.columns([2, 1])
    with c_flt1:
        filter_sub = st.selectbox("Pilih Sub Area:", sub_options, key=f"sel_{key_prefix}")
    with c_flt2:
        hanya_terisi = st.checkbox("Hanya yang sudah diinput Fisik", value=False, key=f"chk_{key_prefix}")

    is_all_mode = filter_sub in ("Semua Stock (SAP)", "Semua Consignment")
    if not is_all_mode:
        df_rekap = df_rekap[df_rekap["Sub Area"] == filter_sub].copy()

    if hanya_terisi:
        df_rekap = df_rekap[df_rekap["Fisik"].astype(str).str.strip() != ""].copy()

    total_baris = len(df_rekap)
    total_diinput = int((df_rekap["Fisik"].astype(str).str.strip() != "").sum())
    tgl_laporan = (
        str(df_rekap["Tanggal Update"].iloc[0]).strip()
        if not df_rekap.empty and str(df_rekap["Tanggal Update"].iloc[0]).strip()
        else datetime.today().strftime("%d-%m-%Y")
    )

    judul_teks = f"LAPORAN {'CONSIGNMENT' if mode_consignment else 'STOCK AKTUAL'} — {filter_sub.upper()}"
    copy_lines = [
        f"*{judul_teks}*",
        f"Tanggal: {tgl_laporan} | Terinput: {total_diinput}/{total_baris} item",
        "----------------------------------------"
    ]

    default_theme = {
        "row_bg": "rgba(148, 163, 184, 0.10)",
        "row_border": "#94a3b8",
        "badge_bg": "#334155",
        "badge_fg": "#f8fafc",
        "group_bg": "#1e293b",
        "group_fg": "#f8fafc",
        "icon": "•"
    }

    rows_html = []
    last_sub_area = None

    for _, r_item in df_rekap.iterrows():
        tgl_v = str(r_item.get("Tanggal Update", "")).strip()
        sub_v = str(r_item.get("Sub Area", "")).strip()
        mat_v = str(r_item.get("Material", "")).strip()
        desc_v = str(r_item.get("Material Description", "")).strip()
        fis_v = str(r_item.get("Fisik", "")).strip()
        ref_v = str(r_item.get("SAP / CONS", "")).strip()
        dev_v = str(r_item.get("Deviasi", "")).strip()
        bun_v = str(r_item.get("BUn", "")).strip()
        ket_v = str(r_item.get("KET", "")).strip()

        theme = SUB_AREA_THEME.get(sub_v, default_theme)

        if is_all_mode and sub_v != last_sub_area:
            last_sub_area = sub_v
            sub_count = int((df_rekap["Sub Area"] == sub_v).sum())
            copy_lines.append(f"\n*{theme['icon']} {sub_v.upper()} ({sub_count} item)*")
            rows_html.append(
                f"<tr class='group-row'>"
                f"<td colspan='9' style='background:{theme['group_bg']}; color:{theme['group_fg']}; "
                f"border-left:5px solid {theme['row_border']}; font-weight:800; padding:8px 11px;'>"
                f"{html.escape(theme['icon'])} {html.escape(sub_v.upper())} — {sub_count} ITEM"
                f"</td></tr>"
            )

        fis_tampil = fis_v if fis_v != "" else "-"
        dev_tampil = f" | Dev: {dev_v}" if dev_v != "" else ""
        ket_tampil = f" ({ket_v})" if ket_v != "" else ""
        copy_lines.append(
            f"- {mat_v} | {desc_v} -> Fisik: *{fis_tampil}* {bun_v} ({ref_header}: {ref_v}{dev_tampil}){ket_tampil}"
        )

        badge_html = (
            f"<span style='background:{theme['badge_bg']}; color:{theme['badge_fg']}; "
            f"padding:3px 8px; border-radius:5px; font-weight:800; font-size:0.78rem; white-space:nowrap;'>"
            f"{html.escape(theme['icon'])} {html.escape(sub_v)}</span>"
        )

        cells = [
            f"<span class='nowrap'>{html.escape(tgl_v)}</span>",
            badge_html,
            f"<span class='nowrap'>{html.escape(mat_v)}</span>",
            html.escape(desc_v),
            f"<span class='nowrap' style='font-weight:700;'>{html.escape(fis_v)}</span>",
            f"<span class='nowrap'>{html.escape(ref_v)}</span>",
            f"<span class='nowrap'>{html.escape(dev_v)}</span>",
            f"<span class='nowrap'>{html.escape(bun_v)}</span>",
            html.escape(ket_v),
        ]
        rows_html.append(
            f"<tr style='background:{theme['row_bg']}; border-left:5px solid {theme['row_border']};'>"
            f"<td>" + "</td><td>".join(cells) + "</td></tr>"
        )

    copy_plain_text = "\n".join(copy_lines)
    copy_text_json = json.dumps(copy_plain_text)
    judul_kartu_json = json.dumps(judul_teks)
    tgl_kartu_json = json.dumps(tgl_laporan)
    file_png_json = json.dumps(f"Laporan_{'Consignment' if mode_consignment else 'Stock'}_{filter_sub}_{tgl_laporan}.png".replace(" ", "_"))

    table_rows_html = (
        "".join(rows_html)
        if rows_html
        else "<tr><td colspan='9' style='text-align:center; padding:14px;'>Tidak ada data untuk filter ini.</td></tr>"
    )

    accent_color = "#eab308" if mode_consignment else "#38bdf8"
    icon_prefix = "🟡 " if mode_consignment else "📦 "

    widget_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8" />
    <script src="https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js"></script>
    <style>
        body {{
            margin: 0;
            padding: 4px 0 12px 0;
            background: transparent;
            font-family: "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        }}
        .action-bar {{
            display: flex;
            gap: 10px;
            margin-bottom: 12px;
            flex-wrap: wrap;
            align-items: center;
        }}
        .btn-img {{
            background: linear-gradient(135deg, #25d366 0%, #16a34a 100%);
            color: #ffffff;
            border: none;
            padding: 9px 15px;
            border-radius: 8px;
            font-weight: 700;
            font-size: 0.9rem;
            cursor: pointer;
        }}
        .btn-img:hover {{
            filter: brightness(1.08);
        }}
        .btn-dl {{
            background: #2563eb;
            color: #ffffff;
            border: none;
            padding: 9px 15px;
            border-radius: 8px;
            font-weight: 700;
            font-size: 0.9rem;
            cursor: pointer;
        }}
        .btn-dl:hover {{
            background: #3b82f6;
        }}
        .btn-txt {{
            background: #eab308;
            color: #000000;
            border: none;
            padding: 9px 15px;
            border-radius: 8px;
            font-weight: 700;
            font-size: 0.9rem;
            cursor: pointer;
        }}
        .btn-txt:hover {{
            background: #facc15;
        }}
        .status-msg {{
            font-size: 0.88rem;
            font-weight: 700;
            color: #facc15;
        }}
        .lap-scroll-outer {{
            width: 100%;
            overflow-x: auto;
        }}
        .lap-card {{
            min-width: 1160px;
            background:
                radial-gradient(circle at 92% 8%, rgba(234, 179, 8, 0.08) 0%, transparent 38%),
                linear-gradient(180deg, #111827 0%, #0b1120 100%);
            border: 2px solid {accent_color};
            border-radius: 12px;
            padding: 20px 22px;
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.55);
        }}
        .lap-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid #334155;
            padding-bottom: 12px;
            margin-bottom: 12px;
            gap: 10px;
        }}
        .lap-title {{
            font-size: 1.25rem;
            font-weight: 800;
            color: #f8fafc;
            margin: 0;
            letter-spacing: 0.2px;
        }}
        .lap-date {{
            background-color: #1e293b;
            color: {accent_color};
            border: 1px solid {accent_color};
            padding: 5px 12px;
            border-radius: 6px;
            font-size: 0.92rem;
            font-weight: 800;
            white-space: nowrap;
        }}
        .lap-stats {{
            display: flex;
            gap: 10px;
            margin-bottom: 14px;
            flex-wrap: wrap;
        }}
        .lap-pill {{
            background-color: #1e293b;
            border: 1px solid #475569;
            border-radius: 8px;
            padding: 6px 13px;
            font-size: 0.9rem;
            color: #f1f5f9;
        }}
        .lap-pill strong {{
            color: {accent_color};
        }}
        table.lap-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.9rem;
            color: #f8fafc;
        }}
        table.lap-table th {{
            background-color: #1e293b;
            color: #ffffff;
            font-weight: 800;
            text-align: left;
            padding: 10px 11px;
            border: 1px solid #475569;
            white-space: nowrap;
            font-size: 0.9rem;
        }}
        table.lap-table td {{
            padding: 8px 11px;
            border: 1px solid #334155;
            vertical-align: middle;
            line-height: 1.35;
        }}
        .nowrap {{
            white-space: nowrap;
        }}
    </style>
    </head>
    <body>
        <div class="action-bar">
            <button class="btn-img" onclick="salinGambarLaporan()">📸 Salin Gambar ke Clipboard</button>
            <button class="btn-dl" onclick="unduhGambarHD()">⬇️ Simpan Gambar PNG HD</button>
            <button class="btn-txt" onclick="salinTeksLaporan()">📋 Salin Teks Laporan</button>
            <span id="lapStatus" class="status-msg"></span>
        </div>

        <div class="lap-scroll-outer">
            <div id="laporanCard" class="lap-card">
                <div class="lap-header">
                    <p id="cardTitleText" class="lap-title"></p>
                    <span id="cardDateText" class="lap-date"></span>
                </div>
                <div class="lap-stats">
                    <div class="lap-pill">Kategori: <strong>{"CONSIGNMENT (CONS)" if mode_consignment else "STOCK (SAP)"}</strong></div>
                    <div class="lap-pill">Total Item: <strong>{total_baris}</strong></div>
                    <div class="lap-pill">Sudah Diinput Fisik: <strong>{total_diinput} / {total_baris}</strong></div>
                </div>
                <table class="lap-table">
                    <thead>
                        <tr>
                            <th>Tanggal</th>
                            <th>Sub Area</th>
                            <th>Material</th>
                            <th>Material Description</th>
                            <th>Fisik</th>
                            <th>{ref_header}</th>
                            <th>Deviasi</th>
                            <th>BUn</th>
                            <th>KET</th>
                        </tr>
                    </thead>
                    <tbody>
                        {table_rows_html}
                    </tbody>
                </table>
            </div>
        </div>

        <script>
            const LAP_TEXT = {copy_text_json};
            const CARD_TITLE = {judul_kartu_json};
            const CARD_DATE = "📅 " + {tgl_kartu_json};
            const FILE_PNG_NAME = {file_png_json};

            document.getElementById("cardTitleText").textContent = "{icon_prefix}" + CARD_TITLE;
            document.getElementById("cardDateText").textContent = CARD_DATE;

            function setStatus(msg) {{
                document.getElementById("lapStatus").textContent = msg;
            }}

            async function buatCanvasHD() {{
                const cardEl = document.getElementById("laporanCard");
                return await html2canvas(cardEl, {{
                    backgroundColor: "#0b1120",
                    scale: 3,
                    useCORS: true,
                    width: cardEl.scrollWidth,
                    height: cardEl.scrollHeight,
                    windowWidth: cardEl.scrollWidth,
                    windowHeight: cardEl.scrollHeight
                }});
            }}

            async function salinGambarLaporan() {{
                setStatus("⏳ Menyiapkan gambar HD...");
                try {{
                    const canvas = await buatCanvasHD();
                    canvas.toBlob(async function(blob) {{
                        if (!blob) {{
                            setStatus("⚠️ Gagal membuat gambar, klik Simpan Gambar PNG HD atau Salin Teks Laporan.");
                            return;
                        }}
                        try {{
                            await navigator.clipboard.write([
                                new ClipboardItem({{ "image/png": blob }})
                            ]);
                            setStatus("✅ Gambar HD tersalin! Tinggal tekan Ctrl + V untuk paste.");
                        }} catch (err) {{
                            setStatus("⚠️ Clipboard gambar diblokir browser, klik Simpan Gambar PNG HD.");
                        }}
                    }}, "image/png");
                }} catch (e) {{
                    setStatus("⚠️ Gagal render gambar, klik Simpan Gambar PNG HD atau Salin Teks Laporan.");
                }}
            }}

            async function unduhGambarHD() {{
                setStatus("⏳ Mengunduh PNG HD...");
                try {{
                    const canvas = await buatCanvasHD();
                    const link = document.createElement("a");
                    link.download = FILE_PNG_NAME;
                    link.href = canvas.toDataURL("image/png");
                    link.click();
                    setStatus("✅ PNG HD terunduh!");
                }} catch (e) {{
                    setStatus("⚠️ Gagal mengunduh PNG.");
                }}
            }}

            async function salinTeksLaporan() {{
                try {{
                    await navigator.clipboard.writeText(LAP_TEXT);
                    setStatus("✅ Teks laporan tersalin! Tinggal tekan Ctrl + V untuk paste.");
                }} catch (err) {{
                    const ta = document.createElement("textarea");
                    ta.value = LAP_TEXT;
                    document.body.appendChild(ta);
                    ta.select();
                    document.execCommand("copy");
                    document.body.removeChild(ta);
                    setStatus("✅ Teks laporan tersalin! Tinggal tekan Ctrl + V untuk paste.");
                }}
            }}
        </script>
    </body>
    </html>
    """
    estimated_height = max(420, min(2600, 260 + total_baris * 46 + (160 if is_all_mode else 0)))
    components.html(widget_html, height=estimated_height, scrolling=True)

# --- DAFTAR AKUN & HAK AKSES TIM ---
AKUN_KRU = {
    "Putra": {"pass": "2626", "role": "Kapten"},
    "Dimas": {"pass": "dimas123", "role": "Kru"},
    "Robih": {"pass": "robih123", "role": "Kru"},
    "Cinta": {"pass": "cinta123", "role": "Kru"},
    "Ali": {"pass": "ali123", "role": "Kru"},
    "Dio": {"pass": "dio123", "role": "Kru"},
    "Rindi": {"pass": "rindi123", "role": "Kru"},
    "Amirudin": {"pass": "amir123", "role": "Kapten"}
}

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.role = ""

if "active_page" not in st.session_state:
    st.session_state.active_page = "Dek Utama"

if "cache_bust" not in st.session_state:
    st.session_state.cache_bust = 0

if "repair_input_log" not in st.session_state:
    st.session_state.repair_input_log = {}

def pilih_halaman(nama_halaman):
    st.session_state.active_page = nama_halaman

# --- TAMPILAN LOGIN SIDEBAR ---
st.sidebar.markdown("# 🏴‍☠️ WHS MONITORING SISTEM")
st.sidebar.markdown("---")

if not st.session_state.logged_in:
    st.sidebar.subheader("🔐 Login KRU Warehouse")
    input_user = st.sidebar.selectbox("Pilih Nama", list(AKUN_KRU.keys()))
    input_pass = st.sidebar.text_input("Password", type="password")

    if st.sidebar.button("⚓ Masuk Aplikasi"):
        if input_pass == AKUN_KRU[input_user]["pass"]:
            st.session_state.logged_in = True
            st.session_state.username = input_user
            st.session_state.role = AKUN_KRU[input_user]["role"]
            st.session_state.active_page = "Dek Utama"
            st.rerun()
        else:
            st.sidebar.error("❌ Password salah!")

    st.title("🏴‍☠️ PUSAT MONITORING WAREHOUSE AMM-SBS")
    st.markdown("### *Silakan login melalui panel di sebelah kiri untuk mulai mencatat.*")

else:
    role_badge = "👑 KAPTEN" if st.session_state.role == "Kapten" else "⚓ TIM WAREHOUSE"
    st.sidebar.success(f"🟢 **{st.session_state.username}**\n\n*{role_badge}*")

    c_btn1, c_btn2 = st.sidebar.columns(2)
    with c_btn1:
        if st.button("🔄 Refresh", use_container_width=True):
            bust_cache()
            st.rerun()
    with c_btn2:
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.role = ""
            st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.markdown('<div class="sub-menu-label">NAVIGASI UTAMA</div>', unsafe_allow_html=True)

    if st.sidebar.button("⚓ Dek Utama (Grafik)", use_container_width=True):
        pilih_halaman("Dek Utama")

    with st.sidebar.expander("⚙️ PART SERVICE", expanded=True):
        if st.button("📋 Monitoring Part Service", use_container_width=True):
            pilih_halaman("Monitoring Part Service")
        if st.button("📂 Upload Massal Excel", use_container_width=True):
            pilih_halaman("Upload Massal Excel")
        if st.button("📜 Arsip & Unduh Excel", use_container_width=True):
            pilih_halaman("Arsip & Unduh CSV")

    with st.sidebar.expander("🔧 PART REPAIR", expanded=True):
        if st.button("📋 Monitoring Part Repair", use_container_width=True):
            pilih_halaman("Monitoring Part Repair")
        if st.button("📂 Upload Massal Repair", use_container_width=True):
            pilih_halaman("Upload Massal Repair")
        if st.button("📜 Arsip Repair & Excel", use_container_width=True):
            pilih_halaman("Arsip Repair & CSV")

    with st.sidebar.expander("🏗️ OPEN STORAGE", expanded=True):
        if st.button("🛢️ Oli & Storage", use_container_width=True):
            pilih_halaman("Oli & Storage")
        if st.button("🧪 Tabung Gas", use_container_width=True):
            pilih_halaman("Tabung Gas")
        if st.button("⛏️ Area GET", use_container_width=True):
            pilih_halaman("Area GET")
        if st.button("📸 Laporan — STOCK", use_container_width=True):
            pilih_halaman("Laporan Stock")
        if st.button("🟡 Consignment Oli & Grease", use_container_width=True):
            pilih_halaman("Consignment Oli & Grease")
        if st.button("🟠 Consignment GET & Komponen", use_container_width=True):
            pilih_halaman("Consignment GET & Komponen")
        if st.button("📸 Laporan — CONSIGNMENT", use_container_width=True):
            pilih_halaman("Laporan Consignment")

    menu = st.session_state.active_page
    sheet_part = get_part_ws_safe(spreadsheet)

    if spreadsheet is None or sheet_part is None:
        st.warning("⚠️ Google Sheets belum terhubung atau kuota Google Sheets API sedang padat sesaat. Tunggu sekitar 15–30 detik lalu klik **🔄 Refresh** di sidebar.")
    else:
        ws_stock = get_or_create_stock_ws(spreadsheet)
        ws_repair = get_or_create_repair_ws(spreadsheet)
        raw_stock = baca_baris_stock_cached(st.session_state.cache_bust)
        raw_repair = baca_baris_repair_cached(st.session_state.cache_bust)

        # --- HALAMAN 1: DEK UTAMA (DASHBOARD OPERASIONAL) ---
        if menu == "Dek Utama":
            today_str = datetime.today().strftime("%d-%m-%Y")
            st.title("🏴‍☠️ Dek Utama: Ringkasan Operasional Warehouse")
            st.caption(f"Kru aktif: **{st.session_state.username}** • Tanggal: **{today_str}**")
            st.divider()

            all_part_data = baca_baris_part_cached(st.session_state.cache_bust)

            part_open = 0
            part_done = 0
            status_counts = {}
            pic_open_counts = {}

            for r in all_part_data[1:]:
                bersih_r = [str(x).strip() for x in r]
                while len(bersih_r) < 11:
                    bersih_r.append("")
                if bersih_r[1]:
                    st_label = bersih_r[8].upper() if bersih_r[8] else "OPEN"
                    status_counts[st_label] = status_counts.get(st_label, 0) + 1
                    if is_row_open(bersih_r):
                        part_open += 1
                        pic_nama = bersih_r[7] or bersih_r[9] or bersih_r[4] or "Belum Ditentukan"
                        pic_open_counts[pic_nama] = pic_open_counts.get(pic_nama, 0) + 1
                    else:
                        part_done += 1

            repair_open = 0
            repair_close = 0
            for r in raw_repair[1:]:
                bersih_rp = [str(x).strip() for x in r]
                while len(bersih_rp) < len(REPAIR_HEADERS):
                    bersih_rp.append("")
                if bersih_rp[2] or bersih_rp[7]:
                    if is_repair_open(bersih_rp):
                        repair_open += 1
                    else:
                        repair_close += 1

            total_part = part_open + part_done
            done_pct = (part_done / total_part * 100) if total_part > 0 else 0.0

            stock_rows = raw_stock[1:] if len(raw_stock) > 1 else []
            valid_stock = []
            for r in stock_rows:
                bersih_s = [str(x).strip() for x in r]
                while len(bersih_s) < 10:
                    bersih_s.append("")
                if bersih_s[4]:
                    valid_stock.append(bersih_s)

            stock_terisi = sum(1 for r in valid_stock if r[5] != "")
            stock_total = len(valid_stock)
            stock_hari_ini = sum(
                1 for r in valid_stock
                if r[5] != "" and format_tanggal_seragam(r[0]) == today_str
            )

            sub_progress_rows = []
            for sub_name in ALL_SUB_AREAS:
                items_sub = [r for r in valid_stock if r[1] == sub_name]
                terisi_sub = sum(1 for r in items_sub if r[5] != "")
                belum_sub = max(len(items_sub) - terisi_sub, 0)
                sub_progress_rows.append({"Sub Area": sub_name, "Status": "Sudah Input", "Jumlah": terisi_sub})
                sub_progress_rows.append({"Sub Area": sub_name, "Status": "Belum Input", "Jumlah": belum_sub})

            rekap_harian = {}
            for r in valid_stock:
                tgl_item = format_tanggal_seragam(r[0])
                penginput = ekstrak_penginput_ket(r[9])
                sub_item = r[1]
                if tgl_item and penginput != "-":
                    kunci = (tgl_item, penginput)
                    if kunci not in rekap_harian:
                        rekap_harian[kunci] = {"Tanggal": tgl_item, "Penginput": penginput, "Item Diupdate": 0, "_areas": []}
                    rekap_harian[kunci]["Item Diupdate"] += 1
                    if sub_item and sub_item not in rekap_harian[kunci]["_areas"]:
                        rekap_harian[kunci]["_areas"].append(sub_item)

            for (tgl_rp, penginput_rp), jml_rp in st.session_state.get("repair_input_log", {}).items():
                if penginput_rp and penginput_rp != "-":
                    kunci = (tgl_rp, penginput_rp)
                    if kunci not in rekap_harian:
                        rekap_harian[kunci] = {"Tanggal": tgl_rp, "Penginput": penginput_rp, "Item Diupdate": 0, "_areas": []}
                    rekap_harian[kunci]["Item Diupdate"] += int(jml_rp)
                    if "Part Repair" not in rekap_harian[kunci]["_areas"]:
                        rekap_harian[kunci]["_areas"].append("Part Repair")

            def _tgl_sort_key(tgl_s):
                try:
                    return datetime.strptime(tgl_s, "%d-%m-%Y")
                except ValueError:
                    return datetime.min

            daftar_rekap_harian = []
            for item_rk in rekap_harian.values():
                daftar_rekap_harian.append({
                    "Tanggal": item_rk["Tanggal"],
                    "Penginput": item_rk["Penginput"],
                    "Item Diupdate": item_rk["Item Diupdate"],
                    "Sub Area": ", ".join(item_rk["_areas"]),
                })
            daftar_rekap_harian.sort(key=lambda x: (_tgl_sort_key(x["Tanggal"]), x["Penginput"]), reverse=True)

            input_hari_ini_orang = sorted({
                d["Penginput"] for d in daftar_rekap_harian
                if d["Tanggal"] == today_str and d["Penginput"] != "-"
            })
            info_penginput_hari_ini = ", ".join(input_hari_ini_orang) if input_hari_ini_orang else "Belum tercatat"

            k1, k2, k3, k4 = st.columns(4)
            k1.metric("⚙️ Part Service OPEN", part_open, delta=f"{done_pct:.1f}% DONE ({part_done}/{total_part})", delta_color="off")
            k2.metric("🔧 Part Repair OPEN", repair_open, delta=f"{repair_close} CLOSE", delta_color="off")
            k3.metric("🏗️ Open Storage Terinput", f"{stock_terisi}/{stock_total}", delta=f"Hari ini: {stock_hari_ini}", delta_color="off")
            k4.metric("🧑‍🔧 Input Hari Ini", len(input_hari_ini_orang), delta=info_penginput_hari_ini, delta_color="off")

            st.divider()

            g1, g2 = st.columns(2)

            with g1:
                st.subheader("📋 Distribusi Status Part Service")
                if status_counts:
                    df_status = pd.DataFrame([
                        {"Status": k, "Jumlah WO": v}
                        for k, v in sorted(status_counts.items(), key=lambda x: x[1], reverse=True)
                    ])
                    chart_status = (
                        alt.Chart(df_status)
                        .mark_bar(cornerRadiusEnd=6)
                        .encode(
                            x=alt.X("Jumlah WO:Q", title="Jumlah WO"),
                            y=alt.Y("Status:N", sort="-x", title="Status Supply"),
                            color=alt.Color("Status:N", legend=None),
                            tooltip=["Status", "Jumlah WO"]
                        )
                        .properties(height=280)
                    )
                    st.altair_chart(chart_status, use_container_width=True)
                else:
                    st.info("Belum ada data status Part Service.")

            with g2:
                st.subheader("🏗️ Progres Input Open Storage per Sub Area")
                df_sub_prog = pd.DataFrame(sub_progress_rows)
                chart_sub = (
                    alt.Chart(df_sub_prog)
                    .mark_bar(cornerRadiusEnd=4)
                    .encode(
                        x=alt.X("Jumlah:Q", title="Jumlah Item"),
                        y=alt.Y("Sub Area:N", sort=ALL_SUB_AREAS, title="Sub Area"),
                        color=alt.Color(
                            "Status:N",
                            scale=alt.Scale(domain=["Sudah Input", "Belum Input"], range=["#22c55e", "#f59e0b"]),
                            legend=alt.Legend(title="Keterangan")
                        ),
                        tooltip=["Sub Area", "Status", "Jumlah"]
                    )
                    .properties(height=280)
                )
                st.altair_chart(chart_sub, use_container_width=True)

            st.divider()

            p1, p2 = st.columns(2)

            with p1:
                st.subheader("👷 Beban WO OPEN per PIC")
                if pic_open_counts:
                    df_pic = pd.DataFrame([
                        {"PIC": k, "WO OPEN": v}
                        for k, v in sorted(pic_open_counts.items(), key=lambda x: x[1], reverse=True)
                    ])
                    st.dataframe(df_pic, hide_index=True, use_container_width=True)
                else:
                    st.success("Tidak ada WO OPEN yang menggantung.")

            with p2:
                st.subheader("🧑‍🔧 Rekap Penginput Harian")
                mode_tgl = st.radio(
                    "Rentang Tanggal:",
                    ["Hari Ini", "Semua Hari"],
                    horizontal=True,
                    label_visibility="collapsed",
                    key="rekap_input_mode"
                )
                df_log_harian = pd.DataFrame(daftar_rekap_harian)
                if not df_log_harian.empty and mode_tgl == "Hari Ini":
                    df_log_harian = df_log_harian[df_log_harian["Tanggal"] == today_str].copy()

                if not df_log_harian.empty:
                    st.dataframe(df_log_harian, hide_index=True, use_container_width=True)
                else:
                    st.info(f"Belum ada catatan penginputan untuk filter **{mode_tgl}**.")

        # --- HALAMAN 2: MONITORING PART SERVICE ---
        elif menu == "Monitoring Part Service":
            st.title("⚙️ Monitoring Part Service")
            st.caption("Klik langsung sel No PR, PIC Proses PR, Status Supply, PIC Penerima Part, atau No GI pada tabel OPEN, lalu simpan.")
            st.divider()

            all_part_data = baca_baris_part_cached(st.session_state.cache_bust)

            open_records = []
            for idx, r in enumerate(all_part_data[1:], start=2):
                bersih_r = [str(x).strip() for x in r]
                while len(bersih_r) < 11:
                    bersih_r.append("")
                if bersih_r[1] and is_row_open(bersih_r):
                    open_records.append({
                        "_sheet_row": idx,
                        "Tanggal WO": format_tanggal_seragam(bersih_r[0]),
                        "No WO": bersih_r[1],
                        "Unit": bersih_r[2],
                        "PIC Penerima Doc": bersih_r[4],
                        "Tanggal SCH": format_tanggal_seragam(bersih_r[5]),
                        "No PR": bersih_r[6],
                        "PIC Proses PR": bersih_r[7],
                        "Status Supply": bersih_r[8] if bersih_r[8] else "OPEN",
                        "PIC Penerima Part": bersih_r[9],
                        "No GI": bersih_r[10],
                    })

            if open_records:
                cari_open = st.text_input("🔍 Filter cepat No WO / Unit / PIC:")
                df_open = pd.DataFrame(open_records)

                if cari_open.strip():
                    mask = (
                        df_open["No WO"].astype(str).str.contains(cari_open.strip(), case=False, na=False)
                        | df_open["Unit"].astype(str).str.contains(cari_open.strip(), case=False, na=False)
                        | df_open["PIC Penerima Doc"].astype(str).str.contains(cari_open.strip(), case=False, na=False)
                    )
                    df_open = df_open[mask].copy()

                edited_df = st.data_editor(
                    df_open,
                    hide_index=True,
                    num_rows="fixed",
                    use_container_width=True,
                    column_config={
                        "_sheet_row": None,
                        "Tanggal WO": st.column_config.TextColumn("Tanggal WO", disabled=True),
                        "No WO": st.column_config.TextColumn("No WO", disabled=True),
                        "Unit": st.column_config.TextColumn("Unit", disabled=True),
                        "PIC Penerima Doc": st.column_config.TextColumn("PIC Penerima Doc", disabled=True),
                        "Tanggal SCH": st.column_config.TextColumn("Tanggal SCH", disabled=True),
                        "No PR": st.column_config.TextColumn("No PR"),
                        "PIC Proses PR": st.column_config.TextColumn("PIC Proses PR"),
                        "Status Supply": st.column_config.SelectboxColumn(
                            "Status Supply",
                            options=["OPEN", "WAITING", "PROCESS", "COMPLETED", "DONE"]
                        ),
                        "PIC Penerima Part": st.column_config.TextColumn("PIC Penerima Part"),
                        "No GI": st.column_config.TextColumn("No GI"),
                    },
                    key="editor_open_wo"
                )

                if st.button("💾 Simpan Perubahan Part Service ke Google Sheets"):
                    try:
                        batch_updates = []
                        updated_count = 0

                        for _, row_ed in edited_df.iterrows():
                            target_row = int(row_ed["_sheet_row"])
                            baris_lama = all_part_data[target_row - 1]
                            while len(baris_lama) < 11:
                                baris_lama.append("")

                            baris_baru = [
                                format_tanggal_seragam(baris_lama[0]),
                                baris_lama[1],
                                baris_lama[2],
                                "",
                                baris_lama[4],
                                format_tanggal_seragam(baris_lama[5]),
                                str(row_ed["No PR"] or "").strip(),
                                str(row_ed["PIC Proses PR"] or "").strip(),
                                str(row_ed["Status Supply"] or "").strip(),
                                str(row_ed["PIC Penerima Part"] or "").strip(),
                                str(row_ed["No GI"] or "").strip(),
                            ]

                            if baris_baru != baris_lama[:11]:
                                batch_updates.append({
                                    "range": f"A{target_row}:K{target_row}",
                                    "values": [baris_baru]
                                })
                                updated_count += 1

                        if batch_updates:
                            with st.spinner(f"Menyimpan {updated_count} baris perubahan sekaligus..."):
                                sheet_part.batch_update(batch_updates, value_input_option="USER_ENTERED")
                            bust_cache()
                            st.success(f"🎉 Berhasil meng-update **{updated_count}** baris WO! Tekan **R** untuk memuat ulang data terbaru.")
                        else:
                            st.info("Tidak ada perubahan data yang perlu disimpan.")
                    except Exception as e:
                        st.error(f"Gagal menyimpan perubahan: {e}")
            else:
                st.info("✅ Tidak ada data WO berstatus OPEN / belum DONE saat ini.")

        # --- HALAMAN 3: ARSIP & UNDUH EXCEL (PART SERVICE) ---
        elif menu == "Arsip & Unduh CSV":
            st.title("📜 Arsip & Unduh Excel")
            st.caption("Lihat seluruh arsip WO dan unduh laporan dalam format Excel (.xlsx) yang rapi.")
            st.divider()
            try:
                all_part_data = baca_baris_part_cached(st.session_state.cache_bust)
                if len(all_part_data) > 1:
                    raw_headers = all_part_data[0]
                    df_arsip = pd.DataFrame(all_part_data[1:], columns=raw_headers)

                    cols_to_drop = [c for c in df_arsip.columns if c.strip().lower() == "section"]
                    if cols_to_drop:
                        df_arsip = df_arsip.drop(columns=cols_to_drop)

                    for col_name in df_arsip.columns:
                        if "tanggal" in col_name.lower():
                            df_arsip[col_name] = df_arsip[col_name].apply(format_tanggal_seragam)

                    cari_arsip = st.text_input("🔍 Cari Nomor WO di Arsip:")
                    if cari_arsip.strip():
                        df_arsip = df_arsip[df_arsip.iloc[:, 1].astype(str).str.contains(cari_arsip.strip(), case=False, na=False)]

                    st.dataframe(df_arsip, use_container_width=True)

                    st.divider()
                    try:
                        excel_bytes, mime_type, ext = buat_file_excel_bytes(df_arsip, sheet_name="Arsip Part Service")
                        st.download_button(
                            label="📥 Unduh Laporan (Excel .xlsx)",
                            data=excel_bytes,
                            file_name=f"Monitoring_Part_Service_WHS{ext}",
                            mime=mime_type
                        )
                    except ModuleNotFoundError:
                        st.error("Package `openpyxl` belum terpasang. Tambahkan `openpyxl` ke `requirements.txt` lalu reboot aplikasi.")
                else:
                    st.info("Belum ada data tersimpan di Google Sheets.")
            except Exception as e:
                st.warning(f"Gagal memuat data: {e}")

        # --- MODUL PART REPAIR: MONITORING ---
        elif menu == "Monitoring Part Repair":
            st.title("🔧 Monitoring Part Repair")
            st.caption("Update progres repair & serah terima barang (VENDOR, GI, RO, PR, STATUS, NO SPB OUT, TGL KIRIM, PIC KIRIM, TGL DITERIMA, PIC PENERIMA LOG, PIC PENERIMA PLANT).")
            st.divider()

            repair_open_records = []
            for idx, r in enumerate(raw_repair[1:], start=2):
                bersih_rp = [str(x).strip() for x in r]
                while len(bersih_rp) < len(REPAIR_HEADERS):
                    bersih_rp.append("")
                if (bersih_rp[2] or bersih_rp[7]) and is_repair_open(bersih_rp):
                    status_curr = bersih_rp[10].upper() if bersih_rp[10] else "OPEN"
                    if status_curr not in ("OPEN", "PROSES VENDOR", "CLOSE"):
                        status_curr = "OPEN"
                    plant_curr = "" if bersih_rp[16].lower().startswith("[input:") else bersih_rp[16]
                    repair_open_records.append({
                        "_sheet_row": idx,
                        "TANGGAL": format_tanggal_seragam(bersih_rp[0]),
                        "VENDOR": bersih_rp[1],
                        "WORK ORDER": bersih_rp[2],
                        "GI": bersih_rp[3],
                        "NOMOR RO": bersih_rp[4],
                        "PURCHASE REQUEST": bersih_rp[5],
                        "Material": bersih_rp[6],
                        "Material Description": bersih_rp[7],
                        "QTY": bersih_rp[8],
                        "BUN": bersih_rp[9],
                        "STATUS": status_curr,
                        "NO SPB OUT": bersih_rp[11],
                        "TGL KIRIM": format_tanggal_seragam(bersih_rp[12]),
                        "PIC KIRIM": bersih_rp[13],
                        "TGL DITERIMA": format_tanggal_seragam(bersih_rp[14]),
                        "PIC PENERIMA LOG": bersih_rp[15],
                        "PIC PENERIMA PLANT": plant_curr,
                    })

            if repair_open_records:
                cari_rp = st.text_input("🔍 Filter cepat Vendor / WO / Material / Nomor RO / SPB:")
                df_rp_open = pd.DataFrame(repair_open_records)
                if cari_rp.strip():
                    mask = (
                        df_rp_open["VENDOR"].astype(str).str.contains(cari_rp.strip(), case=False, na=False)
                        | df_rp_open["WORK ORDER"].astype(str).str.contains(cari_rp.strip(), case=False, na=False)
                        | df_rp_open["NOMOR RO"].astype(str).str.contains(cari_rp.strip(), case=False, na=False)
                        | df_rp_open["Material"].astype(str).str.contains(cari_rp.strip(), case=False, na=False)
                        | df_rp_open["Material Description"].astype(str).str.contains(cari_rp.strip(), case=False, na=False)
                        | df_rp_open["NO SPB OUT"].astype(str).str.contains(cari_rp.strip(), case=False, na=False)
                    )
                    df_rp_open = df_rp_open[mask].copy()

                edited_rp = st.data_editor(
                    df_rp_open,
                    hide_index=True,
                    num_rows="fixed",
                    use_container_width=True,
                    column_config={
                        "_sheet_row": None,
                        "TANGGAL": st.column_config.TextColumn("TANGGAL", disabled=True),
                        "VENDOR": st.column_config.TextColumn("VENDOR"),
                        "WORK ORDER": st.column_config.TextColumn("WORK ORDER", disabled=True),
                        "GI": st.column_config.TextColumn("GI"),
                        "NOMOR RO": st.column_config.TextColumn("NOMOR RO"),
                        "PURCHASE REQUEST": st.column_config.TextColumn("PURCHASE REQUEST"),
                        "Material": st.column_config.TextColumn("Material", disabled=True),
                        "Material Description": st.column_config.TextColumn("Material Description", disabled=True),
                        "QTY": st.column_config.TextColumn("QTY", disabled=True),
                        "BUN": st.column_config.TextColumn("BUN", disabled=True),
                        "STATUS": st.column_config.SelectboxColumn(
                            "STATUS",
                            options=["OPEN", "PROSES VENDOR", "CLOSE"]
                        ),
                        "NO SPB OUT": st.column_config.TextColumn("NO SPB OUT"),
                        "TGL KIRIM": st.column_config.TextColumn("TGL KIRIM"),
                        "PIC KIRIM": st.column_config.TextColumn("PIC KIRIM"),
                        "TGL DITERIMA": st.column_config.TextColumn("TGL DITERIMA"),
                        "PIC PENERIMA LOG": st.column_config.TextColumn("PIC PENERIMA LOG"),
                        "PIC PENERIMA PLANT": st.column_config.TextColumn("PIC PENERIMA PLANT"),
                    },
                    key="editor_part_repair"
                )

                if st.button("💾 Simpan Perubahan Part Repair ke Google Sheets"):
                    if ws_repair is None:
                        st.error("Koneksi worksheet Part Repair tidak tersedia saat ini.")
                    else:
                        try:
                            batch_updates = []
                            updated_count = 0
                            penginput_aktif = st.session_state.get("username", "")

                            for _, r_ed in edited_rp.iterrows():
                                target_row = int(r_ed["_sheet_row"])
                                lama = raw_repair[target_row - 1] if target_row - 1 < len(raw_repair) else []
                                while len(lama) < len(REPAIR_HEADERS):
                                    lama.append("")

                                vendor_manual = str(r_ed.get("VENDOR") or "").strip()
                                pic_plant_manual = str(r_ed.get("PIC PENERIMA PLANT") or "").strip()
                                baris_baru = [
                                    format_tanggal_seragam(lama[0]),
                                    vendor_manual,
                                    str(lama[2]).strip(),
                                    str(r_ed.get("GI") or "").strip(),
                                    str(r_ed.get("NOMOR RO") or "").strip(),
                                    str(r_ed.get("PURCHASE REQUEST") or "").strip(),
                                    str(lama[6]).strip(),
                                    str(lama[7]).strip(),
                                    str(lama[8]).strip(),
                                    str(lama[9]).strip(),
                                    str(r_ed.get("STATUS") or "").strip(),
                                    str(r_ed.get("NO SPB OUT") or "").strip(),
                                    format_tanggal_seragam(r_ed.get("TGL KIRIM") or ""),
                                    str(r_ed.get("PIC KIRIM") or "").strip(),
                                    format_tanggal_seragam(r_ed.get("TGL DITERIMA") or ""),
                                    str(r_ed.get("PIC PENERIMA LOG") or "").strip(),
                                    pic_plant_manual,
                                ]

                                if baris_baru != lama[:17]:
                                    batch_updates.append({
                                        "range": f"A{target_row}:Q{target_row}",
                                        "values": [baris_baru]
                                    })
                                    updated_count += 1

                            if batch_updates:
                                with st.spinner(f"Menyimpan {updated_count} baris Part Repair..."):
                                    ws_repair.batch_update(batch_updates, value_input_option="USER_ENTERED")
                                tgl_simpan = datetime.today().strftime("%d-%m-%Y")
                                log_rp = st.session_state.get("repair_input_log", {})
                                k_log = (tgl_simpan, penginput_aktif)
                                log_rp[k_log] = log_rp.get(k_log, 0) + updated_count
                                st.session_state.repair_input_log = log_rp
                                bust_cache()
                                st.success(f"🎉 Berhasil meng-update **{updated_count}** baris Part Repair oleh **{penginput_aktif}**! Tekan **R** untuk memuat ulang.")
                            else:
                                st.info("Tidak ada perubahan data Part Repair yang perlu disimpan.")
                        except Exception as e:
                            st.error(f"Gagal menyimpan Part Repair: {e}")
            else:
                st.info("✅ Tidak ada item Part Repair berstatus OPEN saat ini.")

        # --- MODUL PART REPAIR: UPLOAD MASSAL ---
        elif menu == "Upload Massal Repair":
            st.title("📂 Upload Massal Data Part Repair")
            st.caption("Urutan kolom sesuai tabel Excel Part Repair. Tanggal otomatis diseragamkan ke DD-MM-YYYY.")

            st.info(
                "**Urutan Kolom (17 Kolom):**\n\n"
                "1. **TANGGAL** | 2. **VENDOR** | 3. **WORK ORDER** | 4. **GI** | 5. **NOMOR RO** | "
                "6. **PURCHASE REQUEST** | 7. **Material** | 8. **Material Description** | 9. **QTY** | 10. **BUN** | "
                "11. **STATUS** | 12. **NO SPB OUT** | 13. **TGL KIRIM** | 14. **PIC KIRIM** | "
                "15. **TGL DITERIMA** | 16. **PIC PENERIMA LOG** | 17. **PIC PENERIMA PLANT**"
            )

            st.divider()
            tab_rp1, tab_rp2 = st.tabs(["📋 Copy-Paste dari Excel", "📁 Upload File Excel (.xlsx / .csv)"])

            with tab_rp1:
                paste_rp = st.text_area(
                    "Tempel (Paste) baris data Part Repair dari Excel di sini:",
                    height=190,
                    placeholder="04-Feb-25\tMITRA SEJATI EKA PERKASA\t250000034404\t\tRO/01/PLT\t1500704512\t\tCHAIN COUPLING HYDRAULIC MOTOR\t3\tPC\tCLOSE\t08/DN/LOG-SBS/02/2025\t6-Feb-24\tDWI.S\t8-Feb-25\tDWI.S\tSYAFIQ"
                )
                if paste_rp.strip():
                    raw_lines = [line for line in paste_rp.splitlines() if line.strip()]
                    parsed_rows = [line.split("\t") for line in raw_lines]
                    max_cols = max((len(r) for r in parsed_rows), default=0)
                    norm_rows = [r + [""] * (max_cols - len(r)) for r in parsed_rows]

                    headers_rp_prev = [
                        REPAIR_HEADERS[i] if i < len(REPAIR_HEADERS) else f"Kolom {i+1}"
                        for i in range(max_cols)
                    ]
                    df_prev_rp = pd.DataFrame([susun_baris_repair(r)[:max_cols] for r in norm_rows], columns=headers_rp_prev)
                    st.write("👀 **Pratinjau Data Part Repair:**")
                    st.dataframe(df_prev_rp.head(15), use_container_width=True)

                    if st.button("🚀 Simpan Data Part Repair ke Google Sheets"):
                        if ws_repair is None:
                            st.error("Koneksi worksheet Part Repair tidak tersedia saat ini.")
                        else:
                            try:
                                rows_add = []
                                with st.spinner("Menyimpan data Part Repair ke Google Sheets..."):
                                    for r in norm_rows:
                                        baris = susun_baris_repair(r)
                                        if baris[1] or baris[2] or baris[7]:
                                            rows_add.append(baris)
                                    if rows_add:
                                        ws_repair.append_rows(rows_add, value_input_option="USER_ENTERED")
                                        bust_cache()
                                st.success(f"🎉 Berhasil menambahkan **{len(rows_add)}** baris data Part Repair!")
                            except Exception as e:
                                st.error(f"Gagal menyimpan Part Repair: {e}")

            with tab_rp2:
                df_tpl_rp = pd.DataFrame(columns=REPAIR_HEADERS)
                try:
                    tpl_rp_bytes, tpl_rp_mime, tpl_rp_ext = buat_file_excel_bytes(df_tpl_rp, sheet_name="Template Repair")
                    st.download_button(
                        label="📥 Unduh Template Excel Part Repair (.xlsx)",
                        data=tpl_rp_bytes,
                        file_name=f"Template_Part_Repair_WHS{tpl_rp_ext}",
                        mime=tpl_rp_mime
                    )
                except ModuleNotFoundError:
                    st.error("Package `openpyxl` belum terpasang. Tambahkan `openpyxl` ke `requirements.txt` lalu reboot aplikasi.")
                up_rp = st.file_uploader("Pilih file Excel (.xlsx) atau CSV (.csv)", type=["xlsx", "xls", "csv"], key="up_repair_file")
                if up_rp is not None:
                    try:
                        if up_rp.name.endswith((".xlsx", ".xls")):
                            df_up_rp = pd.read_excel(up_rp, dtype=str).fillna("")
                        else:
                            df_up_rp = pd.read_csv(up_rp, sep=None, engine="python", dtype=str).fillna("")

                        st.write("👀 **Pratinjau File Part Repair:**")
                        st.dataframe(df_up_rp.head(15), use_container_width=True)

                        if st.button("🚀 Proses & Masukkan File Part Repair"):
                            if ws_repair is None:
                                st.error("Koneksi worksheet Part Repair tidak tersedia saat ini.")
                            else:
                                rows_add = []
                                for _, row in df_up_rp.iterrows():
                                    baris = susun_baris_repair([str(v).strip() for v in row.values])
                                    if baris[1] or baris[2] or baris[7]:
                                        rows_add.append(baris)
                                if rows_add:
                                    ws_repair.append_rows(rows_add, value_input_option="USER_ENTERED")
                                    bust_cache()
                                st.success(f"🎉 Berhasil mengunggah **{len(rows_add)}** baris data Part Repair!")
                    except Exception as e:
                        st.error(f"Gagal membaca file Part Repair: {e}")

        # --- MODUL PART REPAIR: ARSIP & EXCEL ---
        elif menu == "Arsip Repair & CSV":
            st.title("📜 Arsip Part Repair & Unduh Excel")
            st.caption("Seluruh riwayat Part Repair termasuk yang sudah CLOSE / DONE dalam format Excel (.xlsx).")
            st.divider()

            if len(raw_repair) > 1:
                hdr_rp = raw_repair[0] if len(raw_repair[0]) >= len(REPAIR_HEADERS) else REPAIR_HEADERS
                df_arsip_rp = pd.DataFrame(
                    [susun_baris_repair(r) for r in raw_repair[1:] if any(str(x).strip() for x in r)],
                    columns=hdr_rp[:len(REPAIR_HEADERS)]
                )
                cari_arsip_rp = st.text_input("🔍 Cari Vendor / WO / RO / Material di Arsip Repair:")
                if cari_arsip_rp.strip():
                    mask = (
                        df_arsip_rp["VENDOR"].astype(str).str.contains(cari_arsip_rp.strip(), case=False, na=False)
                        | df_arsip_rp["WORK ORDER"].astype(str).str.contains(cari_arsip_rp.strip(), case=False, na=False)
                        | df_arsip_rp["NOMOR RO"].astype(str).str.contains(cari_arsip_rp.strip(), case=False, na=False)
                        | df_arsip_rp["Material Description"].astype(str).str.contains(cari_arsip_rp.strip(), case=False, na=False)
                    )
                    df_arsip_rp = df_arsip_rp[mask].copy()

                st.dataframe(df_arsip_rp, use_container_width=True)
                st.divider()
                try:
                    rp_excel_bytes, rp_mime, rp_ext = buat_file_excel_bytes(df_arsip_rp, sheet_name="Arsip Part Repair")
                    st.download_button(
                        label="📥 Unduh Arsip Part Repair (Excel .xlsx)",
                        data=rp_excel_bytes,
                        file_name=f"Arsip_Part_Repair_WHS{rp_ext}",
                        mime=rp_mime
                    )
                except ModuleNotFoundError:
                    st.error("Package `openpyxl` belum terpasang. Tambahkan `openpyxl` ke `requirements.txt` lalu reboot aplikasi.")
            else:
                st.info("Belum ada data Part Repair tersimpan di Google Sheets.")

        # --- SUB-HALAMAN OPEN STORAGE ---
        elif menu == "Oli & Storage":
            render_sub_stok(
                ws_stock,
                raw_stock,
                "Oli & Storage",
                "🛢️ Update Stock Aktual: Oli & Storage",
                "Barang milik Stock (SAP) — klik dan isi kolom Fisik (Input Jumlah), SAP, atau KET setiap hari.",
                is_consignment=False
            )

        elif menu == "Tabung Gas":
            render_sub_stok(
                ws_stock,
                raw_stock,
                "Tabung Gas",
                "🧪 Update Stock Aktual: Tabung Gas",
                "Tabung isi & tabung kosong — isi jumlah aktual fisik harian dan update angka SAP jika berubah.",
                is_consignment=False
            )

        elif menu == "Area GET":
            render_sub_stok(
                ws_stock,
                raw_stock,
                "Area GET",
                "⛏️ Update Stock Aktual: Area GET",
                "Barang GET & komponen Stock (SAP) — isi jumlah aktual fisik harian dan update angka SAP jika berubah.",
                is_consignment=False
            )

        elif menu == "Laporan Stock":
            render_laporan_stok(raw_stock, mode_consignment=False)

        elif menu == "Consignment Oli & Grease":
            render_sub_stok(
                ws_stock,
                raw_stock,
                "Consignment Oli & Grease",
                "🟡 Update Stock Aktual: Consignment Oli & Grease",
                "Khusus Consignment Oli & Grease (SWI, EON, ELNUSA, TU) — isi Fisik dan update kolom CONS sesuai transaksi harian.",
                is_consignment=True
            )

        elif menu == "Consignment GET & Komponen":
            render_sub_stok(
                ws_stock,
                raw_stock,
                "Consignment GET & Komponen",
                "🟠 Update Stock Aktual: Consignment GET & Komponen",
                "Khusus Consignment GET & Komponen (BP, KJD, DUMA) — isi Fisik dan update kolom CONS sesuai transaksi harian.",
                is_consignment=True
            )

        elif menu == "Laporan Consignment":
            render_laporan_stok(raw_stock, mode_consignment=True)

        # --- HALAMAN 5: UPLOAD MASSAL EXCEL ---
        elif menu == "Upload Massal Excel":
            st.title("📂 Input Massal Data WO (Super Simpel)")
            st.caption("Format tanggal otomatis diseragamkan ke DD-MM-YYYY (contoh: 04-12-2026) dan kolom Section tidak dipakai.")

            st.info(
                "**Urutan Kolom Tanpa Section:**\n\n"
                "1. **Tanggal WO** | 2. **No WO** *(Wajib)* | 3. **Unit** | "
                "4. **PIC Penerima Doc** | 5. **Tanggal SCH** | 6. **No PR** | 7. **PIC Proses PR** | "
                "8. **Status Supply** | 9. **PIC Penerima Part** | 10. **No GI**\n\n"
                "*Catatan: Kolom yang belum ada datanya boleh dikosongkan saja di Excel.*"
            )

            st.divider()

            tab1, tab2 = st.tabs(["📋 Copy-Paste dari Excel (Paling Cepat)", "📁 Upload File Excel (.xlsx / .csv)"])

            kolom_tanpa_section = [
                "Tanggal WO", "No WO", "Unit",
                "PIC Penerima Doc", "Tanggal SCH", "No PR",
                "PIC Proses PR", "Status Supply", "PIC Penerima Part", "No GI"
            ]

            with tab1:
                st.markdown("1. Blok baris data di Excel (**tanpa baris judul kolom**), lalu tekan **Ctrl + C**.")
                st.markdown("2. Klik kotak di bawah, tekan **Ctrl + V**, lalu cross-check tabel pratinjau sebelum menyimpan.")

                st.divider()

                paste_data = st.text_area(
                    "Tempel (Paste) data dari Excel di sini:",
                    height=200,
                    placeholder="04-12-26\t210000331306\tE52027\tALI\t12-07-26"
                )

                if paste_data.strip():
                    raw_lines = [line for line in paste_data.splitlines() if line.strip()]
                    parsed_rows = [line.split("\t") for line in raw_lines]
                    max_cols = max((len(r) for r in parsed_rows), default=0)
                    normalized_rows = [r + [""] * (max_cols - len(r)) for r in parsed_rows]

                    display_rows = []
                    for r in normalized_rows:
                        r_copy = list(r)
                        if len(r_copy) >= 1:
                            r_copy[0] = format_tanggal_seragam(r_copy[0])
                        if len(r_copy) >= 5:
                            r_copy[4] = format_tanggal_seragam(r_copy[4])
                        display_rows.append(r_copy)

                    if max_cols == 5:
                        headers = ["Tanggal WO", "No WO", "Unit", "PIC Penerima Doc", "Tanggal SCH"]
                    else:
                        headers = [
                            kolom_tanpa_section[i] if i < len(kolom_tanpa_section) else f"Kolom {i+1}"
                            for i in range(max_cols)
                        ]

                    df_paste = pd.DataFrame(display_rows, columns=headers)

                    st.divider()
                    st.write("👀 **Pratinjau Data (Cross-Check Nama Kolom & Tanggal DD-MM-YYYY):**")
                    st.dataframe(df_paste.head(15), use_container_width=True)

                    if st.button("🚀 Simpan Data Copy-Paste ke Google Sheets"):
                        try:
                            existing_data = sheet_part.get_all_values()
                            existing_wos = {row[1].strip().lower() for row in existing_data[1:] if len(row) > 1}

                            rows_to_add = []
                            dup = 0
                            with st.spinner("Sedang melabuhkan data ke Google Sheets..."):
                                for r in normalized_rows:
                                    if len(r) < 2 or not str(r[1]).strip():
                                        continue
                                    no_wo_val = str(r[1]).strip()
                                    if no_wo_val.lower() in existing_wos:
                                        dup += 1
                                        continue
                                    rows_to_add.append(susun_baris_sheet(r))
                                    existing_wos.add(no_wo_val.lower())

                                if rows_to_add:
                                    sheet_part.append_rows(rows_to_add)
                                    bust_cache()

                            st.success(f"🎉 Berhasil memasukkan **{len(rows_to_add)}** data WO ke Google Sheets!")
                            if dup > 0:
                                st.warning(f"⚠️ {dup} data dilewati karena No WO sudah ada.")
                        except Exception as e:
                            st.error(f"Gagal menyimpan data: {e}")

            with tab2:
                st.markdown("Unggah file `.xlsx` atau `.csv` yang berisi baris data WO (tanpa kolom Section).")

                sample_data = pd.DataFrame(columns=kolom_tanpa_section)
                try:
                    sample_bytes, sample_mime, sample_ext = buat_file_excel_bytes(sample_data, sheet_name="Template WO")
                    st.download_button(
                        label="📥 Unduh Format Template Excel (.xlsx)",
                        data=sample_bytes,
                        file_name=f"Template_Upload_WO_WHS{sample_ext}",
                        mime=sample_mime
                    )
                except ModuleNotFoundError:
                    st.error("Package `openpyxl` belum terpasang. Tambahkan `openpyxl` ke `requirements.txt` lalu reboot aplikasi.")

                st.divider()

                uploaded_file = st.file_uploader("Pilih file Excel (.xlsx) atau CSV (.csv)", type=["xlsx", "xls", "csv"])

                if uploaded_file is not None:
                    try:
                        if uploaded_file.name.endswith(('.xlsx', '.xls')):
                            df_upload = pd.read_excel(uploaded_file, dtype=str).fillna("")
                        else:
                            df_upload = pd.read_csv(uploaded_file, sep=None, engine="python", dtype=str).fillna("")

                        if len(df_upload.columns) >= 1:
                            df_upload.iloc[:, 0] = df_upload.iloc[:, 0].apply(format_tanggal_seragam)
                        if len(df_upload.columns) >= 5:
                            df_upload.iloc[:, 4] = df_upload.iloc[:, 4].apply(format_tanggal_seragam)

                        st.divider()
                        st.write("👀 **Pratinjau Data:**")
                        st.dataframe(df_upload.head(15), use_container_width=True)

                        if st.button("🚀 Proses & Masukkan ke Google Sheets"):
                            existing_data = sheet_part.get_all_values()
                            existing_wos = {row[1].strip().lower() for row in existing_data[1:] if len(row) > 1}

                            rows_to_add = []
                            dup = 0
                            with st.spinner("Sedang melabuhkan data ke Google Sheets..."):
                                for _, row in df_upload.iterrows():
                                    vals = [str(v).strip() for v in row.values]
                                    if len(vals) < 2 or not vals[1]:
                                        continue
                                    if vals[1].lower() in existing_wos:
                                        dup += 1
                                        continue
                                    rows_to_add.append(susun_baris_sheet(vals))
                                    existing_wos.add(vals[1].lower())

                                if rows_to_add:
                                    sheet_part.append_rows(rows_to_add)
                                    bust_cache()

                            st.success(f"🎉 Berhasil mengunggah **{len(rows_to_add)}** data WO baru!")
                            if dup > 0:
                                st.warning(f"⚠️ {dup} data dilewati karena No WO sudah ada.")
                    except Exception as e:
                        st.error(f"Gagal membaca file: {e}")
