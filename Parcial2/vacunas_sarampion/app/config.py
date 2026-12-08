import os


class Config:
    WORLD_BANK_URL = os.getenv(
        "WORLD_BANK_URL",
        "https://api.worldbank.org/v2/country/PAN/indicator/SH.IMM.MEAS",
    )
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "10"))
    JSON_SORT_KEYS = False