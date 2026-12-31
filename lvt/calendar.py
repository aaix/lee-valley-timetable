from collections.abc import Iterable

import datetime

from ics import Calendar as iCal, Event

from lvt.models import Session

class CalHelper():
    def __init__(self) -> None:
        self.ics = iCal()

    def add_event(self, date: datetime.date, s: Session) -> None:
        assert s.time is not None
        e = Event(
            uid=s.make_uid(date),
            name=s.title,
            begin=datetime.datetime.combine(date, s.time.start),
            end=datetime.datetime.combine(date, s.time.end),
            description=s.location,
        )
        self.ics.events.add(e)

    def serialise(self) -> Iterable[str]:
        return self.ics.serialize_iter()