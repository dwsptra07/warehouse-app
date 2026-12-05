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
    "Tanggal Update", "Area", "Material", "Material Description",
    "Fisik", "SAP / CONS", "Deviasi", "BUn", "KET", "PIC", "Status"
]

DEFAULT_STOCK_ITEMS = [
    # Oli & Storage
    ("Oli Storage", "1400000133", "SUPER COOLANT, KOMATSU SYCG-AF-NACDM", "800", "L", ""),
    ("Oli Storage", "1400000014", "GREASE EP2 GADUS S2 V220_2 (DRUM)", "2160", "KG", ""),
    ("Oli Storage", "1400000290", "GREASE GADUS S2 MOLY V460D_2 (DRUM)", "1080", "KG", ""),
    ("Oli Storage", "437-8211", "COOLANT CAT ELC DRUM @200 LITER", "0", "L", ""),
    ("Oli Storage", "365-8397", "COOLANT CAT DRUM @200 LITER", "200", "L", ""),
    ("Oli Storage", "1400000164", "GREASE EP2 GADUS S2 V220_2 (BIN)", "0", "KG", ""),
    ("Oli Storage", "1400000289", "GREASE GADUS S2 MOLY V460D_2 (BIN)", "1620", "KG", ""),
    ("Oli Storage", "3658396:AA", "COOLANT CAT (PAIL)", "0", "L", ""),
    ("Oli Storage", "1400000085", "OLI SHELL CORENA S4 R46", "120", "L", ""),
    ("Oli Storage", "1400000269", "OLI TRANSLIK HD 50 MIN 50 (IBC)", "641", "L", ""),
    ("Oli Storage", "1400000248", "BLUE CLEANER RR DEGREASER", "0", "L", ""),
    ("Oli Storage", "1400000171", "DUSTBLOCK 901 @1.000 LITER", "1000", "L", ""),
    ("Oli Storage", "IBC-KOSONG", "IBC KOSONG", "", "PC", ""),
    ("Oli Storage", "BIN-220", "GREASE BIN KOSONG 220", "", "PC", ""),
    ("Oli Storage", "BIN-460", "GREASE BIN KOSONG 460", "", "PC", ""),
    # Tabung
    ("Tabung", "1200000021", "ACETYLENE", "10", "TBG", ""),
    ("Tabung", "1200000259", "OKSIGEN", "16", "TBG", ""),
    ("Tabung", "1200000468", "NITROGEN", "5", "TBG", ""),
    ("Tabung", "1200002131", "KARBONDIOKSIDA (CO2)", "3", "TBG", ""),
    ("Tabung", "TBG-KOSONG-ACE", "TABUNG KOSONG - ACETYLENE", "8", "TBG", ""),
    ("Tabung", "TBG-KOSONG-OKS", "TABUNG KOSONG - OKSIGEN", "12", "TBG", ""),
    ("Tabung", "TBG-KOSONG-NIT", "TABUNG KOSONG - NITROGEN", "3", "TBG", ""),
    ("Tabung", "TBG-KOSONG-CO2", "TABUNG KOSONG - KARBONDIOKSIDA (CO2)", "0", "TBG", ""),
    # Area GET
    ("Area GET", "235-785-1310", "POINT RIPPER GD825 (ITC 235-785-1260)", "0", "PC", ""),
    ("Area GET", "775-78-A1220", "POINT RIPPER D155 (ITC 175-78-31230)", "0", "PC", ""),
    ("Area GET", "175-78-31230", "POINT RIPPER D155 (ITC 775-78-A1220)", "0", "PC", ""),
    ("Area GET", "P200T", "TOOTH BUCKET PC2000 (K PRIME)", "0", "PC", ""),
    ("Area GET", "P200P", "PIN TOOTH PC2000 (K PRIME)", "0", "PC", ""),
    ("Area GET", "P050T", "TOOTH BUCKET PC500 (K PRIME)", "25", "PC", ""),
    ("Area GET", "P050P", "PIN TOOTH BUCKET KPRIME PC500", "25", "PC", ""),
    ("Area GET", "P120P", "PIN TOOTH BUCKET KPRIME PC1250", "0", "PC", ""),
    ("Area GET", "P120T", "TIGER TOOTH PC1250 KPRIME", "0", "PC", ""),
    ("Area GET", "208-30-00140", "RECOIL SPRING ASSY PC400-8", "2", "PC", ""),
    ("Area GET", "20Y-30-00660", "RECOIL SPRING ASSY PC200", "2", "PC", ""),
    ("Area GET", "234-70-12710", "CUTTING EDGE 705", "0", "PC", ""),
    ("Area GET", "KOM-1507021356", "END BIT LH D85", "0", "PC", ""),
    ("Area GET", "14X-30-00531", "RECOIL SPRING ASSY D85", "1", "PC", ""),
    ("Area GET", "627-1304", "PUMP-GP", "1", "PC", ""),
    ("Area GET", "591-0774", "MOTOR SWING", "1", "PC", ""),
    ("Area GET", "607-5657", "SWING FRONT WITHOUT MOTOR", "0", "PC", ""),
    ("Area GET", "587-4966", "MOTOR-GP", "1", "PC", ""),
    ("Area GET", "1500002069", "TRANSMISSION S/N KYD 777E", "0", "PC", ""),
    ("Area GET", "227-6099", "SWING CIRCLE E395", "0", "PC", ""),
    ("Area GET", "1500002640", "CYLINDER BOOM CAT395 (564-4924)", "1", "PC", ""),
]

