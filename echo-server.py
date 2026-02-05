#!/usr/bin/env python3
"""
Эхо-сервер с поддержкой нескольких одновременных подключений.
"""

import socket
import logging
import argparse
from concurrent.futures import ThreadPoolExecutor

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 65432


def handle_client(conn: socket.socket, addr) -> None:
    """Обработка клиентского соединения."""
    with conn:
        logger.info("Подключён клиент: %s", addr)
        try:
            while True:
                data = conn.recv(1024)
                if not data:
                    break
                message = data.decode("utf-8", errors="replace")
                logger.info("Получено от %s: %r", addr, message)
                conn.sendall(data)
        except (ConnectionResetError, BrokenPipeError) as e:
            logger.warning("Клиент %s отключился: %s", addr, e)
        except UnicodeDecodeError as e:
            logger.error("Ошибка декодирования: %s", e)
        finally:
            logger.info("Соединение с %s закрыто", addr)


def run_server(host: str, port: int, max_workers: int = 10) -> None:
    """Запуск эхо-сервера."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((host, port))
        s.listen()

        logger.info("Сервер запущен на %s:%s", host, port)

        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            try:
                while True:
                    conn, addr = s.accept()
                    pool.submit(handle_client, conn, addr)
            except KeyboardInterrupt:
                logger.info("Остановка сервера...")


def main() -> None:
    parser = argparse.ArgumentParser(description="Эхо-сервер")
    parser.add_argument(
        "--host",
        default=DEFAULT_HOST,
        help="Адрес для прослушивания (по умолчанию: 127.0.0.1)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help="Порт для прослушивания (по умолчанию: 65432)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=10,
        help="Максимальное число одновременных клиентов (по умолчанию: 10)",
    )
    args = parser.parse_args()

    try:
        run_server(args.host, args.port, args.workers)
    except OSError as e:
        logger.error("Ошибка запуска сервера: %s", e)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
