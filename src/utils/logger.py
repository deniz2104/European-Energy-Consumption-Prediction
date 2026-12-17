import logging
import re

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"

class MaskingFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return self.mask_token(super().format(record))

    @staticmethod
    def mask_token(text: str) -> str:
        return re.sub(r"securityToken=[^&\s]+", "securityToken=***", text)

    @classmethod
    def setup_logging(cls, level: int = logging.INFO) -> None:
        handler = logging.StreamHandler()
        handler.setFormatter(cls(LOG_FORMAT))
        logging.basicConfig(level=level, handlers=[handler])
