from collections import defaultdict
from dataclasses import dataclass
from typing import Literal


import requests
import datetime

from zoneinfo import ZoneInfo

import bs4
import ics
from bs4 import BeautifulSoup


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


def elem_text_only[T](elem: bs4.Tag, default: T = "") -> str | T:
    if sub := elem.find(string=True, recursive=False):
        return sub.text.strip()
    return default

def parse_timeslot(txt: str) -> Time | None:
    if txt == "":
        return None

    start, end = map(parse_time, txt.split("–"))

    return Time(
        start=start,
        end=end
    )

def parse_time(time: str) -> datetime.time:
    hour, minute = time.strip().split(":")
    return datetime.time(hour=int(hour), minute=int(minute))

def parse_location(txt: str, section_aware: bool = False) -> str:
    if section_aware:
        return txt
    return txt.split("Section")[0]




def parse_session(row: bs4.Tag) -> Session:
    if not (time := row.select_one(".weekly-timetable__time")):
        raise ParseException("Cannot find time text")

    if not (session := row.select_one(".weekly-timetable__session")):
        raise ParseException("Cannot find session text")

    if not (location := row.select_one(".weekly-timetable__location")):
        raise ParseException("Cannot find location text")

    spaces = row["data-spaces"]

    return Session(
        time=parse_timeslot(elem_text_only(time)),
        title=elem_text_only(session),
        location=parse_location(elem_text_only(location)),
        spaces=str(spaces)
    )
    


def parse_table(table: bs4.Tag) -> Table:
    if not (category := table.select_one(".weekly-timetable__category-name")):
        raise ParseException("Cannot find category text")

    session_entries = table.select("tbody > .weekly-timetable__row")

    sessions: list[Session] = []

    for session_tag in session_entries:
        sessions.append(parse_session(session_tag))

    return Table(
        category=category.text,
        sessions=sessions
    )

    
    ...

def find_tables(soup: BeautifulSoup) -> dict[CATEGORY_T, Table]:
    tables: dict[CATEGORY_T, Table] = {}
    for table in soup.select(".weekly-timetable__category"):
        parsed = parse_table(table)
        tables[parsed.category] = parsed

    return tables


def todays_date() -> datetime.date:
    return datetime.datetime.now(ZoneInfo("Europe/London")).date()


def fetch_page(date: datetime.date) -> BeautifulSoup:
    url = "https://www.better.org.uk/leisure-centre/lee-valley/ice-centre/timetable"

    url_options: dict[str, str] = {
        TIMETABLE_DATE : f"{date.year:04}-{date.month:02}-{date.day:02}",
    }

    req = requests.get(url=url, params=url_options)
    req.raise_for_status()

    return BeautifulSoup(markup=req.text, features="html.parser")


def stitch_sessions(sessions: list[Session]) -> list[Session]:
    """
    Take a list of chronological sessions of the same type
    and stitches together sessions with continuous start-end times
    """

    stitched: list[Session] = []
    stitches = 0

    last_session: Session | None = None
    for current_session in sessions:
        # skip sessions without a timeslot
        if not current_session.time:
            continue


        # if nothing to stitch to
        if last_session is None:
            last_session = current_session
            continue

        assert last_session.time

        # if time overlap
        if (current_session.time.start <= last_session.time.end):
            last_session.time.end = current_session.time.end
            last_session.spaces = min(last_session.spaces, current_session.spaces)
            stitches += 1
            continue



        # else dont stitch
        stitched.append(last_session)
        last_session = current_session
        continue

    if last_session is not None:
        stitched.append(last_session)

    return stitched

def stitch_all(sessions: list[Session]) -> list[Session]:
    """Split sessions into different types,locations then stitch them"""
    pairs: dict[tuple[str, str], list[Session]] = defaultdict(list)

    stitched: list[Session] = []

    for s in sessions:
        pairs[(s.title, s.location)].append(s)


    for sessions in pairs.values():
        stitched.extend(stitch_sessions(sessions))

    return sorted(stitched, key=lambda s: s.time.start if s.time else datetime.time())

date = todays_date()
cal = ics.Calendar()

for _ in range(14):

    page = fetch_page(date=date)
    tables = find_tables(page)

    if (ice_skating := tables.get("Ice Skating")):
        print(f"ICE ON {date}")
        for s in stitch_all(ice_skating.sessions):
            print(s)
            if not s.time:
                continue
            e = ics.Event(
                uid=s.make_uid(date),
                name=s.title,
                begin=datetime.datetime.combine(date, s.time.start),
                end=datetime.datetime.combine(date, s.time.end),
                description=s.location,
            )
            cal.events.add(e)

    else:
        print(f"NO ICE ON {date}")

    date += datetime.timedelta(days=1)

with open("leevalley.ics", "w+") as f:
    f.writelines(cal.serialize_iter())