def get_or_create_stock_ws(ss):
    if ss is None:
        return None
    today_str = datetime.today().strftime("%d-%m-%Y")
    try:
        ws = ss.worksheet("Monitoring Oli Tabung & GET")
    except gspread.WorksheetNotFound:
        ws = ss.add_worksheet(title="Monitoring Oli Tabung & GET", rows=300, cols=15)
        ws.append_row(STOCK_HEADERS)

    existing = ws.get_all_values()
    if not existing:
        ws.append_row(STOCK_HEADERS)
        existing = [STOCK_HEADERS]

    if len(existing) == 1:
        seed_rows = [
            [
                today_str, area, mat, desc,
                "", ref_val, "", bun, ket, "", "OPEN"
            ]
            for area, mat, desc, ref_val, bun, ket in DEFAULT_STOCK_ITEMS
        ]
        if seed_rows:
            ws.append_rows(seed_rows, value_input_option="USER_ENTERED")
    return ws

sheet_part = spreadsheet.get_worksheet(0) if spreadsheet is not None else None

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

if "active_page" not in st.session_state:
    st.session_state.active_page = "Dek Utama"

def pilih_halaman(nama_halaman):
    st.session_state.active_page = nama_halaman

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
            st.session_state.active_page = "Dek Utama"
            st.rerun()
        else:
            st.sidebar.error("❌ Password salah!")

    st.title("🏴‍☠️ PUSAT LOGISTIK & SERAH TERIMA PART SERVICE")
    st.markdown("### *Silakan login melalui panel di sebelah kiri untuk mulai mencatat.*")

