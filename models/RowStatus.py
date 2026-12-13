from enum import Enum


class Status(Enum):
    WARNING = "WARNING"
    ERROR = "ERROR"


class RowStatus:
    def __init__(self, status: Status, message: str, row_number: int, sheet_number):
        self.status = status
        self.message = message
        self.row_number = row_number
        self.sheet_number = sheet_number
