import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime, date

# --- PENGATURAN TAMPILAN & TEMA BAJAK LAUT ---
st.set_page_config(
    page_title="Pusat Logistik Bajak Laut - Warehouse",
    page_icon="🏴‍☠️",
    layout="wide"
)

st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    section[data-testid="stSidebar"] {
        background-color: #0b101b;
        border-right: 1px solid #1f293a;
    }
    .stButton>button {
        background-color: #d4af37;
        color: #000000;
        font-weight: bold;
        border-radius: 8px;
        border: 1px solid #b8860b;
    }
    .stButton>button:hover {
        background-color: #f1c40f;
        color: #000000;
    }
    .sub-menu-label {
        font-size: 0.75rem;
        letter-spacing: 0.08em;
        color: #94a3b8;
        font-weight: 700;
        margin-top: 0.4rem;
        margin-bottom: 0.2rem;
    }
    .cons-badge {
        background-color: #eab308;
        color: #000000;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: 800;
        display: inline-block;
        margin-bottom: 8px;
    }
    </style>
""", unsafe_allow_html=True)

# --- KONEKSI GOOGLE SHEETS ---
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

@st.cache_resource
def init_spreadsheet():
    try:
        if hasattr(st, "secrets") and "gcp_service_account" in st.secrets:
            creds_dict = dict(st.secrets["gcp_service_account"])
            creds_dict["private_key"] = creds_dict["private_key"].replace("\\n", "\n")
            creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
        else:
            creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)

        client = gspread.authorize(creds)
        return client.open("Monitoring Serah Terima Part Service")
    except Exception as e:
        st.error(f"Detail Error Koneksi: {e}")
        return None

spreadsheet = init_spreadsheet()

STOCK_HEADERS = [
    "Tanggal Update", "Sub Area", "Kategori", "Material",
    "Material Description", "Fisik", "SAP / CONS", "Deviasi", "BUn", "KET"
]

# Daftar lengkap item sesuai foto Excel (Stock SAP & Consignment CONS dipisah jelas)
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

    # ================= 3. AREA GET & KOMPONEN (STOCK) =================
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

    # ================= 4. CONSIGNMENT - STOCK OLI & GREASE =================
    ("Consignment", "🟡 CONSIGNMENT", "1400000344", "ADBLUE (LB-DEF1000) @200L DRUM", "0", "L", "CONSIGNMENT SWI"),
    ("Consignment", "🟡 CONSIGNMENT", "1400000100", "DEGREASER / EONWASH 500", "8000", "L", "CONSIGNMENT EON"),
    ("Consignment", "🟡 CONSIGNMENT", "1400000088", "OLI MEDITRAN SX PLUS 15W-40 CI4 (IBC)", "15000", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment", "🟡 CONSIGNMENT", "1400000270", "OLI TRANSLIK HD 30 MIN 30 (IBC)", "12000", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment", "🟡 CONSIGNMENT", "1400000263", "OLI RORED HDA MIN 85W-140 GL-5 (IBC)", "5000", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment", "🟡 CONSIGNMENT", "1400000291", "OLI TURALIK XT 46 (IBC)", "8000", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment", "🟡 CONSIGNMENT", "1400000269", "OLI TRANSLIK HD 50 MIN 50 (IDRUM)", "209", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment", "🟡 CONSIGNMENT", "1400000269", "OLI TRANSLIK HD 50 MIN 50 (IBC)", "4000", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment", "🟡 CONSIGNMENT", "1400000317", "OLI TRANSLIK FD 1 SAE 60", "7000", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment", "🟡 CONSIGNMENT", "1400000262", "OLI MEDITRAN S MIN 10W CF-2/SF (IBC)", "3000", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment", "🟡 CONSIGNMENT", "1400000306", "OLI RORED EPA MIN 90 GL-4 209L (DRUM)", "209", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment", "🟡 CONSIGNMENT", "1400000318", "OLI TRANSLIK FD 1 SAE 60 (DRUM)", "1400", "L", "CONSIGNMENT ELNUSA"),
    ("Consignment", "🟡 CONSIGNMENT", "365-8397", "COOLANT CAT DRUM @200 LITER", "600", "L", "CONSIGNMENT TU"),

    # ================= 5. CONSIGNMENT - GET & KOMPONEN =================
    ("Consignment", "🟡 CONSIGNMENT", "KOM-2357012140", "CUTTING EDGE 825", "2", "PC", "CONSIGNMENT BP"),
    ("Consignment", "🟡 CONSIGNMENT", "UTP-T2057019570", "TOOTH BUCKET PC 200", "0", "PC", "CONSIGNMENT BP"),
    ("Consignment", "🟡 CONSIGNMENT", "UTP-0924402496", "PIN TOOTH BUCKET PC 200", "0", "PC", "CONSIGNMENT BP"),
    ("Consignment", "🟡 CONSIGNMENT", "UTP-20Y7014520", "ADAPTER PC200", "14", "PC", "CONSIGNMENT BP"),
    ("Consignment", "🟡 CONSIGNMENT", "KOM-1757026310", "CUTTING EDGE D155", "0", "PC", "CONSIGNMENT BP"),
    ("Consignment", "🟡 CONSIGNMENT", "KOM-1757122272", "END BIT LH D155", "1", "PC", "CONSIGNMENT BP"),
    ("Consignment", "🟡 CONSIGNMENT", "KOM-1757122282", "END BIT RH D155", "1", "PC", "CONSIGNMENT BP"),
    ("Consignment", "🟡 CONSIGNMENT", "KOM-1507021346", "END BIT RH D85", "0", "PC", "CONSIGNMENT BP"),
    ("Consignment", "🟡 CONSIGNMENT", "KOM-1507021356", "END BIT LH D85", "2", "PC", "CONSIGNMENT BP"),
    ("Consignment", "🟡 CONSIGNMENT", "KOM-1547011314", "CUTTING EDGE D85", "8", "PC", "CONSIGNMENT BP"),
    ("Consignment", "🟡 CONSIGNMENT", "1500001908", "TOOTH K-PRIME P200T PC2000", "36", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "1000002502", "PIN TOOTH PC 2000 NON GENUINE", "34", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "924402496", "PIN ASSY (USE 09244-02496L)", "49", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "205-70-19570", "TOOTH BUCKET PC200", "54", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "1500002856", "TOOTH PC1250 KPRIME NON GEN (P120T)", "25", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "1000006006", "PIN TOOTH PC1250 KPRIME NON GEN (P120P)", "24", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "368-3868", "TOOTH BUCKET PENETRATION CAT395", "21", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "235-785-1310", "POINT RIPPER GD825 (ITC 235-785-1260)", "2", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "234-785-1121", "POINT REAPER GD705", "6", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "113-78-21170", "PIN REAPER GD705", "2", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "195-78-71320", "POINT RIPPER D375", "4", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "175-78-31230", "POINT RIPPER D155 (ITC 775-78-A1220)", "3", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "195-78-71360", "PIN", "2", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "20Y-70-14520", "ADAPTER PC200", "0", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "20Y-30-00323", "IDLER PC200", "0", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "09244-02508", "PIN ASSY POINT RIPPER", "4", "PC", "CONSIGNMENT KJD"),
    ("Consignment", "🟡 CONSIGNMENT", "1500002566", "CYL BUCKET PC1250SP-8R LH (707-01-0J750)", "1", "PC", "CONSIGMENT DUMA"),
    ("Consignment", "🟡 CONSIGNMENT", "1500002567", "CYL BUCKET PC1250SP-8R RH (707-01-0J760)", "2", "PC", "CONSIGMENT DUMA"),
    ("Consignment", "🟡 CONSIGNMENT", "1500000244", "CYL BUCKET LH-RH PC2000-8 (707-01-0K790)", "0", "PC", "CONSIGMENT DUMA"),
    ("Consignment", "🟡 CONSIGNMENT", "1500000241", "CYL BOOM LH PC2000-8 (707-01-0K751)", "
