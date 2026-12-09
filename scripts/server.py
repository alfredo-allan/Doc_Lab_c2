import socket
import struct
import io
import threading
import time
import ctypes
from mss import mss
from PIL import Image
import pyautogui

# Configurações
HOST = "0.0.0.0"
PORT = 4444
JPEG_QUALITY = 50

# Constantes para desligar o monitor
HWND_BROADCAST = 0xFFFF
WM_SYSCOMMAND = 0x0112
SC_MONITORPOWER = 0xF170
MONITOR_OFF = 2


def turn_off_monitor():
    try:
        user32 = ctypes.windll.user32
        user32.SendMessageW.argtypes = (
            ctypes.c_void_p,
            ctypes.c_uint,
            ctypes.c_uint,
            ctypes.c_int,
            ctypes.c_int,
        )
        user32.SendMessageW.restype = ctypes.c_long
        user32.SendMessageW(HWND_BROADCAST, WM_SYSCOMMAND, SC_MONITORPOWER, MONITOR_OFF)
        print("[*] Monitor desligado.")
    except Exception as e:
        print(f"[-] Erro ao desligar monitor: {e}")


def handle_client(conn, addr):
    print(f"[+] Conexão de {addr}")
    try:
        with mss() as sct:
            monitor = sct.monitors[1]  # monitor principal
            while True:
                img = sct.grab(monitor)
                pil_img = Image.frombytes("RGB", img.size, img.bgra, "raw", "BGRX")
                buf = io.BytesIO()
                pil_img.save(buf, format="JPEG", quality=JPEG_QUALITY)
                frame_data = buf.getvalue()
                header = struct.pack(">I", len(frame_data))
                conn.sendall(header + frame_data)
                time.sleep(0.05)  # ~20 FPS
    except Exception as e:
        print(f"[-] ERRO no envio de frames: {e}")
    finally:
        conn.close()


def handle_commands(conn):
    try:
        buffer = ""
        while True:
            data = conn.recv(1024).decode("utf-8", errors="ignore")
            if not data:
                break
            buffer += data
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                line = line.strip()
                if not line:
                    continue
                parts = line.split()
                cmd = parts[0].upper()
                if cmd == "MOUSE" and len(parts) == 3:
                    x, y = int(parts[1]), int(parts[2])
                    pyautogui.moveTo(x, y, duration=0)
                elif cmd == "CLICK" and len(parts) == 2:
                    btn = parts[1].lower()
                    if btn in ("left", "right"):
                        pyautogui.click(button=btn)
                elif cmd == "KEY" and len(parts) >= 2:
                    key = " ".join(parts[1:])
                    key_map = {
                        "enter": "enter",
                        "return": "enter",
                        "esc": "esc",
                        "backspace": "backspace",
                        "tab": "tab",
                        "space": "space",
                        "up": "up",
                        "down": "down",
                        "left": "left",
                        "right": "right",
                    }
                    key_lower = key.lower()
                    if key_lower in key_map:
                        pyautogui.press(key_map[key_lower])
                    elif len(key) == 1:
                        pyautogui.press(key)
                    elif "+" in key:
                        keys = [k.strip().lower() for k in key.split("+")]
                        pyautogui.hotkey(*keys)
                elif cmd == "MONITOR_OFF":
                    turn_off_monitor()
    except Exception as e:
        print(f"[-] ERRO no comando: {e}")
    finally:
        conn.close()


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(1)
    print(f"[*] Servidor escutando em {HOST}:{PORT}")
    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
        threading.Thread(target=handle_commands, args=(conn,), daemon=True).start()


if __name__ == "__main__":
    main()
