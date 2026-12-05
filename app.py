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
    """
    Urutan input tanpa Section:
    [0] Tanggal WO, [1] No WO, [2] Unit, [3] PIC Penerima Doc, [4] Tanggal SCH,
    [5] No PR, [6] PIC Proses PR, [7] Status Supply, [8] PIC Penerima Part, [9] No GI

    Urutan kolom Google Sheets (kolom Section dikosongkan):
    [Tanggal WO, No WO, Unit, "", PIC Penerima Doc, Tanggal SCH, No PR, PIC Proses PR, Status Supply, PIC Penerima Part, No GI]
    """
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
    """
    Menentukan apakah suatu baris WO masih OPEN / belum DONE.
    Kolom indeks 8 pada sheet standar adalah STATUS SUPPLY TO USER.
    """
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
        # --- MENU 1: DEK UTAMA (TABEL OPEN + UPDATE LANJUTAN) ---
        if menu == "⚓ Input WO Satuan":
            st.title("🏴‍☠️ Dek Utama: Pencatatan & Update Part Service OPEN")
            st.markdown(f"*Ahoy, **{st.session_state.username}**! Pilih WO yang masih **OPEN / belum DONE** untuk melengkapi No PR dan data lanjutan.*")
            st.divider()

            try:
                all_data = sheet.get_all_values()
            except Exception as e:
                st.error(f"Gagal membaca data Google Sheets: {e}")
                all_data = []

            # Kumpulkan baris yang masih OPEN beserta nomor baris aslinya di sheet (mulai dari baris 2)
            open_records = []
            for idx, r in enumerate(all_data[1:], start=2):
                bersih_r = [str(x).strip() for x in r]
                while len(bersih_r) < 11:
                    bersih_r.append("")
                if bersih_r[1] and is_row_open(bersih_r):
                    open_records.append({
                        "sheet_row": idx,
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

            st.subheader(f"📋 Daftar WO OPEN / Belum DONE ({len(open_records)} data)")

            if open_records:
                cari_open = st.text_input("🔍 Filter cepat No WO / Unit yang masih OPEN:")
                df_open = pd.DataFrame(open_records)
                df_tampil = df_open.drop(columns=["sheet_row"])

                if cari_open.strip():
                    mask = (
                        df_tampil["No WO"].astype(str).str.contains(cari_open.strip(), case=False, na=False)
                        | df_tampil["Unit"].astype(str).str.contains(cari_open.strip(), case=False, na=False)
                    )
                    df_tampil = df_tampil[mask]

                st.dataframe(df_tampil, use_container_width=True)

                st.divider()
                st.subheader("✏️ Input / Update Lanjutan WO OPEN")

                pilihan_list = df_tampil["No WO"].tolist() if not df_tampil.empty else df_open["No WO"].tolist()
                selected_wo = st.selectbox("Pilih No WO yang ingin dilengkapi datanya:", pilihan_list)

                rec_map = {item["No WO"]: item for item in open_records}
                dipilih = rec_map.get(selected_wo, {})

                with st.form("update_open_wo_form"):
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.text_input("No WO Terpilih", value=dipilih.get("No WO", ""), disabled=True)
                        st.text_input("Tanggal WO Diterima", value=dipilih.get("Tanggal WO", ""), disabled=True)
                        st.text_input("Unit", value=dipilih.get("Unit", ""), disabled=True)

                    with col2:
                        no_pr_baru = st.text_input("No PR", value=dipilih.get("No PR", ""))
                        pic_proses_baru = st.text_input("PIC Proses No PR", value=dipilih.get("PIC Proses PR", st.session_state.username))
                        status_opsi = ["OPEN", "WAITING", "PROCESS", "COMPLETED", "DONE"]
                        status_saat_ini = dipilih.get("Status Supply", "OPEN").upper()
                        idx_status = status_opsi.index(status_saat_ini) if status_saat_ini in status_opsi else 0
                        status_baru = st.selectbox("Status Supply to User", status_opsi, index=idx_status)

                    with col3:
                        pic_terima_part_baru = st.text_input("PIC Penerima Part", value=dipilih.get("PIC Penerima Part", ""))
                        no_gi_baru = st.text_input("No GI", value=dipilih.get("No GI", ""))
                        st.text_input("PIC Penerima Doc. WO", value=dipilih.get("PIC Penerima Doc", ""), disabled=True)

                    simpan_update = st.form_submit_button("💾 Simpan Perubahan ke Google Sheets")

                    if simpan_update:
                        try:
                            target_row = dipilih["sheet_row"]
                            # Pertahankan kolom A-F (indeks 0-5) dan update kolom G-K (kolom 7-11 di sheet)
                            baris_lama = all_data[target_row - 1]
                            while len(baris_lama) < 11:
                                baris_lama.append("")

                            baris_baru = [
                                format_tanggal_seragam(baris_lama[0]),
                                baris_lama[1],
                                baris_lama[2],
                                "",
                                baris_lama[4],
                                format_tanggal_seragam(baris_lama[5]),
                                no_pr_baru.strip(),
                                pic_proses_baru.strip(),
                                status_baru.strip(),
                                pic_terima_part_baru.strip(),
                                no_gi_baru.strip()
                            ]
                            sheet.update(f"A{target_row}:K{target_row}", [baris_baru])
                            st.success(f"🎉 Data No WO **{selected_wo}** berhasil di-update ke Google Sheets!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Gagal meng-update data: {e}")
            else:
                st.info("✅ Tidak ada data WO berstatus OPEN / belum DONE saat ini.")

        # --- MENU 2: INPUT MASSAL (COPY-PASTE / EXCEL) ---
        elif menu == "📂 Upload Massal Excel":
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
                            existing_data = sheet.get_all_values()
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
                                    sheet.append_rows(rows_to_add)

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
                            existing_data = sheet.get_all_values()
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
                                    sheet.append_rows(rows_to_add)

                            st.success(f"🎉 Berhasil mengunggah **{len(rows_to_add)}** data WO baru!")
                            if dup > 0:
                                st.warning(f"⚠️ {dup} data dilewati karena No WO sudah ada.")
                    except Exception as e:
                        st.error(f"Gagal membaca file: {e}")

        # --- MENU 3: MONITORING & ARSIP DATA ---
        elif menu == "📜 Monitoring & Arsip Data":
            st.title("📜 Monitoring Arsip WO Warehouse")
            st.divider()
            try:
                all_data = sheet.get_all_values()
                if len(all_data) > 1:
                    raw_headers = all_data[0]
                    df = pd.DataFrame(all_data[1:], columns=raw_headers)

                    cols_to_drop = [c for c in df.columns if c.strip().lower() == "section"]
                    if cols_to_drop:
                        df = df.drop(columns=cols_to_drop)

                    for col_name in df.columns:
                        if "tanggal" in col_name.lower():
                            df[col_name] = df[col_name].apply(format_tanggal_seragam)

                    search = st.text_input("🔍 Cari Nomor WO:")
                    if search:
                        df = df[df.iloc[:, 1].astype(str).str.contains(search, case=False, na=False)]

                    st.dataframe(df, use_container_width=True)

                    st.divider()
                    csv_data = df.to_csv(index=False, sep=';').encode('utf-8')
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
