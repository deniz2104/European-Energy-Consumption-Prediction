from typing import Final
from src.importer.constants.general import DATA_DIR
from src.importer.models import Column, Endpoint

ENTSOE_WORKERS : Final[int] = 4

ENTSOE_LOAD : Final[Endpoint] = Endpoint(
    columns=[
        Column("code", "Code"),
        Column("time", "Datetime"),
        Column("Actual Load", "Load", required=False),
    ],
    file=str(DATA_DIR / "entsoe_load.parquet"),
)
