from datetime import datetime
from zoneinfo import ZoneInfo

from mcp.server.fastmcp import FastMCP

TIMEZONE = "America/New_York"

mcp = FastMCP("datetime")


@mcp.tool()
def get_current_datetime(format: str = "full") -> str:
    """
    Returns the current local date, time, day of the week, and timezone.
    Call this whenever the user asks about the current date, time, day,
    or anything time-sensitive.

    Args:
        format: 'full' returns date + time + timezone (default),
                'date_only' returns just the date,
                'time_only' returns just the time.
    """
    tz = ZoneInfo(TIMEZONE)
    now = datetime.now(tz)
    if format == "date_only":
        return now.strftime("%A, %B %d, %Y")
    if format == "time_only":
        return now.strftime("%I:%M:%S %p %Z")
    return now.strftime("%A, %B %d, %Y at %I:%M:%S %p %Z")


if __name__ == "__main__":
    mcp.run(transport="stdio")
