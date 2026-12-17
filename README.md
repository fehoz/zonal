# zonal
Several cities, one window: zonal keeps a short, ordered list of cities' clocks ticking in one window, so you can answer "what time is it for them right now?" without opening a browser or doing arithmetic.

**Status:** version 0.1.0. Small, finished enough to use daily, still missing the obvious extras listed at the bottom.

## The pitch in three lines

You collaborate with people in other places. Their local time is not obvious, and daylight saving shifts it twice a year in some regions and never in others. zonal reads the zone database that ships with Python, so those shifts are applied for you.

## Getting it running

Python 3.8 or later with tkinter is required. Zone data comes from the standard `zoneinfo` module, which needs the IANA database either from your operating system (Linux, macOS) or from the `tzdata` package (typically needed on Windows: `pip install tzdata`).

```
python3 app.py
```

Or, from the release archive: `python3 zonal.pyz`.

### If tzdata is missing

The app does not crash. It notices that the database cannot be read, shows a note at the bottom of the window, and falls back to a built-in list of about twenty well-known zones with fixed standard-time offsets (UTC, London, Paris, Berlin, Moscow, Dubai, Kolkata, Bangkok, Shanghai, Singapore, Tokyo, Sydney, Auckland, Sao Paulo, New York, Chicago, Denver, Los Angeles, Honolulu). In that mode daylight saving is **not** applied, so summer times can be an hour out. Installing tzdata fixes it.

## Daily use

Each row reads like this:

```
Asia/Tokyo           Thu 21:04:12  UTC+09:00
```

Name, weekday, time with seconds, and the current offset from UTC. The weekday matters more than people expect: it tells you at once that your colleague is already into tomorrow.

### Adding a zone

Type into the box at the top and press Enter. The matcher is forgiving:

1. An exact name, any capitalisation, wins (`europe/paris`).
2. Spaces count as underscores (`new york` finds `America/New_York`).
3. Otherwise, any text of three or more characters that appears inside a zone name is accepted, and the first match in alphabetical order is used (`kolkata`, `tokyo`, `lisbon`).

Be careful with partial names: `york` could mean several entries, and you get the alphabetically first. If the result is not the one you wanted, remove it and type more of the name. Unknown input shows a red message and changes nothing; duplicates are refused.

### Rearranging

Click a row, then use Ctrl+Up or Ctrl+Down to move it. Delete removes the selected row. Put the zone you care most about at the top.

### 12 or 24 hour clock

The checkbox at the top right switches between `21:04:12` and `09:04:12 PM`. The setting applies to the display only and is not remembered between runs.

## Shortcut list

| Shortcut | Action |
| --- | --- |
| Enter (in the box) | Add the typed zone |
| Ctrl+L | Jump to the box and select its text |
| Delete | Remove the selected row |
| Ctrl+Up / Ctrl+Down | Move the selected row |
| Ctrl+Q | Quit |

## Your list is stored here

`~/.config/zonal/zones.json` on Linux and macOS, `%APPDATA%\zonal\zones.json` on Windows. It is just an ordered array of zone names:

```
{"zones": ["UTC", "America/New_York", "Europe/London", "Asia/Tokyo"]}
```

You may edit it by hand while the app is closed. Names the system cannot resolve are kept in the list and shown as "unavailable" instead of being thrown away, which helps when you move a config between machines with different data.

A new install starts with UTC, New York, London and Tokyo.

## Example: planning a call

Suppose you are in Chicago and the list holds Chicago, London, Kolkata and Sydney. At 8 pm the London row reads 02:00 on the following weekday, Kolkata 07:30 and Sydney 13:00 (again the following day). Nobody wants a call at 2 am, so you can see at a glance that your overlap with London is the morning, and that Kolkata and Sydney are only workable for you very early or very late. That is the sort of question the weekday label and offset column answer without any mental arithmetic.

## Daylight saving, briefly

When the zone database is available, each row's offset comes from the rules for that exact moment, so the offset column changes on the day a region switches. For example New York moves from UTC-05:00 to UTC-04:00 in spring, while Tokyo stays at UTC+09:00 all year. Note that regions switch on different dates; for a couple of weeks each year the gap between, say, New York and London is one hour different from usual. If a colleague's time ever disagrees with zonal, check their offset first.

## Caveats

- The list is refreshed once per second. It is meant for reading, not for timing anything precisely.
- It shows the current moment only. There is no meeting planner or "what is 3 pm here in each zone" converter.
- Selecting a zone by country or city name only works when that name appears in the zone identifier. "India" will not find `Asia/Kolkata`; "Kolkata" will.
- Fixed-offset fallback ignores daylight saving, as said above.
- The window does not remember its size.

## Q and A

**Why is my zone missing from the fallback list?** The fallback only covers the names listed above. With a proper zone database, every IANA identifier works.

**Does it follow the computer's clock?** Yes. It asks the system for the current UTC moment and converts it, so a wrong system clock means wrong output everywhere.

**Is "UTC" the same as "GMT"?** For display, yes, to the second. London switches to British Summer Time in the northern summer; UTC never changes.

**Can two rows be the same city?** No, duplicates are refused.

## What might come next

- Remember the 12/24 hour choice.
- A reference line for "your" time and each row's difference from it.
- Sunrise-style shading to mark night hours.
- A pick-from-list dialog instead of free typing.

## Licence

MIT, see LICENSE.
