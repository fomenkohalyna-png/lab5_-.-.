import argparse
import os
import signal
import sys
import time


RELOAD_REQUIRED = False
STOP_REQUIRED = False


def parse_args():
    """
    Обробляє аргументи командного рядка.
    Користувач задає інтервал та шлях до конфігурації.
    """
    parser = argparse.ArgumentParser(
        description="Спрощений демон з підтримкою SIGHUP та SIGTERM."
    )

    parser.add_argument(
        "-i",
        "--interval",
        type=float,
        default=2.0,
        help="Інтервал між виведенням рядків"
    )

    parser.add_argument(
        "-c",
        "--config",
        default="config/daemon.conf",
        help="Шлях до файлу конфігурації"
    )

    return parser.parse_args()


def read_config(path):
    """
    Зчитує файл конфігурації.
    Перший рядок - символ, другий рядок - кількість повторів.
    """
    with open(path, "r", encoding="utf-8") as file:
        lines = [line.rstrip("\n") for line in file.readlines()]

    if len(lines) < 2:
        raise ValueError("У конфігурації має бути мінімум два рядки.")

    symbol = lines[0]

    if not symbol:
        symbol = "*"

    symbol = symbol[0]
    repeat_count = int(lines[1])

    if repeat_count < 0:
        raise ValueError("Кількість повторів не може бути від'ємною.")

    return symbol, repeat_count


def handle_sighup(signum, frame):
    """
    Обробник SIGHUP.
    Тут тільки встановлюється прапорець для перечитування.
    """
    global RELOAD_REQUIRED
    RELOAD_REQUIRED = True


def handle_sigterm(signum, frame):
    """
    Обробник SIGTERM.
    Тут тільки встановлюється прапорець для завершення роботи.
    """
    global STOP_REQUIRED
    STOP_REQUIRED = True


def run_daemon(config_path, interval):
    """
    Основний цикл дочірнього процесу.
    Процес друкує рядок та реагує на сигнали.
    """
    global RELOAD_REQUIRED

    signal.signal(signal.SIGHUP, handle_sighup)
    signal.signal(signal.SIGTERM, handle_sigterm)

    symbol, repeat_count = read_config(config_path)

    print(f"Daemon started. PID: {os.getpid()}", flush=True)
    print("Use SIGHUP to reload config.", flush=True)
    print("Use SIGTERM to stop process.", flush=True)

    while not STOP_REQUIRED:
        if RELOAD_REQUIRED:
            try:
                symbol, repeat_count = read_config(config_path)
                print("Config reloaded by SIGHUP.", flush=True)
            except OSError as error:
                print(f"Config read error: {error}", flush=True)
            except ValueError as error:
                print(f"Config value error: {error}", flush=True)

            RELOAD_REQUIRED = False

        line = symbol * repeat_count
        print(f"{line} | symbols: {repeat_count}", flush=True)

        time.sleep(interval)

    print("Daemon stopped by SIGTERM.", flush=True)


def main():
    """
    Створює дочірній процес.
    Батьківський процес завершується, дочірній продовжує роботу.
    """
    args = parse_args()

    pid = os.fork()

    if pid > 0:
        print(f"Parent finished. Daemon PID: {pid}")
        sys.exit(0)

    try:
        run_daemon(args.config, args.interval)
    except OSError as error:
        print(f"File error: {error}", flush=True)
        sys.exit(1)
    except ValueError as error:
        print(f"Config error: {error}", flush=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
