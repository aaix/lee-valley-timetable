import datetime
from zoneinfo import ZoneInfo

import lvt
from lvt.calendar import CalHelper


def todays_date() -> datetime.date:
    return datetime.datetime.now(ZoneInfo("Europe/London")).date()


date = todays_date()
cal = CalHelper()

for _ in range(3):

    page = lvt.fetch_page(date=date)
    tables = lvt.find_tables(page)

    if (ice_skating := tables.get("Ice Skating")):
        print(f"ICE ON {date}")
        for s in lvt.stitch_all(ice_skating.sessions):
            print(s)
            if not s.time:
                continue
            cal.add_event(date, s)

    else:
        print(f"NO ICE ON {date}")

    date += datetime.timedelta(days=1)

with open("leevalley.ics", "w+") as f:
    f.writelines(cal.serialise())

