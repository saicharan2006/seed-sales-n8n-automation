import os
import logging
import queue
from typing import Optional

# Thread-safe log queue for CustomTkinter GUI
gui_log_queue: queue.Queue = queue.Queue()

class QueueHandler(logging.Handler):
    """Custom logging handler to emit log messages to GUI queue."""
    def __init__(self, log_queue: queue.Queue):
        super().__init__()
        self.log_queue = log_queue

    def emit(self, record):
        msg = self.format(record)
        self.log_queue.put(msg)

def setup_logger(log_dir: str = None) -> logging.Logger:
    logger = logging.getLogger("SeedSalesAutomation")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    if not log_dir:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        log_dir = os.path.join(base_dir, "logs")

    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "automation.log")

    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

    # File Handler
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Console Handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # GUI Queue Handler
    q_handler = QueueHandler(gui_log_queue)
    q_handler.setFormatter(formatter)
    logger.addHandler(q_handler)

    return logger

logger = setup_logger()
