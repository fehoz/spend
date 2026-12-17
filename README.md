# spend
**spend** keeps a plain, honest list of what you paid for, adds up each calendar month, and breaks the total down by category, all in a single window with no accounts and no cloud.


## What it is (and is not)

It is a ledger. You type a date, an amount, a category and an optional note, press Enter, and the row appears. There is a month selector, and for the chosen month you see the total and a per-category breakdown sorted from biggest to smallest.

It is not a budgeting service, not a bank importer and not a currency converter. Amounts are numbers with two decimals and the program never asks what currency they are in. Use the one you live in, and keep to it.

## Installing

Python 3.8+ with tkinter. Then run

    python3 app.py

or, from a release download, `python3 spend.pyz`. Nothing needs to be installed from the package index.

## Adding an expense

1. The date field starts as today, in `YYYY-MM-DD` form. Change it for a past purchase.
2. Type the amount. Commas are allowed as thousands separators, so `1,200.50` works. Zero and negative amounts are refused, as are values that are not numbers.
3. Pick a category from the list or type a new one. Categories are free text. The built-in suggestions are Food, Rent, Transport, Bills, Health, Fun and Other.
4. Add a note if you want. It is shown in the table and included in the CSV export.
5. Press Enter. The list jumps to the month of the entry you just added, so you always see it.

If something is wrong, a red message appears above the table and nothing is saved.

## The month view

The "Month" box holds `YYYY-MM`. Edit it directly, click the arrow buttons, or use Ctrl+Left and Ctrl+Right. The table shows that month's entries, newest first. Next to the box the total is displayed. Under the table the categories are listed with their totals, again largest first.

You can also type a partial value. Entering just `2026` filters the table to the whole of 2026, which works as a yearly total. The arrow buttons expect a full month and will reset to the current month if the box holds something else.

## Keyboard

| Keys | Effect |
| --- | --- |
| Enter | Add the entry in the form |
| Delete | Remove the selected rows (while the table has focus) |
| Ctrl+E | Export the displayed month to a CSV file |
| Ctrl+Left | Previous month |
| Ctrl+Right | Next month |

Select several rows with Shift or Ctrl clicking before deleting. There is no confirmation dialog and no undo, so be sure.

## Where the numbers go

Everything is in one JSON file: `~/.config/spend/expenses.json` (on Windows, `%APPDATA%\spend\expenses.json`). Each entry stores a date, a category, a note and the amount as a whole number of cents, so there is no floating-point drift when you add many entries. The file is rewritten after each change. You can back it up by copying it, and edit it by hand when the app is closed. Entries that do not have the expected fields are skipped when loading.

CSV export writes date, category, amount and note in chronological order. Amounts are written without thousands separators so spreadsheets read them as numbers.

## Limits

- One currency, no conversion, no exchange rates.
- No recurring entries, no budgets or limits and no charts.
- No editing of an existing row: delete it and add it again.
- Category totals are by exact spelling, so `food` and `Food` are two categories.
- Only month, year-prefix and full-list views. There is no custom date range.
- The file is not locked, so do not run two copies at once; the last one to save wins.

## FAQ

**Can I import my bank statement?**
Not today. The CSV export goes one way.

**Why cents internally?**
To make sure 0.10 plus 0.20 is exactly 0.30.

**Why is my new entry missing from the list?**
The view jumps to the entry's month, so check that you did not type an unexpected date. A date such as 2026-13-01 is refused; so is 17-12-2026.

**How do I see everything?**
Clear the Month box. An empty prefix matches every entry, and the total shows the lifetime sum.

## Roadmap

Editing in place, recurring entries, a budget per category with a warning, and a simple bar chart per month.

## Under the hood

The whole program is one file. Parsing the amount multiplies by one hundred and rounds, which is how decimal input becomes whole cents. Totals are plain integer sums grouped by category, and formatting divides by one hundred with thousands separators only at the moment of display. The table is a tkinter Treeview whose row identifiers are the positions of entries in the saved list, which is how Delete knows which records to remove even when the view is filtered and sorted differently from storage order.

Because the month filter is a text prefix on the stored date string, the same mechanism gives you month, year and everything views without extra code. The category list in the form is a combo box you can type into, so a new category exists the moment you add an entry that uses it.

## Habits that make it useful

Enter expenses the same day, even if only once an evening. A month of memory-based entries is always less accurate than a week of fresh ones. Keep categories few; five to eight is plenty, and the monthly breakdown gets harder to read beyond that. Pick one spelling for each and stay with it, because totals match on exact text.

For shared costs, either record only your own share, or add the full amount with a note such as "split with Sam". The app has no notion of who owes whom.

At the end of the month, press Ctrl+E, save the CSV, and keep it somewhere safe. Then step to the next month and carry on. The JSON file keeps growing, but even years of daily entries stay small, a few hundred kilobytes at most.

MIT, see LICENSE.
