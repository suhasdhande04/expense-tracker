# Expense Tracker

A small web app to log daily expenses and see where the money goes each month.
Built with Flask and SQLite.

## Features
- Add expenses with title, amount, category and date
- Filter by month and see the monthly total
- Category-wise breakdown as a doughnut chart (Chart.js)
- Delete entries

## Run locally
```
pip install -r requirements.txt
python app.py
```
Then open http://127.0.0.1:5000

## How it works
- `app.py` has three routes: `/` (list + summary), `/add` and `/delete/<id>`.
- Data is stored in a single SQLite table `expenses`. The monthly filter uses
  `substr(spent_on, 1, 7)` since dates are stored as `YYYY-MM-DD` strings.
- The category totals come from a `GROUP BY` query and are passed to the
  template, which hands them to Chart.js.

## Things I want to add
- Login so multiple users can keep separate data
- Monthly budget per category with a warning when crossed
- Export to CSV
