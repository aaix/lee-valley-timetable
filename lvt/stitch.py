import datetime
from collections import defaultdict


from lvt.models import Session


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
