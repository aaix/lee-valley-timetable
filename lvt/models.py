from typing import Literal

import datetime
from dataclasses import dataclass


TIMETABLE_DATE = "timetables_items_date"
TIMETABLE_CATEGORY = "category"
type CATEGORY_T = Literal["Gym", "Ice Skating", "Fitness Classes", "Birthday Parties"]

class ParseException(Exception): ...


@dataclass
class Table:
    category: str
    sessions: list[Session]

@dataclass
class Session:
    time: Time | None
    title: str
    location: str
    spaces: str

    def __str__(self) -> str:
        if self.time is not None:
            time = f"{self.time.start}-{self.time.end}"
        else:
            time = "??????"
        return f"{time} {self.title} - {self.location}"

    def make_uid(self, date: datetime.date) -> str:
        return f"{date}-{self.title}-{self.time}-{self.location}".lower()

@dataclass
class Time:
    start: datetime.time
    end: datetime.time
