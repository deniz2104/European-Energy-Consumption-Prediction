from enum import StrEnum
from typing import Final

class DayLabel(StrEnum):
    PUBLIC = "Public"
    BANK = "Bank"
    SCHOOL = "School"
    AUTHORITIES = "Authorities"
    OPTIONAL = "Optional"
    OBSERVANCE = "Observance"
    REGIONAL = "Regional"
    LONG_WEEKEND = "LongWeekend"
    BRIDGE_DAY = "BridgeDay"
    WEEKEND = "Weekend"

WORKDAY : Final[str] = "Workday"
SATURDAY : Final[int] = 5

DAY_TYPE_PRIORITY : Final[tuple[DayLabel, ...]] = (
    DayLabel.PUBLIC, DayLabel.BRIDGE_DAY, DayLabel.LONG_WEEKEND, DayLabel.WEEKEND, DayLabel.REGIONAL,
)
