# Cricket Score Fetcher

a terminal app that fetches live and recent cricket scores using the cricapi.com API. you can see all current matches, filter by team name, and the app caches results so it doesnt waste your free api calls.

## Features

- fetch live and recent match scores from cricapi.com
- displays matches in a clean formatted table with scores and status
- filter by any team name (India, CSK, Australia, etc.)
- caches api response for 5 minutes so you dont hit the 100 calls/day limit unnecessarily
- shows how many api calls you've used today out of your limit
- manually refresh scores when you want fresh data

## Setup

**1. get a free api key**

go to https://cricapi.com and sign up for a free account. you get 100 api calls per day for free.

**2. install dependencies**

```
pip install -r requirements.txt
```

**3. run the app**

```
python cricket.py
```

on first run it will ask for your api key and offer to save it to `config.json` so you dont have to paste it every time.

or you can copy `config.example.json` to `config.json` and paste your key in there:

```
cp config.example.json config.json
```

## How caching works

every time scores are fetched the response gets saved to `cache.json` with a timestamp. the next time you ask for scores it checks if the cache is less than 5 minutes old — if yes it loads from there instead of calling the api. this helps stay within the 100 free calls/day limit.

you can clear the cache manually from the menu to force a fresh api call.

## Example output

```
╭──────────────────────────────────────┬────────┬────────────┬────────────────────────────────╮
│ Match                                │ Type   │ Date       │ Score                          │
├──────────────────────────────────────┼────────┼────────────┼────────────────────────────────┤
│ India vs Australia, 3rd ODI          │ ODI    │ 2025-05-10 │ India: 287/6 (50 ov)           │
│ CSK vs MI, IPL 2025                  │ T20    │ 2025-05-10 │ CSK: 198/4 (20 ov)             │
╰──────────────────────────────────────┴────────┴────────────┴────────────────────────────────╯
```

## What i learned building this

- how to make real http requests using the `requests` library
- parsing json responses from an external api
- caching api results to a file with timestamps to manage rate limits
- using `tabulate` to format data into clean terminal tables
- handling different errors (no internet, api errors, timeouts)

## What i want to add next

- scorecard view for a single match
- notifications when a match starts
- save favourite teams so filter runs automatically
