import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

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
        # --- MENU 1: INPUT WO SATUAN ---
        if menu == "⚓ Input WO Satuan":
            st.title("🏴‍☠️ Dek Utama: Pencatatan Part Service")
            st.markdown(f"*Ahoy, **{st.session_state.username}**! Catat harta karun Part Service baru di sini.*")
            st.divider()
            
            with st.form("entry_form", clear_on_submit=True):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    tgl_wo = st.date_input("Tanggal WO Diterima", value=datetime.today())
                    no_wo = st.text_input("No WO (Wajib Diisi)")
                    unit = st.selectbox("Unit", ["TL5122", "EX2000", "HD785", "PC1250", "Lainnya"])
                    section = st.selectbox("Section", ["SUPPORT", "PRODUCTION", "PLANT", "LOGISTICS"])
                    
                with col2:
                    pic_terima_doc = st.text_input("PIC Penerima Doc. WO", value=st.session_state.username)
                    tgl_sch = st.date_input("Tanggal SCH Service", value=datetime.today())
                    no_pr = st.text_input("No PR", value="STOCK")
                    
                with col3:
                    pic_proses_pr = st.text_input("PIC Proses No PR")
                    status_supply = st.selectbox("Status Supply to User", ["WAITING", "PROCESS", "COMPLETED"])
                    pic_terima_part = st.text_input("PIC Penerima Part")
                    no_gi = st.text_input("No GI")
                    
                submit_button = st.form_submit_button("🚀 Labuhkan Data ke Google Sheets")
                
                if submit_button:
                    if not no_wo.strip():
                        st.warning("⚠️ Nomor WO wajib diisi!")
                    else:
                        try:
                            existing_data = sheet.get_all_values()
                            is_duplicate = any(
                                len(row) > 1 and row[1].strip().lower() == no_wo.strip().lower()
                                for row in existing_data[1:]
                            )
                            
                            if is_duplicate:
                                st.error(f"❌ Gagal! Nomor WO **{no_wo}** sudah tercatat sebelumnya.")
                            else:
                                row_data = [
                                    str(tgl_wo), no_wo.strip(), unit, section,
                                    pic_terima_doc, str(tgl_sch), no_pr,
                                    pic_proses_pr, status_supply, pic_terima_part, no_gi
                                ]
                                sheet.append_row(row_data)
                                st.success(f"🎉 Data No WO **{no_wo}** berhasil disimpan ke Google Sheets!")
                        except Exception as e:
                            st.error(f"Gagal menyimpan data: {e}")

        # --- MENU 2: INPUT MASSAL (COPY-PASTE / EXCEL) ---
        elif menu == "📂 Upload Massal Excel":
            st.title("📂 Input Massal Data WO (Super Simpel)")
            st.caption("Pastikan urutan kolom dari kiri ke kanan di Excel sama persis dengan susunan di bawah sebelum memproses data.")

            st.info(
                "**Urutan Kolom (A–K):**\n\n"
                "1. **Tanggal WO** | 2. **No WO** *(Wajib)* | 3. **Unit** | 4. **Section** | "
                "5. **PIC Penerima Doc** | 6. **Tanggal SCH** | 7. **No PR** | 8. **PIC Proses PR** | "
                "9. **Status Supply** | 10. **PIC Penerima Part** | 11. **No GI**\n\n"
                "*Catatan: Kolom yang belum ada datanya boleh dikosongkan saja di Excel.*"
            )

            st.divider()

            tab1, tab2 = st.tabs(["📋 Copy-Paste dari Excel (Paling Cepat)", "📁 Upload File Excel (.xlsx / .csv)"])

            # TAB 1: COPY PASTE LANGSUNG DARI EXCEL (ANTI PARSER ERROR)
            with tab1:
                st.markdown("1. Blok baris data di Excel (**tanpa baris judul kolom**), lalu tekan **Ctrl + C**.")
                st.markdown("2. Klik kotak di bawah, tekan **Ctrl + V**, lalu periksa tabel pratinjau sebelum menyimpan.")

                st.divider()

                paste_data = st.text_area(
                    "Tempel (Paste) data dari Excel di sini:",
                    height=200,
                    placeholder="04-12-26\t210000331306\tE52027\t\tALI\t12-07-26"
                )
