import datetime
import argparse
import io
from zoneinfo import ZoneInfo

import lvt
from lvt.calendar import CalHelper


parser = argparse.ArgumentParser(
    prog="Lee Valley timetable scraper",
    description="Scrape the timetable and build a ics file that can be uploaded to R2",
    epilog="Can also be used as a module",
)

parser.add_argument("-d", "--days", help="The number of days into the future to scrape", type=int, dest="days")
parser.add_argument("-f", "--file", help="The ics filename e.g. 'timetable.ics'", type=str, dest="filename")


def todays_date() -> datetime.date:
    return datetime.datetime.now(ZoneInfo("Europe/London")).date()


def build_timetable(days: int) -> tuple[tuple[str, CalHelper], ...]:

    date = todays_date()
    all_events = CalHelper()
    public_events = CalHelper()
    patch_events = CalHelper()

    for _ in range(days):

        page = lvt.fetch_page(date=date)
        tables = lvt.find_tables(page)

        if (ice_skating := tables.get("Ice Skating")):
            print(f"ICE ON {date}")
            for s in lvt.stitch_all(ice_skating.sessions):
                if not s.time:
                    print("Skipping", s)
                    continue


                all_events.add_event(date, s)

                if "patch" in s.title.lower():
                    patch_events.add_event(date, s)
                else:
                    public_events.add_event(date, s)

        else:
            print(f"NO ICE ON {date}")

        date += datetime.timedelta(days=1)

    return (
        ("all", all_events),
        ("public", public_events),
        ("patch", patch_events),    
    )


def upload_cal(cal: CalHelper, filename: str):
    from lvt import cloud
    cloud.put_file(
        "lee-valley-timetable",
        filename,
        io.BytesIO(cal.serialise().encode(encoding="utf-8")),
        "text/calendar"
    )

if __name__ == "__main__":
    args = parser.parse_args()

    days = args.days
    filename = args.filename

    cals = build_timetable(days)
    for subname, cal in cals:
        upload_cal(cal, f"{filename}-{subname}.ics")