else:
    role_badge = "👑 KAPTEN" if st.session_state.role == "Kapten" else "⚓ TIM WAREHOUSE"
    st.sidebar.success(f"🟢 **{st.session_state.username}**\n\n*{role_badge}*")

    if st.sidebar.button("🚪 LOGOUT", use_container_width=True):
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
        if st.button("📜 Arsip & Unduh CSV", use_container_width=True):
            pilih_halaman("Arsip & Unduh CSV")

    with st.sidebar.expander("🛢️⛏️ OLI, TABUNG & GET", expanded=True):
        if st.button("📊 Monitoring Oli, Tabung & GET", use_container_width=True):
            pilih_halaman("Monitoring Oli, Tabung & GET")

    menu = st.session_state.active_page

    if sheet_part is None:
        st.error("❌ Google Sheets belum terhubung. Periksa kembali menu Secrets di Streamlit Cloud!")
    else:
        ws_stock = get_or_create_stock_ws(spreadsheet)

        # --- HALAMAN 1: DEK UTAMA (HANYA GRAFIK) ---
        if menu == "Dek Utama":
            st.title("🏴‍☠️ Dek Utama: Grafik Progres Warehouse")
            st.caption(f"Kru aktif: **{st.session_state.username}** — Ringkasan visual status pekerjaan.")
            st.divider()

            try:
                all_part_data = sheet_part.get_all_values()
            except Exception as e:
                st.error(f"Gagal membaca data Part Service: {e}")
                all_part_data = []

            part_open = 0
            part_done = 0
            for r in all_part_data[1:]:
                bersih_r = [str(x).strip() for x in r]
                while len(bersih_r) < 11:
                    bersih_r.append("")
                if bersih_r[1]:
                    if is_row_open(bersih_r):
                        part_open += 1
                    else:
                        part_done += 1

            stock_rows = ws_stock.get_all_values()[1:] if ws_stock else []
            valid_stock = [
                r for r in stock_rows
                if (len(r) > 2 and str(r[2]).strip()) or (len(r) > 3 and str(r[3]).strip())
            ]
            stock_open = sum(
                1 for r in valid_stock
                if str(r[10] if len(r) > 10 else "").strip().upper() not in {"DONE", "COMPLETED", "CLOSE", "CLOSED", "SELESAI"}
            )
            stock_done = max(len(valid_stock) - stock_open, 0)

            k1, k2, k3, k4 = st.columns(4)
            k1.metric("⚙️ Part Service OPEN", part_open)
            k2.metric("✅ Part Service DONE", part_done)
            k3.metric("🛢️⛏️ Oli, Tabung & GET OPEN", stock_open)
            k4.metric("✅ Oli, Tabung & GET DONE", stock_done)

            st.divider()

            df_chart = pd.DataFrame({
                "Kategori Monitoring": ["Monitoring Part Service", "Monitoring Oli, Tabung & GET"],
                "OPEN / Belum Selesai": [part_open, stock_open],
                "DONE / Selesai": [part_done, stock_done],
            }).set_index("Kategori Monitoring")

            st.subheader("📊 Grafik Perbandingan OPEN vs DONE")
            st.bar_chart(df_chart, height=340)

        # --- HALAMAN 2: MONITORING PART SERVICE (KHUSUS TABEL OPEN EDIT LANGSUNG) ---
        elif menu == "Monitoring Part Service":
            st.title("⚙️ Monitoring Part Service")
            st.caption("Klik langsung sel No PR, PIC Proses PR, Status Supply, PIC Penerima Part, atau No GI pada tabel OPEN, lalu simpan.")
            st.divider()

            try:
                all_part_data = sheet_part.get_all_values()
            except Exception as e:
                st.error(f"Gagal membaca data Google Sheets: {e}")
                all_part_data = []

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
                            st.success(f"🎉 Berhasil meng-update **{updated_count}** baris WO! Tekan **R** untuk memuat ulang data terbaru.")
                        else:
                            st.info("Tidak ada perubahan data yang perlu disimpan.")
                    except Exception as e:
                        st.error(f"Gagal menyimpan perubahan: {e}")
            else:
                st.info("✅ Tidak ada data WO berstatus OPEN / belum DONE saat ini.")

        # --- HALAMAN 3: ARSIP & UNDUH CSV ---
        elif menu == "Arsip & Unduh CSV":
            st.title("📜 Arsip & Unduh CSV")
            st.caption("Lihat seluruh arsip WO dan unduh laporan dalam format CSV.")
            st.divider()
            try:
                all_part_data = sheet_part.get_all_values()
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
                    csv_data = df_arsip.to_csv(index=False, sep=';').encode('utf-8')
                    st.download_button(
                        label="📥 Unduh Laporan (CSV/Excel)",
                        data=csv_data,
                        file_name="Monitoring_Part_Service_WHS.csv",
                        mime="text/csv"
                    )
                else:
                    st.info("Belum ada data tersimpan di Google Sheets.")
            except Exception as e:
                st.warning(f"Gagal memuat data: {e}")

        # --- HALAMAN 4: MONITORING OLI, TABUNG & GET ---
        elif menu == "Monitoring Oli, Tabung & GET":
            st.title("🛢️⛏️ Monitoring Oli, Tabung & GET")
            st.caption("Daftar item Oli Storage, Tabung, dan Area GET sudah tersedia — teman-teman tinggal klik dan isi jumlah Fisik, KET, atau Status.")
            st.divider()

            try:
                raw_stock = ws_stock.get_all_values() if ws_stock else []
            except Exception as e:
                st.error(f"Gagal membaca data stok: {e}")
                raw_stock = []

            stock_records = []
            for idx, r in enumerate(raw_stock[1:], start=2):
                bersih = [str(x).strip() for x in r]
                while len(bersih) < 11:
                    bersih.append("")
                if bersih[2] or bersih[3]:
                    stock_records.append({
                        "_sheet_row": idx,
                        "Tanggal Update": format_tanggal_seragam(bersih[0]) or datetime.today().strftime("%d-%m-%Y"),
                        "Area": bersih[1] or "Oli Storage",
                        "Material": bersih[2],
                        "Material Description": bersih[3],
                        "Fisik": bersih[4],
                        "SAP / CONS": bersih[5],
                        "Deviasi": bersih[6] if bersih[6] != "" else str(hitung_deviasi(bersih[4], bersih[5])),
                        "BUn": bersih[7],
                        "KET": bersih[8],
                        "PIC": bersih[9] or st.session_state.username,
                        "Status": bersih[10] or "OPEN",
                    })

            col_f1, col_f2 = st.columns([1, 2])
            with col_f1:
                filter_area = st.selectbox(
                    "Filter Area:",
                    ["Semua Area", "Oli Storage", "Tabung", "Area GET"]
                )
            with col_f2:
                cari_item = st.text_input("🔍 Cari Material / Nama Item:")

            df_stock = pd.DataFrame(stock_records) if stock_records else pd.DataFrame(columns=[
                "_sheet_row", "Tanggal Update", "Area", "Material", "Material Description",
                "Fisik", "SAP / CONS", "Deviasi", "BUn", "KET", "PIC", "Status"
            ])

            if not df_stock.empty:
                if filter_area != "Semua Area":
                    df_stock = df_stock[df_stock["Area"] == filter_area].copy()
                if cari_item.strip():
                    mask_s = (
                        df_stock["Material"].astype(str).str.contains(cari_item.strip(), case=False, na=False)
                        | df_stock["Material Description"].astype(str).str.contains(cari_item.strip(), case=False, na=False)
                    )
                    df_stock = df_stock[mask_s].copy()

            edited_stock = st.data_editor(
                df_stock,
                hide_index=True,
                num_rows="fixed",
                use_container_width=True,
                column_config={
                    "_sheet_row": None,
                    "Tanggal Update": st.column_config.TextColumn("Tanggal Update", disabled=True),
                    "Area": st.column_config.TextColumn("Area", disabled=True),
                    "Material": st.column_config.TextColumn("Material", disabled=True),
                    "Material Description": st.column_config.TextColumn("Material Description", disabled=True),
                    "Fisik": st.column_config.TextColumn("Fisik (Input Jumlah)"),
                    "SAP / CONS": st.column_config.TextColumn("SAP / CONS", disabled=True),
                    "Deviasi": st.column_config.TextColumn("Deviasi", disabled=True),
                    "BUn": st.column_config.TextColumn("BUn", disabled=True),
                    "KET": st.column_config.TextColumn("KET"),
                    "PIC": st.column_config.TextColumn("PIC"),
                    "Status": st.column_config.SelectboxColumn("Status", options=["OPEN", "DONE"]),
                },
                key="editor_oli_tabung_get"
            )

            if st.button("💾 Simpan Input Stok ke Google Sheets"):
                try:
                    batch_updates = []
                    updated_count = 0
                    today_now = datetime.today().strftime("%d-%m-%Y")

                    for _, r_ed in edited_stock.iterrows():
                        target_row = int(r_ed["_sheet_row"])
                        lama = raw_stock[target_row - 1] if target_row - 1 < len(raw_stock) else []
                        while len(lama) < 11:
                            lama.append("")

                        fisik_val = str(r_ed.get("Fisik") or "").strip()
                        ref_val = str(r_ed.get("SAP / CONS") or lama[5] or "").strip()
                        dev_val = str(hitung_deviasi(fisik_val, ref_val))
                        ket_val = str(r_ed.get("KET") or "").strip()
                        status_val = str(r_ed.get("Status") or "OPEN").strip()

                        pic_val = str(r_ed.get("PIC") or "").strip()
                        if (fisik_val or ket_val or status_val == "DONE") and not pic_val:
                            pic_val = st.session_state.username

                        tgl_val = (
                            today_now
                            if (
                                fisik_val != str(lama[4]).strip()
                                or ket_val != str(lama[8]).strip()
                                or status_val != str(lama[10]).strip()
                            )
                            else (format_tanggal_seragam(lama[0]) or today_now)
                        )

                        baris_baru = [
                            tgl_val,
                            str(lama[1]).strip(),
                            str(lama[2]).strip(),
                            str(lama[3]).strip(),
                            fisik_val,
                            ref_val,
                            dev_val,
                            str(lama[7]).strip(),
                            ket_val,
                            pic_val,
                            status_val,
                        ]

                        if baris_baru != lama[:11]:
                            batch_updates.append({
                                "range": f"A{target_row}:K{target_row}",
                                "values": [baris_baru]
                            })
                            updated_count += 1

                    if batch_updates:
                        with st.spinner(f"Menyimpan {updated_count} baris stok sekaligus..."):
                            ws_stock.batch_update(batch_updates, value_input_option="USER_ENTERED")
                        st.success(f"🎉 Berhasil menyimpan **{updated_count}** baris stok! Tekan **R** untuk memuat ulang data terbaru.")
                    else:
                        st.info("Tidak ada perubahan jumlah stok yang perlu disimpan.")
                except Exception as e:
                    st.error(f"Gagal menyimpan data stok: {e}")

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

                            st.success(f"🎉 Berhasil memasukkan **{len(rows_to_add)}** data WO ke Google Sheets!")
                            if dup > 0:
                                st.warning(f"⚠️ {dup} data dilewati karena No WO sudah ada.")
                        except Exception as e:
                            st.error(f"Gagal menyimpan data: {e}")

            with tab2:
                st.markdown("Unggah file `.xlsx` atau `.csv` yang berisi baris data WO (tanpa kolom Section).")

                sample_data = pd.DataFrame(columns=kolom_tanpa_section)
                csv_sample = sample_data.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📥 Unduh Format Template CSV (Tanpa Section)",
                    data=csv_sample,
                    file_name="Template_Upload_WO_WHS.csv",
                    mime="text/csv"
                )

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

                            st.success(f"🎉 Berhasil mengunggah **{len(rows_to_add)}** data WO baru!")
                            if dup > 0:
                                st.warning(f"⚠️ {dup} data dilewati karena No WO sudah ada.")
                    except Exception as e:
                        st.error(f"Gagal membaca file: {e}")
