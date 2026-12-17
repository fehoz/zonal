# Changelog

## 0.1.0 - 2026-12-17

- Live list of time zones with weekday, time and UTC offset, updated each second.
- Add zones by typing an exact or partial IANA name; remove and reorder rows.
- 12 hour and 24 hour display toggle.
- Uses `zoneinfo`; falls back to a built-in table of fixed offsets when tzdata is unavailable, with an on-screen notice.
- Zone list saved in `~/.config/zonal/zones.json` (`%APPDATA%\zonal` on Windows).
- Shortcuts: Delete, Ctrl+Up, Ctrl+Down, Ctrl+L, Ctrl+Q.
