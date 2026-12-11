from models.Participant import Participant
from pathlib import Path
import pandas as pd


class ExcelService:
    def __init__(self):
        self.fileName = Path(__file__).parent / "../participants.xlsx"

    def get_participants_list(self) -> tuple[list[Participant], int]:
        sheets = pd.read_excel(self.fileName, sheet_name=None, header=None)
        participants = []
        families_count = 0

        for sheet_name, df in sheets.items():

            df, is_valid, errors_list = self.validate_dataframe(df, sheet_name)

            if not is_valid:
                continue

            # assign headers
            df.columns = ["name", "email"]

            for _, row in df.iterrows():
                participants.append(Participant(row["name"], row["email"], sheet_name))
            families_count += 1

        return participants, families_count

    @staticmethod
    def validate_dataframe(df: pd.DataFrame, sheet_name) -> tuple[pd.DataFrame, bool, list[str]]:
        # skip the empty dfs
        if df.shape[0] == 0 or df.shape[1] == 0:
            return df, False, [f"{sheet_name} is empty"]

        # remove empty rows and empty columns
        df.dropna(axis=0, how="all", inplace=True)
        df.dropna(axis=1, how="all", inplace=True)

        # remove rows NAs
        clean_rows = [row.dropna().tolist() for _, row in df.iterrows()]
        # keep only the first and second row
        df = pd.DataFrame(clean_rows)[[0, 1]]

        return df, True, []
