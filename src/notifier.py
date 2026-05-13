import argparse
import os
import signal
import sys


ALARM_RECEIVED = False


def parse_args():
    """
    Обробляє аргументи командного рядка.
    Користувач може задати інтервал та текст повідомлення.
    """
    parser = argparse.ArgumentParser(
        description="Notifier: виведення повідомлення через заданий час."
    )

    parser.add_argument(
        "-i",
        "--interval",
        type=int,
        default=5,
        help="Інтервал часу в секундах"
    )

    parser.add_argument(
        "-m",
        "--message",
        default="Час вийшов!",
        help="Текст повідомлення"
    )

    return parser.parse_args()


def alarm_handler(signum, frame):
    """
    Обробник сигналу SIGALRM.
    У ньому тільки встановлюється прапорець.
    """
    global ALARM_RECEIVED
    ALARM_RECEIVED = True


def run_child_process(interval, message):
    """
    Код дочірнього процесу.
    Процес ставить alarm і чекає сигнал через pause.
    """
    signal.signal(signal.SIGALRM, alarm_handler)

    signal.alarm(interval)

    while not ALARM_RECEIVED:
        signal.pause()

    print(f"\nNotifier message: {message}", flush=True)


def main():
    """
    Основна функція.
    Батьківський процес створює дочірній і завершується.
    """
    args = parse_args()

    pid = os.fork()

    if pid > 0:
        print(f"Parent finished. Child PID: {pid}")
        sys.exit(0)

    run_child_process(args.interval, args.message)


if __name__ == "__main__":
    main()
