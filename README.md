# Tapi Valley Banana Exports – HarvestIQ Release 1.0

Data project for Tapi Valley Banana Growers Cooperative, Raver.
Goal: find out if export earned more than selling locally, after rejection and pack house cost.

## Setup
1. `git clone <repo-url>`
2. `python -m venv .venv`
3. `.venv\Scripts\activate`
4. `pip install -r requirements.txt`
5. `python check_setup.py` → should say "All good"
6. Put the 12 client CSV files in `data/raw/` (never commit them)

## Commands
- `python -m pytest -q` → run tests
- `python -m streamlit run dashboard/app.py` → open dashboard

## Folders
- `pipeline/` loading and validation code
- `sql/` clean tables
- `metrics/` measures
- `dashboard/` Streamlit app
- `tests/` tests
- `docs/` design document and notes
- `data/` client data (not in Git)

## Team
| Area | Owner |
|---|---|
| Repository setup | Savaiz |
| Loading | TBD |
| Validation | TBD |
| Market data | TBD |
| Dashboard | TBD |

## Rules
- Never commit straight to main. Use a branch and a pull request.
- One teammate reviews before merging.
- Never commit data files, passwords or keys.