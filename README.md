# Travel Itinerary & Ollama Chat App

Ứng dụng web này cho phép bạn:

- Tạo **lịch trình du lịch** theo ngày dựa trên điểm đi, điểm đến, sở thích và tốc độ di chuyển.
- Chat với **Ollama AI** để nhận gợi ý hoặc trả lời các câu hỏi liên quan.

---

## Yêu cầu hệ thống

- **Python 3.11** (Không dùng Python 3.14 hoặc cao hơn trên Windows vì sẽ gặp lỗi khi cài Pillow và Streamlit)
- Windows / Mac / Linux
- Các thư viện Python:
  ```bash
  streamlit==1.38.0
  pillow
  ollama


# Cách cài nhanh theo hệ điều hành:
# Windows

Truy cập: https://ollama.com/download

# Tải file cài đặt .exe → chạy và cài như phần mềm bình thường.

Sau khi cài xong, mở Command Prompt (CMD) hoặc PowerShell và gõ:

ollama run llama3


→ Nếu thấy mô hình bắt đầu tải là Ollama đã cài thành công 

# macOS

Dùng Homebrew:

brew install ollama

Hoặc tải file .dmg tại https://ollama.com/download




# Nhấn cách lệnh sau 
# 1️ Tạo môi trường ảo với Python 3.11( terminal)
python -m venv venv311

# 2️ Kích hoạt môi trường ảo(terminal)
# Windows
venv311\Scripts\activate

# Mac/Linux
source venv311/bin/activate

# 3 vô app.ibpynb bấm run all


# 4 Cài đặt các thư viện cần thiết (terminal)
pip install streamlit==1.38.0 pillow ollama

# 5 Cập nhật pip trong môi trường ảo (terminal)
python.exe -m pip install --upgrade pip


# 6 Chạy ứng dụng Streamlit (terminal)
streamlit run main.py


# các login 
username: user
password: 1234