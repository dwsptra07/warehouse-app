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
    </style>
""", unsafe_allow_html=True)

# --- KONEKSI GOOGLE SHEETS ---
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

@st.cache_resource
def init_connection():
    try:
        if hasattr(st, "secrets") and "gcp_service_account" in st.secrets:
            creds_dict = dict(st.secrets["gcp_service_account"])
            creds_dict["private_key"] = creds_dict["private_key"].replace("\\n", "\n")
            creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
        else:
            creds = Credentials.from_service_account_file("credentials.json", scopes=SCOPES)

        client = gspread.authorize(creds)
        spreadsheet = client.open("Monitoring Serah Terima Part Service")
        sheet = spreadsheet.get_worksheet(0)
        return sheet
    except Exception as e:
        st.error(f"Detail Error Koneksi: {e}")
        return None

sheet = init_connection()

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

def is_row_open(row_vals):
    status = str(row_vals[8]).strip().upper() if len(row_vals) > 8 else ""
    selesai_tags = {"DONE", "COMPLETED", "CLOSE", "CLOSED", "SELESAI"}
    return status not in selesai_tags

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

# --- TAMPILAN LOGIN SIDEBAR ---
st.sidebar.markdown("# 🏴‍☠️ WAREHOUSE SYSTEM WHS")
st.sidebar.markdown("---")

if not st.session_state.logged_in:
    st.sidebar.subheader("🔐 Login Tim Warehouse")
    input_user = st.sidebar.selectbox("Pilih Nama", list(AKUN_KRU.keys()))
    input_pass = st.sidebar.text_input("Password", type="password")

    if st.sidebar.button("⚓ Masuk Aplikasi"):
        if input_pass == AKUN_KRU[input_user]["pass"]:
            st.session_state.logged_in = True
            st.session_state.username = input_user
            st.session_state.role = AKUN_KRU[input_user]["role"]
            st.rerun()
        else:
            st.sidebar.error("❌ Password salah!")

    st.title("🏴‍☠️ PUSAT LOGISTIK & SERAH TERIMA PART SERVICE")
    st.markdown("### *Silakan login melalui panel di sebelah kiri untuk mulai mencatat.*")

else:
    role_badge = "👑 KAPTEN" if st.session_state.role == "Kapten" else "⚓ TIM WAREHOUSE"
    st.sidebar.success(f"🟢 **{st.session_state.username}**\n\n*{role_badge}*")

    if st.sidebar.button("🚪 Keluar (Logout)"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.role = ""
        st.rerun()

    st.sidebar.markdown("---")
    menu = st.sidebar.radio("🗺️ Menu Navigasi:", [
        "⚓ Input WO Satuan",
        "📂 Upload Massal Excel",
        "📜 Monitoring & Arsip Data"
    ])

    if sheet is None:
        st.error("❌ Google Sheets belum terhubung. Periksa kembali menu Secrets di Streamlit Cloud!")
    else:
        # --- MENU 1: DEK UTAMA (EDIT LANGSUNG DI TABEL OPEN) ---
        if menu == "⚓ Input WO Satuan":
            st.title("🏴‍☠️ Dek Utama: Update Part Service OPEN")
            st.caption("Klik langsung sel No PR, PIC Proses PR, Status Supply, PIC Penerima Part, atau No GI pada tabel di bawah, lalu simpan.")
            st.divider()

            try:
                all_data = sheet.get_all_values()
            except Exception as e:
                st.error(f"Gagal membaca data Google Sheets: {e}")
                all_data = []

            open_records = []
            for idx, r in enumerate(all_data[1:], start=2):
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
