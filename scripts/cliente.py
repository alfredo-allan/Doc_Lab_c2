import socket
import struct
import cv2
import numpy as np
import time

HOST = "127.0.0.1"
PORT = 4444

sock = None
last_move = 0
move_throttle = 0.02


def recv_all(sock, n):
    data = b""
    while len(data) < n:
        packet = sock.recv(n - len(data))
        if not packet:
            return None
        data += packet
    return data


def send_command(cmd):
    try:
        sock.sendall((cmd + "\n").encode("utf-8"))
    except (BrokenPipeError, OSError):
        pass


def mouse_callback(event, x, y, flags, param):
    global last_move
    now = time.time()
    if event == cv2.EVENT_MOUSEMOVE:
        if now - last_move > move_throttle:
            send_command(f"MOUSE {x} {y}")
            last_move = now
    elif event == cv2.EVENT_LBUTTONDOWN:
        send_command("CLICK left")
    elif event == cv2.EVENT_RBUTTONDOWN:
        send_command("CLICK right")


def main():
    global sock
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((HOST, PORT))
    print(f"[*] Conectado a {HOST}:{PORT}")

    cv2.namedWindow("Remote Desktop", cv2.WINDOW_NORMAL)
    cv2.setMouseCallback("Remote Desktop", mouse_callback)

    while True:
        header = recv_all(sock, 4)
        if not header:
            break
        frame_size = struct.unpack(">I", header)[0]
        frame_data = recv_all(sock, frame_size)
        if not frame_data:
            break

        np_arr = np.frombuffer(frame_data, np.uint8)
        frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if frame is None:
            continue

        cv2.imshow("Remote Desktop", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == 27:  # ESC
            break
        elif key != 255:
            if key == 13:
                send_command("KEY enter")
            elif key == 8:
                send_command("KEY backspace")
            elif key == 32:
                send_command("KEY space")
            elif 32 < key < 127:
                send_command(f"KEY {chr(key)}")

    sock.close()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
