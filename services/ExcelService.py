from services.EmailService import EmailService
from models.Participant import Participant
from models.RowStatus import RowStatus
from models.RowStatus import Status
from pathlib import Path
import pandas as pd
from typing import cast


class ExcelService:
    def __init__(self):
        self.fileName = Path(__file__).parent / "../participants.xlsx"
        self.EMPTY_SHEET = "--WARNING-- SheetName: {}. This sheet is empty."
        self.DISCARDED_HEADER = "--WARNING-- SheetName: {}, # {}. Header discarded. Row values: {}"
        self.MISSING_NAME = "--ERROR-- SheetName: {}, # {}. Name missing for email: {}"
        self.MISSING_EMAIL = "--ERROR-- SheetName: {}, # {}. Email missing for name: {}"
        self.MORE_VALUES = "--ERROR-- SheetName: {}, # {}. More than two values found. Row values: {}"
        self.SWAPPED_VALUES = "--WARNING-- SheetName: {}, # {}. Swapped email and name positions. Row values: {}"
        self.errors_title = "\n\nADDRESS THE FOLLOWING ERRORS ON THE PARTICIPANTS LIST AND RUN AGAIN\n\n"
        self.warnings_title = "\n\nWARNINGS PRESENT IN THE FILE. EXECUTION NOT BLOCKED\n\n"

    def get_participants_list(self) -> tuple[list[Participant], int]:
        sheets = pd.read_excel(self.fileName, sheet_name=None, header=None, dtype=str, keep_default_na=True)
        participants = []
        families_count = 0
        sheets_statuses = []
        any_sheet_errors = False

        for sheet_index, (sheet_name, df) in enumerate(sheets.items()):

            df, has_errors, row_statuses = self.validate_dataframe(df, sheet_name, sheet_index)
            sheets_statuses.extend(row_statuses)
            any_sheet_errors = any_sheet_errors or has_errors

            if df.empty:
                continue

            for _, row in df.iterrows():
                participants.append(Participant(row["name"], row["email"], sheet_name))
            families_count += 1

        # review sheet statuses. warnings are fine, throw if there are errors
        status_msg = ExcelService.get_file_status_summary(sheets_statuses) if sheets_statuses else ""
        if any_sheet_errors:
            raise Exception(self.errors_title + status_msg)
        if status_msg:
            print(self.warnings_title + status_msg)

        return participants, families_count

    def validate_dataframe(self, df: pd.DataFrame, sheet_name: str, sheet_index: int) -> tuple[pd.DataFrame, bool, list[RowStatus]]:
        has_errors = False
        # skip the empty dfs
        if df.empty:
            msg = self.EMPTY_SHEET.format(sheet_name)
            return df, False, [RowStatus(Status.WARNING, msg, 0, sheet_index)]

        # remove empty rows and empty columns
        df.dropna(axis=0, how="all", inplace=True)
        df.dropna(axis=1, how="all", inplace=True)

        verified_rows = []
        rows_statuses = []

        # set row status
        for i, (index, row) in enumerate(df.iterrows()):
            index = cast(int, index) + 1
            values = row.dropna().tolist()

            # discard the header row as a warning
            if ExcelService.is_header_row(i, values):
                msg = self.DISCARDED_HEADER.format(sheet_name, index, ", ".join(values))
                rows_statuses.append(
                    RowStatus(Status.WARNING, msg, index, sheet_index)
                )
                continue

            # error, row has more than two values
            if len(values) > 2:
                msg = self.MORE_VALUES.format(sheet_name, index, ", ".join(values))
                rows_statuses.append(
                    RowStatus(Status.ERROR, msg, index, sheet_index)
                )
                has_errors = True
                continue

            # error, no name was provided
            if len(values) in (1, 2) and all([EmailService.is_email(v) for v in values]):
                msg = self.MISSING_NAME.format(sheet_name, index, values[-1])
                rows_statuses.append(
                    RowStatus(Status.ERROR, msg, index, sheet_index)
                )
                has_errors = True
                continue

            # error, no email was provided
            if len(values) in (1, 2) and all([not EmailService.is_email(v) for v in values]):
                msg = self.MISSING_EMAIL.format(sheet_name, index, values[0])
                rows_statuses.append(
                    RowStatus(Status.ERROR, msg, index, sheet_index)
                )
                has_errors = True
                continue

            # email first, name second, swap them
            if len(values) == 2 and EmailService.is_email(values[0]) and not EmailService.is_email(values[1]):
                msg = self.SWAPPED_VALUES.format(sheet_name, index, ", ".join(values))
                rows_statuses.append(
                    RowStatus(Status.WARNING, msg, index, sheet_index)
                )
                values.reverse()
                verified_rows.append(values)
                continue

            # name and email, the expected behavior
            if len(values) == 2 and not EmailService.is_email(values[0]) and EmailService.is_email(values[1]):
                verified_rows.append(values)
                continue

        df = pd.DataFrame(verified_rows)
        # assign headers
        if not df.empty:
            df.columns = ["name", "email"]

        return df, has_errors, rows_statuses

    @staticmethod
    def is_header_row(index: int, values: list):
        if not index == 0:
            return False
        if any([EmailService.is_email(v) for v in values]):
            return False
        return True

    @staticmethod
    def get_file_status_summary(statuses: list[RowStatus]) -> str:
        statuses.sort(key=lambda s: (s.sheet_number, s.status != Status.ERROR, s.row_number))
        messages = [s.message for s in statuses]
        return "\n".join(messages)
