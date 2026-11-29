# LIBRARY

| File | Kya |
|---|---|
| `channels.csv` | 40 interrogation channels (subs, uploads/month, type, purity) |
| `index.csv` | videos (channel, id, title, duration) — `tools/update.py` se bharti hai |

Purity:
- **PURE RAW** = interrogation room footage only (source ke liye)
- **NARRATED** = commentary channels (sirf research/competitor reference)

Search: `python3 tools/find_case.py search --channel "Red Crime" --n 10`
