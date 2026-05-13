import argparse
import os
import random
import signal
import sys
import time


def parse_args():
    """
    Обробляє аргументи командного рядка.
    Затримка потрібна для демонстрації роботи дочірнього процесу.
    """
    parser = argparse.ArgumentParser(
        description="Синхронна робота з сигналом SIGRTMIN."
    )

    parser.add_argument(
        "-d",
        "--delay",
        type=int,
        default=5,
        help="Час роботи дочірнього процесу після SIGRTMIN"
    )

    return parser.parse_args()


def get_sig_rt_min():
    """
    Повертає сигнал SIGRTMIN.
    У Linux він використовується як real-time сигнал.
    """
    sig_rt_min = getattr(signal, "SIGRTMIN", None)

    if sig_rt_min is None:
        raise RuntimeError("SIGRTMIN is not supported on this system.")

    if callable(sig_rt_min):
        return sig_rt_min()

    return sig_rt_min


def run_child(parent_pid, ready_signal, delay):
    """
    Код дочірнього процесу.
    Дочірній процес виконує підготовчі дії та повідомляє батька.
    """
    signal.pthread_sigmask(signal.SIG_UNBLOCK, {ready_signal})

    print(f"Child started. PID: {os.getpid()}", flush=True)
    print("Child is preparing data...", flush=True)

    time.sleep(1)

    print("Child sends SIGRTMIN to parent.", flush=True)
    os.kill(parent_pid, ready_signal)

    for step in range(1, delay + 1):
        print(f"Child working... step {step}", flush=True)
        time.sleep(1)

    print("Child finished normally.", flush=True)
    sys.exit(0)


def explain_status(pid, status):
    """
    Аналізує статус завершення дочірнього процесу.
    Показує, процес завершився нормально чи через сигнал.
    """
    if os.WIFEXITED(status):
        code = os.WEXITSTATUS(status)
        print(f"Child {pid} exited normally. Code: {code}")

    elif os.WIFSIGNALED(status):
        sig_number = os.WTERMSIG(status)
        sig_name = signal.Signals(sig_number).name
        print(f"Child {pid} was terminated by signal {sig_name}.")

    else:
        print(f"Child {pid} finished with unknown status.")


def main():
    """
    Батьківський процес синхронно чекає SIGRTMIN через sigwait.
    Після цього з ймовірністю 50% надсилає SIGTERM дочірньому.
    """
    args = parse_args()

    ready_signal = get_sig_rt_min()

    signal.pthread_sigmask(signal.SIG_BLOCK, {ready_signal})

    pid = os.fork()

    if pid == 0:
        run_child(os.getppid(), ready_signal, args.delay)

    print(f"Parent PID: {os.getpid()}")
    print(f"Waiting for SIGRTMIN from child {pid}...")

    received_signal = signal.sigwait({ready_signal})
    sig_name = signal.Signals(received_signal).name

    print(f"Parent received {sig_name}.")
    print("Parent continues execution.")

    should_terminate = random.choice([True, False])

    if should_terminate:
        print("Parent sends SIGTERM to child.")
        os.kill(pid, signal.SIGTERM)
    else:
        print("Parent does not send SIGTERM.")

    finished_pid, status = os.waitpid(pid, 0)
    explain_status(finished_pid, status)


if __name__ == "__main__":
    main()
