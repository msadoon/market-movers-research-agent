from pydantic import BaseModel
from enum import StrEnum

class MoverType(StrEnum):
    stocks = "stocks"
    crypto = "crypto"