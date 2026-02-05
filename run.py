#!/usr/bin/env python3
"""
Автозапуск: сервер + интерактивный клиент.
Запустите этот файл — всё поднимется само, остаётся только вводить сообщения.
"""

import socket
import subprocess
import sys
import time
from pathlib import Path

HOST = "127.0.0.1"
PORT = 65432
SCRIPT_DIR = Path(__file__).resolve().parent


def wait_for_server(timeout: float = 10) -> bool:
    """Ждёт, пока сервер начнёт принимать соединения."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                s.connect((HOST, PORT))
            return True
        except (ConnectionRefusedError, OSError):
            time.sleep(0.2)
    return False


def send_message(message: str):
    """Отправляет сообщение на сервер и возвращает ответ."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(5)
            s.connect((HOST, PORT))
            s.sendall(message.encode("utf-8"))
            response = b""
            while True:
                chunk = s.recv(1024)
                if not chunk:
                    break
                response += chunk
                if len(chunk) < 1024:
                    break
            return response.decode("utf-8", errors="replace")
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return None


def main() -> None:
    server_path = SCRIPT_DIR / "echo-server.py"
    if not server_path.exists():
        print("Файл echo-server.py не найден.", file=sys.stderr)
        sys.exit(1)

    print("Запуск сервера...")
    server = subprocess.Popen(
        [sys.executable, str(server_path), "--host", HOST, "--port", str(PORT)],
        cwd=str(SCRIPT_DIR),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        if not wait_for_server():
            print("Сервер не запустился за отведённое время.", file=sys.stderr)
            sys.exit(1)

        print("Сервер запущен. Вводите сообщения (пустая строка или 'quit' — выход):\n")

        while True:
            try:
                text = input("> ").strip()
            except (EOFError, KeyboardInterrupt):
                break

            if not text or text.lower() in ("quit", "exit", "q"):
                break

            result = send_message(text)
            if result is not None:
                print(f"  <- {result}\n")

        print("\nВыход...")
    finally:
        server.terminate()
        try:
            server.wait(timeout=3)
        except subprocess.TimeoutExpired:
            server.kill()


if __name__ == "__main__":
    main()
