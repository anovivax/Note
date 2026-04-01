import streamlit as st
import requests

# ตั้งค่าหน้าจอให้กว้างเต็มตา
st.set_page_config(page_title="My Cloud Notes", page_icon="📓", layout="wide")

# --- ฟังก์ชันดึงและเซฟข้อมูล ---
def load_notes():
    try:
        bin_id = st.secrets["BIN_ID"]
        api_key = st.secrets["API_KEY"]
        url = f'https://api.jsonbin.io/v3/b/{bin_id}/latest'
        headers = {'X-Master-Key': api_key}
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            return response.json().get('record', {})
        return {}
    except Exception:
        return None

def save_notes(data):
    try:
        bin_id = st.secrets["BIN_ID"]
        api_key = st.secrets["API_KEY"]
        url = f'https://api.jsonbin.io/v3/b/{bin_id}'
        headers = {'Content-Type': 'application/json', 'X-Master-Key': api_key}
        response = requests.put(url, json=data, headers=headers)
        return response.status_code == 200
    except Exception:
        return False

# --- เริ่มทำงาน ---
st.title("📓 My Cloud Notes (สมุดจดงานแปล)")

# ดึงข้อมูลมาเก็บในระบบ
if 'db_notes' not in st.session_state:
    st.session_state.db_notes = load_notes()

notes = st.session_state.db_notes

if notes is None:
    st.error("⚠️ ระบบยังไม่ได้เชื่อมต่อฐานข้อมูล กรุณาตั้งค่า BIN_ID และ API_KEY ใน Streamlit Secrets ก่อน")
    st.stop()

# --- แถบเมนูด้านข้าง (Sidebar) สำหรับเลือกโครงสร้าง ---
with st.sidebar:
    st.header("🗂️ โครงสร้างโปรเจค")
    
    # 1. เลือกโปรเจค
    project_list = list(notes.keys())
    selected_project = st.selectbox("เลือกนิยาย/โปรเจค:", project_list)
    
    # สร้างโปรเจคใหม่
    with st.expander("➕ สร้างโปรเจคใหม่"):
        new_proj = st.text_input("ชื่อโปรเจค:")
        if st.button("เพิ่มโปรเจค", use_container_width=True):
            if new_proj and new_proj not in notes:
                notes[new_proj] = {"หน้าแรก": ""}
                save_notes(notes)
                st.rerun()
                
    st.divider()
    
    # 2. เลือกหน้า
    selected_page = None
    if selected_project:
        page_list = list(notes[selected_project].keys())
        selected_page = st.radio("📄 หน้ากระดาษ:", page_list)
        
        # สร้างหน้าใหม่
        with st.expander("📝 เพิ่มหน้ากระดาษใหม่"):
            new_page = st.text_input("ชื่อหน้าใหม่ (เช่น ตอนที่ 1):")
            if st.button("เพิ่มหน้า", use_container_width=True):
                if new_page and new_page not in notes[selected_project]:
                    notes[selected_project][new_page] = ""
                    save_notes(notes)
                    st.rerun()

# --- พื้นที่สำหรับพิมพ์ตรงกลางจอ ---
if selected_project and selected_page:
    st.subheader(f"📍 {selected_project} ➜ {selected_page}")
    
    # ดึงข้อความเดิมมาแสดงในกล่อง
    current_text = notes[selected_project][selected_page]
    edited_text = st.text_area("พื้นที่จดบันทึก:", value=current_text, height=500, label_visibility="collapsed")
    
    # ปุ่มเซฟ
    if st.button("💾 บันทึกข้อมูลขึ้น Cloud", type="primary"):
        with st.spinner("กำลังบันทึก..."):
            notes[selected_project][selected_page] = edited_text
            if save_notes(notes):
                st.session_state.db_notes = notes
                st.success("✅ บันทึกสำเร็จ! ข้อมูลปลอดภัยแล้ว (สามารถเปิดดูจากเครื่องอื่นได้ทันที)")
            else:
                st.error("❌ บันทึกไม่สำเร็จ กรุณาลองใหม่")
else:
    st.info("👈 กรุณาเลือกโปรเจคและหน้ากระดาษจากเมนูด้านซ้ายมือ")