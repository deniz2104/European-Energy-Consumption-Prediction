import logging

from entsoe.exceptions import NoMatchingDataError
from requests import HTTPError

from src.importer.constants.general import SKIP_STATUS_CODES
from src.utils.logger import MaskingFormatter

log = logging.getLogger(__name__)

class SkipStatus:
    def __init__(self):
        self.codes = SKIP_STATUS_CODES
        self.skipped = False

    def __bool__(self) -> bool:
        return self.skipped

    def __enter__(self):
        return self

    def __exit__(self, _exc_type, exc, _tb) -> bool:
        if isinstance(exc, NoMatchingDataError):
            self.skipped = True
            return True

        if not isinstance(exc, HTTPError) or exc.response is None or exc.response.status_code not in self.codes:
            return False
        
        url = MaskingFormatter.mask_token(exc.response.url)
        log.warning("skipped %s: HTTP %d", url, exc.response.status_code)
        self.skipped = True
        return True