if paste_data.strip():
                    raw_lines = [line for line in paste_data.splitlines() if line.strip()]
                    parsed_rows = [line.split("\t") for line in raw_lines]
                    max_cols = max((len(r) for r in parsed_rows), default=0)
                    normalized_rows = [r + [""] * (max_cols - len(r)) for r in parsed_rows]

                    kolom_standar = [
                        "Tanggal WO", "No WO", "Unit", "Section",
                        "PIC Penerima Doc", "Tanggal SCH", "No PR",
                        "PIC Proses PR", "Status Supply", "PIC Penerima Part", "No GI"
                    ]

                    # Jika pas 5 kolom seperti pola (Tgl WO, No WO, Unit, PIC, Tgl SCH)
                    if max_cols == 5:
                        headers = ["Tanggal WO", "No WO", "Unit", "PIC Penerima Doc", "Tanggal SCH"]
                    else:
                        headers = [
                            kolom_standar[i] if i < len(kolom_standar) else f"Kolom {i+1}"
                            for i in range(max_cols)
                        ]

                    df_paste = pd.DataFrame(normalized_rows, columns=headers)

                    st.divider()
                    st.write("👀 **Pratinjau Data (Silakan Cross-Check Nama Kolom & Isi):**")
                    st.dataframe(df_paste.head(15), use_container_width=True)

                    if st.button("🚀 Simpan Data Copy-Paste ke Google Sheets"):
                        try:
                            existing_data = sheet.get_all_values()
                            existing_wos = {row[1].strip().lower() for row in existing_data[1:] if len(row) > 1}

                            rows_to_add = []
                            dup = 0
                            with st.spinner("Sedang melabuhkan data ke Google Sheets..."):
                                for _, row in df_paste.iterrows():
                                    vals = [str(v).strip() for v in row.values]
                                    if len(vals) < 2 or not vals[1]:
                                        continue
                                    if vals[1].lower() in existing_wos:
                                        dup += 1
                                        continue
                                    rows_to_add.append(vals)
                                    existing_wos.add(vals[1].lower())

                                if rows_to_add:
                                    sheet.append_rows(rows_to_add)

                            st.success(f"🎉 Berhasil memasukkan **{len(rows_to_add)}** data WO ke Google Sheets!")
                            if dup > 0:
                                st.warning(f"⚠️ {dup} data dilewati karena No WO sudah ada.")
                        except Exception as e:
                            st.error(f"Gagal menyimpan data: {e}")

            # TAB 2: UPLOAD FILE EXCEL / CSV OTOMATIS
            with tab2:
                st.markdown("Unggah file `.xlsx` atau `.csv` yang berisi baris data WO (disarankan menyertakan baris header atau mengikuti urutan kolom A–K).")
                
                sample_data = pd.DataFrame(columns=[
                    "Tanggal WO", "No WO", "Unit", "Section", 
                    "PIC Penerima Doc", "Tanggal SCH", "No PR", 
                    "PIC Proses PR", "Status Supply", "PIC Penerima Part", "No GI"
                ])
                csv_sample = sample_data.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📥 Unduh Format Template CSV",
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

                        st.divider()
                        st.write("👀 **Pratinjau Data (Harus terpisah per kolom):**")
                        st.dataframe(df_upload.head(10), use_container_width=True)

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
                                    rows_to_add.append(vals)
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
                    df = pd.DataFrame(all_data[1:], columns=all_data[0])
                    search = st.text_input("🔍 Cari Nomor WO:")
                    if search:
                        df = df[df.iloc[:, 1].str.contains(search, case=False, na=False)]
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
