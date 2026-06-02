import calendar


def generate_century_dates(
    start_year: int,
    end_year: int,
    include_full: bool = False,
    include_varied: bool = False,
    include_global: bool = False,
    include_extra: bool = False,
):
    """
    Generate dates for each year in the range [start_year, end_year] in various formats.

    Yields:
        - "YYYY" (year only)
        - "MM/YYYY" for each month (e.g., "01/1900")
        - If include_full is True, yields standard full dates:
            - "YYYY-MM-01" (first day) and "YYYY-MM-DD" (last day) for each month.
        - If include_varied is True, yields additional formats for first and last day:
            - DD-MM-YY, DD-MM-YYYY, and DD-MMM-YYYY.
        - If include_global is True, yields even more formats for first and last day:
            - MM-DD-YYYY, YYYY/MM/DD, DD.MM.YYYY, YYYYMMDD, MM\\DD\\YYYY
        - If include_extra is True, yields even more formats for first and last day:
            - MMDDYYYY, DDMMMYY, MMM-DD-YYYY, YYYY.MM.DD
    """
    for year in range(start_year, end_year + 1):
        yield str(year)  # Year only
        for month in range(1, 13):
            yield f"{month:02}/{year}"  # Month/Year format
            if include_full:
                # Standard full date formats (ISO)
                yield f"{year}-{month:02}-01"  # First day
                last_day = calendar.monthrange(year, month)[1]
                yield f"{year}-{month:02}-{last_day:02}"  # Last day
            if include_varied:
                # Additional varied formats for first and last day:
                last_day = calendar.monthrange(year, month)[1]
                # First day
                yield f"01-{month:02}-{str(year)[-2:]}"  # DD-MM-YY
                yield f"01-{month:02}-{year}"  # DD-MM-YYYY
                yield f"01-{calendar.month_abbr[month]}-{year}"  # DD-MMM-YYYY
                # Last day
                yield f"{last_day:02}-{month:02}-{str(year)[-2:]}"  # DD-MM-YY
                yield f"{last_day:02}-{month:02}-{year}"  # DD-MM-YYYY
                yield f"{last_day:02}-{calendar.month_abbr[month]}-{year}"  # DD-MMM-YYYY
            if include_global:
                # Even more formats
                last_day = calendar.monthrange(year, month)[1]
                # First day
                yield f"{month:02}-{1}-{year}"  # MM-DD-YYYY
                yield f"{year}/{month:02}/{1}"  # YYYY/MM/DD
                yield f"{1}.{month:02}.{year}"  # DD.MM.YYYY
                yield f"{year}{month:02}{1}"  # YYYYMMDD
                yield f"{month:02}\\{1}\\{year}"  # MM\DD\YYYY
                # Last day
                yield f"{month:02}-{last_day:02}-{year}"  # MM-DD-YYYY
                yield f"{year}/{month:02}/{last_day:02}"  # YYYY/MM/DD
                yield f"{last_day:02}.{month:02}.{year}"  # DD.MM.YYYY
                yield f"{year}{month:02}{last_day:02}"  # YYYYMMDD
                yield f"{month:02}\\{last_day:02}\\{year}"  # MM\DD\YYYY
            if include_extra:
                # Even more formats
                last_day = calendar.monthrange(year, month)[1]
                # First day
                yield f"{month:02}{1}{year}"  # MMDDYYYY
                yield f"01{calendar.month_abbr[month]}{str(year)[-2:]}"  # DDMMMYY
                yield f"{calendar.month_abbr[month]}-{1}-{year}"  # MMM-DD-YYYY
                yield f"{year}.{month:02}.{1}"  # YYYY.MM.DD
                # Last day
                yield f"{month:02}{last_day:02}{year}"  # MMDDYYYY
                yield f"{last_day:02}{calendar.month_abbr[month]}{str(year)[-2:]}"  # DDMMMYY
                yield f"{calendar.month_abbr[month]}-{last_day:02}-{year}"  # MMM-DD-YYYY
                yield f"{year}.{month:02}.{last_day:02}"  # YYYY.MM.DD


if __name__ == "__main__":
    # Example usage: generate dates for 1900 with all formats enabled
    for date_str in generate_century_dates(
        1900,
        1999,
        include_full=True,
        include_varied=True,
        include_global=True,
        include_extra=True,
    ):
        print(date_str)
