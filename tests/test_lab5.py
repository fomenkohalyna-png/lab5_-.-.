import os
import signal
import sys

import pytest

from src import notifier
from src import simple_daemon
from src import sync_signals


def test_notifier_parse_args_default(monkeypatch):
    """
    Перевіряє значення за замовчуванням для notifier.py.
    """
    monkeypatch.setattr(sys, "argv", ["notifier.py"])

    args = notifier.parse_args()

    assert args.interval == 5
    assert args.message == "Час вийшов!"


def test_notifier_parse_args_custom(monkeypatch):
    """
    Перевіряє користувацькі аргументи для notifier.py.
    """
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "notifier.py",
            "-i",
            "10",
            "-m",
            "Test message",
        ],
    )

    args = notifier.parse_args()

    assert args.interval == 10
    assert args.message == "Test message"


def test_simple_daemon_read_config(tmp_path):
    """
    Перевіряє читання коректного конфігураційного файлу.
    """
    config_file = tmp_path / "daemon.conf"
    config_file.write_text("x\n10\n", encoding="utf-8")

    symbol, repeat_count = simple_daemon.read_config(config_file)

    assert symbol == "x"
    assert repeat_count == 10


def test_simple_daemon_empty_symbol(tmp_path):
    """
    Перевіряє заміну порожнього символу на символ за замовчуванням.
    """
    config_file = tmp_path / "daemon.conf"
    config_file.write_text("\n5\n", encoding="utf-8")

    symbol, repeat_count = simple_daemon.read_config(config_file)

    assert symbol == "*"
    assert repeat_count == 5


def test_simple_daemon_invalid_repeat_count(tmp_path):
    """
    Перевіряє помилку, якщо кількість повторів є від'ємною.
    """
    config_file = tmp_path / "daemon.conf"
    config_file.write_text("r\n-1\n", encoding="utf-8")

    with pytest.raises(ValueError):
        simple_daemon.read_config(config_file)


def test_simple_daemon_not_enough_lines(tmp_path):
    """
    Перевіряє помилку, якщо у конфігурації недостатньо рядків.
    """
    config_file = tmp_path / "daemon.conf"
    config_file.write_text("r\n", encoding="utf-8")

    with pytest.raises(ValueError):
        simple_daemon.read_config(config_file)


def test_sync_signals_parse_args_default(monkeypatch):
    """
    Перевіряє значення за замовчуванням для sync_signals.py.
    """
    monkeypatch.setattr(sys, "argv", ["sync_signals.py"])

    args = sync_signals.parse_args()

    assert args.delay == 5


def test_sync_signals_parse_args_custom(monkeypatch):
    """
    Перевіряє користувацьке значення затримки.
    """
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "sync_signals.py",
            "-d",
            "8",
        ],
    )

    args = sync_signals.parse_args()

    assert args.delay == 8


def test_sync_signals_get_sig_rt_min():
    """
    Перевіряє отримання SIGRTMIN, якщо система його підтримує.
    """
    if not hasattr(signal, "SIGRTMIN"):
        pytest.skip("SIGRTMIN is not supported on this system.")

    sig_rt_min = sync_signals.get_sig_rt_min()

    assert isinstance(sig_rt_min, int)


def test_sync_signals_explain_normal_exit(capsys):
    """
    Перевіряє пояснення нормального завершення процесу.
    """
    sync_signals.explain_status(1234, 0)

    captured = capsys.readouterr()

    assert "exited normally" in captured.out
    assert "Code: 0" in captured.out


def test_project_files_exist():
    """
    Перевіряє наявність основних файлів проєкту.
    """
    required_files = [
        "src/notifier.py",
        "src/simple_daemon.py",
        "src/sync_signals.py",
        "config/daemon.conf",
        "README.md",
        ".gitignore",
    ]

    for file_path in required_files:
        assert os.path.exists(file_path)
if __name__ == "__main__":
    main()
