import requests
from bs4 import BeautifulSoup
import pandas as pd
import io
import os  # Cần thiết để xử lý đường dẫn file
from flask import Flask, request, render_template, send_file
from datetime import datetime

app = Flask(__name__)

def crawl_data(url, parser_type, user_filename):
    try:
        # Giả lập trình duyệt để tránh bị chặn
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            return None

        soup = BeautifulSoup(response.text, parser_type)
        tables = soup.find_all("table")
        if not tables:
            return None
        
        html_content = "".join([str(t) for t in tables])
        dfs = pd.read_html(io.StringIO(html_content))
        
        cleaned_dfs = []
        for df in dfs:
            if not df.empty and df.iloc[-1].astype(str).str.contains("http").any():
                df = df.iloc[:-1]
            cleaned_dfs.append(df)
        
        df_combined = pd.concat(cleaned_dfs, ignore_index=True)
        current_date = datetime.now().strftime("%d/%m/%Y")
        df_combined["Thời gian cào"] = current_date
        
        if "Thời gian cập nhật" in df_combined.columns:
            df_combined.drop(columns=["Thời gian cập nhật"], inplace=True)
        
        # Xử lý tên file từ user
        if not user_filename:
            user_filename = "data_gia_vang"
        
        if not user_filename.endswith(".csv"):
            user_filename += ".csv"
            
        # QUAN TRỌNG: Lưu file bằng đường dẫn tuyệt đối để Flask luôn tìm thấy
        # Lấy thư mục hiện tại của file app.py
        base_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(base_dir, user_filename)
        
       # Sửa dòng lưu file trong hàm crawl_data:
        df_combined.to_csv(file_path, index=False, sep=';', encoding='utf-8-sig')
        return file_path
    except Exception as e:
        print(f"Lỗi: {e}")
        return None

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        url = request.form.get("url")
        parser_type = request.form.get("parser", "lxml")
        # Nhận tên file từ form
        user_filename = request.form.get("filename", "gia_vang_data")
        
        file_path = crawl_data(url, parser_type, user_filename)
        
        if file_path and os.path.exists(file_path):
            # Gửi file dựa trên đường dẫn tuyệt đối
            return send_file(file_path, as_attachment=True)
        else:
            return "Không tìm thấy dữ liệu hoặc lỗi tạo file!"
            
    return render_template("index.html")

if __name__ == "__main__":
    app.run(port=5001, debug=True)