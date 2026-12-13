from models.Participant import Participant
from random import sample, choice, shuffle
from pathlib import Path


class ParticipantsService:
    def __init__(self):
        self.fileName = Path(__file__).parent / "participants.xlsx"
        self.same_family_score = 1
        self.cycles_number = 500

    def get_best_participants_cycle(self, participants: list[Participant], families_count: int) -> list[Participant]:

        # if there is only one family, the scoring mechanism is meaningless
        if families_count == 1:
            shuffle(participants)
            return participants

        n = len(participants)

        # generate 'self.cycles_number' cycles and calculate their score
        cycles = [{"cycle": sample(participants, len(participants)), "score": 0} for _ in range(self.cycles_number)]

        # calculate the score for each cycle
        best_score = n * self.same_family_score
        for cycle in cycles:
            for i in range(n):
                p1 = cycle["cycle"][i-1]
                p2 = cycle["cycle"][i]
                if p1.family == p2.family:
                    cycle["score"] += self.same_family_score
            best_score = min(best_score, cycle["score"])

        # get all cycles with the best score
        cycle_candidates = [c for c in cycles if c["score"] == best_score]

        # randomly pick one
        return choice(cycle_candidates)["cycle"]






