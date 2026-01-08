import streamlit as st
import os
import json
from google.cloud import vision

# --- CẤU HÌNH THÔNG MINH (TỰ ĐỘNG NHẬN DIỆN LOCAL HAY CLOUD) ---
# Kiểm tra xem có đang chạy trên Cloud không (thông qua Secrets)
if "gcp_service_account" in st.secrets:
    with open("temp_key.json", "w") as f:
        f.write(json.dumps(dict(st.secrets["gcp_service_account"])))
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "temp_key.json"
else:
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "nlu-hk251-group04.json" 

def phan_loai_rac_tu_anh(content):
    """Hàm nhận dữ liệu ảnh (bytes) và trả về kết quả"""
    client = vision.ImageAnnotatorClient()
    image = vision.Image(content=content)

    # Gọi API
    response = client.label_detection(image=image)
    labels = response.label_annotations

    # Logic phân loại
    tu_khoa_nhua = ["Plastic", "Bottle", "Polyethylene", "Water bottle"]
    tu_khoa_giay = ["Paper", "Cardboard", "Newspaper", "Box"]
    
    cac_tu_tim_thay = [label.description for label in labels]
    
    ket_qua = "Rác khác (Hữu cơ/Không xác định)"
    mau_sac = "warning" # Màu vàng cho rác khác
    
    if any(k in t for k in tu_khoa_nhua for t in cac_tu_tim_thay):
        ket_qua = "♻️ RÁC TÁI CHẾ (NHỰA)"
        mau_sac = "success" # Màu xanh lá
    elif any(k in t for k in tu_khoa_giay for t in cac_tu_tim_thay):
        ket_qua = "♻️ RÁC TÁI CHẾ (GIẤY)"
        mau_sac = "success"

    # Trả về kết quả gồm: Kết luận, Màu sắc hiển thị, và Các nhãn tìm thấy
    return ket_qua, mau_sac, cac_tu_tim_thay

# --- GIAO DIỆN WEB (STREAMLIT) ---
st.set_page_config(page_title="Hệ thống Phân loại Rác", page_icon="♻️")

st.title("♻️ Hệ thống phân loại rác tự động")
st.write("Group 04 - Demo Google Cloud Vision API")

# Nút upload file (Cho phép chọn nhiều file cùng lúc)
uploaded_files = st.file_uploader("Tải ảnh rác lên (Có thể chọn nhiều ảnh)", 
                                  type=['jpg', 'png', 'jpeg'], 
                                  accept_multiple_files=True)

if uploaded_files:
    st.divider()
    st.subheader(f"✅ Đã tải lên {len(uploaded_files)} ảnh.")
    
    # Duyệt qua từng file đã upload
    for uploaded_file in uploaded_files:
        # Đọc dữ liệu ảnh
        bytes_data = uploaded_file.read()
        
        # Tạo 2 cột: Bên trái là ảnh, Bên phải là kết quả
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.image(bytes_data, caption=uploaded_file.name, use_container_width=True)
            
        with col2:
            # Gọi hàm phân loại
            ket_qua, mau_sac, ds_nhan = phan_loai_rac_tu_anh(bytes_data)
            
            # Hiển thị kết quả đẹp mắt
            if mau_sac == "success":
                st.success(f"### {ket_qua}")
            else:
                st.warning(f"### {ket_qua}")
                
            with st.expander("Xem chi tiết các nhãn Hệ thống đã nhận diện được"):
                st.write(ds_nhan)
        
        st.divider() # Kẻ đường gạch ngang phân cách các ảnh