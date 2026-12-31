
import datetime

import bs4
import requests

from lvt.models import CATEGORY_T, TIMETABLE_DATE, Time, Session, Table, ParseException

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

def find_tables(soup: bs4.BeautifulSoup) -> dict[CATEGORY_T | str, Table]:
    tables: dict[CATEGORY_T | str, Table] = {}
    for table in soup.select(".weekly-timetable__category"):
        parsed = parse_table(table)
        tables[parsed.category] = parsed

    return tables


def fetch_page(date: datetime.date) -> bs4.BeautifulSoup:
    url = "https://www.better.org.uk/leisure-centre/lee-valley/ice-centre/timetable"

    url_options: dict[str, str] = {
        TIMETABLE_DATE : f"{date.year:04}-{date.month:02}-{date.day:02}",
    }

    req = requests.get(url=url, params=url_options)
    req.raise_for_status()

    return bs4.BeautifulSoup(markup=req.text, features="html.parser")

