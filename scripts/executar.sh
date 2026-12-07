#!/bin/bash
# Entra na pasta onde o script está localizado (garante que a venv seja achada)
cd "$(dirname "$0")"

# Ativa o ambiente virtual local
source ./venv/bin/activate

# Força o X11 para o OpenCV abrir a janela no Kali
export QT_QPA_PLATFORM=xcb

# Executa o cliente correto (com 'e' no final, como está no seu ls)
python3 cliente.py