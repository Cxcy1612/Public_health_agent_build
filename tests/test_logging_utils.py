# task1_dashboard/tests/test_logging_utils.py
from pathlib import Path

from src.logging_utils import log_action


def test_log_action_writes_to_log_file(tmp_path, monkeypatch):
    """
    log_action should write the given action string into the log file.
    """
    # Redirect LOG_FILE to a temporary file
    from src import logging_utils
    fake_log = tmp_path / "test.log"
    monkeypatch.setattr(logging_utils, "LOG_FILE", fake_log)

    # Reconfigure logging to use the temporary file
    import logging
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)

    logging.basicConfig(
        filename=fake_log,
        level=logging.INFO,
        format="%(message)s",
    )

    log_action("TEST_ACTION")

    assert fake_log.exists()
    content = fake_log.read_text()
    assert "TEST_ACTION" in content
