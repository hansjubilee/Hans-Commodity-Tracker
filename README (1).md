# Commodity Price Tracker
#### Video Demo:<https://youtu.be/JvmTHzQF_fo>
#### Description:


This is my CS50P final project, a command-line tool written in Python that fetches live commodity prices and helps the user track them over
time. The idea came from an interest in commodities markets and the difficulty of finding a quick way to check prices for things like crude
oil, gold, or wheat without opening a finance website cluttered with adverts and unrelated information.


The program supports five commands. The `list` command shows every commodity the program knows about and the underlying ticker symbol on Yahoo
Finance. The `price` command fetches the latest price for one or more commodities and prints them in a table. The `add` and `remove` commands
manage a personal watchlist saved to disk, and the `watch` command fetches prices for everything on that watchlist in one go. Every time the
program fetches prices, it also appends them to a CSV log file, so over time the user builds up a small dataset of historical prices that can
be opened in Excel or analysed in any spreadsheet tool.


## What each file does


`project.py` contains the main program. It has a `main` function that reads command-line arguments and decides what to do, plus five other
functions that do the actual work. The `get_ticker` function takes a friendly commodity name like "crude" and returns the Yahoo Finance ticker
"CL=F". This means the user does not need to memorise futures symbols. The `get_price` function uses the yfinance library to fetch the most
recent two days of closing prices, then calculates the change and percent change. The `format_quotes` function takes a list of price
dictionaries and uses the tabulate library to produce a clean printed table. The `load_watchlist` and `save_watchlist` functions read and
write the watchlist as JSON.


`test_project.py` contains five test functions that can be run with pytest. The tests cover ticker resolution, price calculation, the
empty-data error case, the table formatting function, and the watchlist round trip. The tests use unittest.mock to fake the yfinance network
calls, so the tests run instantly without needing an internet connection. They also use pytest's tmp_path fixture and monkeypatch to redirect
the watchlist file to a temporary location, so running the tests does not interfere with the user's actual watchlist.


`requirements.txt` lists the four pip-installable libraries the project depends on. yfinance provides the price data, tabulate produces the
printed tables, pandas is used internally by yfinance, and pytest runs the test suite.


## Design choices


The biggest decision was to use a fixed dictionary of supported commodities rather than letting the user pass any ticker. This was chosen
because it makes the program friendlier to use. A user can type "crude" instead of remembering that WTI Crude Oil is "CL=F" on Yahoo Finance.
The trade-off is that the program will not work for commodities outside this list, but the list covers all the most commonly traded ones.


Another decision was to save the watchlist as JSON rather than a plain text file. JSON is easy to read and write with the standard library,
and it would be straightforward to extend the file format later if more features are added, for example saved alerts or price targets.



