from functools import cache
from typing import Annotated
from zoneinfo import available_timezones

from pydantic import AfterValidator


@cache
def _known_zones() -> frozenset[str]:
    # Reads the whole time zone database, so do it once.
    return frozenset(available_timezones())


def _check_zone(name: str) -> str:
    if name not in _known_zones():
        raise ValueError("Unknown time zone")
    return name


# An IANA time zone name, such as "America/New_York".
UserTimeZone = Annotated[str, AfterValidator(_check_zone)]
