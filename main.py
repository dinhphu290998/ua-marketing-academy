import os
import sys
import time
import socket
import subprocess
import threading
import webbrowser
import uvicorn

def free_port(port=8500):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(('127.0.0.1', port)) == 0:
                print(f"[!] Cổng {port} đang bị chiếm dụng. Đang tự động giải phóng...")
                cmd = f'netstat -ano | findstr :{port} | findstr LISTENING'
                output = subprocess.check_output(cmd, shell=True).decode()
                for line in output.splitlines():
                    parts = line.strip().split()
                    if len(parts) >= 5:
                        pid = parts[-1]
                        if pid.isdigit() and int(pid) != os.getpid():
                            subprocess.run(f"taskkill /f /pid {pid}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                time.sleep(1.0)
    except Exception as e:
        pass

def open_browser():
    time.sleep(1.2)
    print("\n[+] Đang tự động mở trình duyệt tại: http://127.0.0.1:8500 ...")
    webbrowser.open("http://127.0.0.1:8500")

if __name__ == "__main__":
    print("=" * 60)
    print("      🚀 ASO KEYWORD SNIPER - TOP 1 GOOGLE PLAY 🚀")
    print("      Hệ thống tự động săn từ khóa Kèo Thơm cho Indie Dev")
    print("=" * 60)
    
    # Giải phóng cổng 8500 nếu có tiến trình cũ bị treo
    free_port(8500)
    
    print("\n[+] Khởi chạy máy chủ Web tại http://127.0.0.1:8500 ...")
    
    # Open browser in a background thread
    threading.Thread(target=open_browser, daemon=True).start()
    
    uvicorn.run("app:app", host="127.0.0.1", port=8500, reload=False, log_level="info")
