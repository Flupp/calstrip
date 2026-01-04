#!/usr/bin/env python3

import locale
locale.setlocale(locale.LC_ALL, "")

import argparse
from   datetime import date, datetime, timedelta
import re
import sys
from   typing import assert_never

import holidays

TODAY = date.today()

SUBSCRIPT = str.maketrans({
    "0": "₀", "1": "₁", "2": "₂", "3": "₃", "4": "₄",
    "5": "₅", "6": "₆", "7": "₇", "8": "₈", "9": "₉"
})



def int_or(s : str, default : int) -> int:
    if s:
        return int(s)
    else:
        return default


def date_from_week(year, week, day) -> date:
    # based on https://stackoverflow.com/a/17087427
    return datetime.strptime(f'{year}-W{week}-{day}',
                             '%G-W%V-%u').date()

def parse_date(date_str : str) -> date:
    """
    Parse a date in ISO 9001 format. When components on the left out from left,
    the respective components from today’s date are assumed. When components are
    left out from the right, a range is returned including exactly dates
    possible by filling the holes.

    >>> parse_date("2000-01-01")
    datetime.date(2000, 1, 1)
    >>> parse_date("200001-01")
    datetime.date(2000, 1, 1)
    >>> parse_date("2000-0101")
    datetime.date(2000, 1, 1)
    >>> parse_date("20000101")
    datetime.date(2000, 1, 1)

    >>> parse_date("2000-W1-1")
    datetime.date(2000, 1, 3)
    >>> parse_date("2000W1-1")
    datetime.date(2000, 1, 3)
    >>> parse_date("2000-W011")
    datetime.date(2000, 1, 3)
    >>> parse_date("2000W011")
    datetime.date(2000, 1, 3)

    >>> parse_date("2000--01")
    datetime.date(2000, 1, 1)
    """

    regex = re.compile(r"(?P<y>[0-9]{1,4})?(?:-)?(?P<w>W)?(?P<mw>[0-9]{1,2})?(?:-)?(?P<d>[0-9]{1,2})?")
    m = regex.match(date_str)
    if not m:
        raise ValueError("Cannot parse input as date.")

    y  = m['y']
    mw = m['mw']
    d  = m['d']

    if not y and not mw and not d:
        raise ValueError("At lease one date component needs to be specified.")

    if m['w']:
        return date_from_week(int_or(y, TODAY.year), int_or(mw, TODAY.month), int_or(d, TODAY.day))
    else:
        if d:
            return date(int_or(y, TODAY.year), int_or(mw, TODAY.month), int(d))
        elif mw:
            pass  # TODO range for days
        elif y:
            pass  # TODO range for months and days
        else:
            pass  # TODO unreachable



def calstrip(start: date, end: date, country: str | None, subdiv: str | None) -> str | None:
    if country:
        try:
            holdays = holidays.country_holidays(country, subdiv)
        except NotImplementedError as e:
            return f"Unknown country or subdivision.\n{e}."
    else:
        holdays = {}

    def fmt_day(d: date) -> str:
        ret = f"{d.day}"
        if d in holdays:
            ret = ret.translate(SUBSCRIPT)
            hs.append(f"{d.day}: {holdays[d]}")
        return ret

    last_month = None
    last_year = None
    dt = start - timedelta(days=start.weekday())
    while dt <= end:
        hs = []
        d1 = fmt_day(dt); dt = dt + timedelta(days=1)
        d2 = fmt_day(dt); dt = dt + timedelta(days=1)
        d3 = fmt_day(dt); dt = dt + timedelta(days=1)
        d4 = fmt_day(dt); dt = dt + timedelta(days=1)
        d5 = fmt_day(dt); dt = dt + timedelta(days=1)
        d6 = fmt_day(dt); dt = dt + timedelta(days=1)
        d7 = fmt_day(dt)

        year_or_month = ""
        if not last_year or last_year != dt.year:
            last_year = dt.year
            year_or_month = last_year
        elif not last_month or last_month != dt.month:
            last_month = dt.month
            year_or_month = f"{dt:%b}"

        print(f"{year_or_month:>4} │ {dt.isocalendar().week:2} │ {d1:>2} {d2:>2} {d3:>2} {d4:>2} {d5:>2}┆{d6:>2} {d7:>2} │{' ' if hs else ''}{', '.join(hs)}")

        dt = dt + timedelta(days=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('start', type = parse_date, default = TODAY)
    parser.add_argument('end', type = parse_date, default = TODAY)
    parser.add_argument('-c', '--country')
    parser.add_argument('-s', '--subdivision')

    args = parser.parse_args()

    # print(args.start, args.end)
    # return

    return calstrip(args.start, args.end, args.country, args.subdivision)


if __name__ == '__main__':
    sys.exit(main())
