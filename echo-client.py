#!/usr/bin/env python3
"""
Клиент эхо-сервера.
"""

import socket
import argparse
import sys

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 65432


def run_client(host: str, port: int, message: str) -> None:
    """Отправка сообщения на эхо-сервер и вывод ответа."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(10)
            s.connect((host, port))
            data = message.encode("utf-8")
            s.sendall(data)

            response = b""
            while True:
                chunk = s.recv(1024)
                if not chunk:
                    break
                response += chunk
                if len(chunk) < 1024:
                    break

            result = response.decode("utf-8", errors="replace")
            print(f"Получено: {result!r}")

    except ConnectionRefusedError:
        print("Ошибка: сервер недоступен. Убедитесь, что echo-server.py запущен.", file=sys.stderr)
        raise SystemExit(1)
    except socket.timeout:
        print("Ошибка: превышено время ожидания ответа.", file=sys.stderr)
        raise SystemExit(1)
    except OSError as e:
        print(f"Ошибка сети: {e}", file=sys.stderr)
        raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Клиент эхо-сервера")
    parser.add_argument(
        "--host",
        default=DEFAULT_HOST,
        help="Адрес сервера (по умолчанию: 127.0.0.1)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help="Порт сервера (по умолчанию: 65432)",
    )
    parser.add_argument(
        "message",
        nargs="?",
        default="Hello, world",
        help="Сообщение для отправки (по умолчанию: Hello, world)",
    )
    args = parser.parse_args()

    run_client(args.host, args.port, args.message)


if __name__ == "__main__":
    main()
