# UCI Online Retail: data-quality report, charts and cleaned data

Assignment deliverable for the data-quality task in the Python AI & Data Science course.
Everything here was produced from the raw dataset in this folder; no figure was copied from a
tutorial or typed in by hand.

## Dataset

| | |
|---|---|
| Name | Online Retail |
| Publisher | UCI Machine Learning Repository, dataset 352 |
| Page | https://archive.ics.uci.edu/dataset/352/online+retail |
| DOI | https://doi.org/10.24432/C5BW33 |
| Citation | Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. |
| Paper | Chen, D., Sain, S. L., & Guo, K. (2012). Data mining for the online retail industry. *Journal of Database Marketing & Customer Strategy Management*, 19(3). |
| Licence | CC BY 4.0 |
| Raw file | `Online Retail.xlsx` (541,909 rows x 8 columns) |
| Period covered | 1 December 2010 to 9 December 2011 |
| Contents | One year of transactions from a UK-registered online gift retailer; many customers are wholesalers |
| Currency | Pounds sterling (UnitPrice) |

Columns: `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`,
`CustomerID`, `Country`.

Note: the UCI page's metadata says the dataset has no missing values. The file itself has
135,080 missing `CustomerID` and 1,454 missing `Description` entries, which is what this report
measures.

## Files

| File | What it is |
|---|---|
| `report/data_quality_report.pdf` | The report: baseline metrics, findings, decision log, before/after, limitations (4 pages, black and white) |
| `charts/chart_missing_values.png` | Missing values per column |
| `charts/chart_quantity_price_iqr.png` | Quantity and UnitPrice distributions with 1.5 x IQR fences |
| `scripts/clean_online_retail.py` | The cleaning pipeline; prints every number in the report and writes the cleaned CSV |
| `scripts/make_charts.py` | Draws the two charts |
| `README.md` | This file |
| `Data_Quality_Online_Retail.ipynb` | Final notebook covering Tasks 1-9 || `online_retail_clean.csv` | Not in the repo: the cleaned sales table (522,504 rows, 9 columns), written by the pipeline into the folder you run it from |

## Tools

- Python 3
- pandas 2.3.3 (reading the Excel file, the cleaning pipeline)
- matplotlib 3.10.9 (charts)
- ReportLab (the PDF)

## Reproducing the numbers

```bash
# 1. get the raw file into this folder
curl -L -o online_retail.zip "https://archive.ics.uci.edu/static/public/352/online+retail.zip"
unzip online_retail.zip          # gives "Online Retail.xlsx"

# 2. clean and print every figure quoted in the report
python3 scripts/clean_online_retail.py   # also writes online_retail_clean.csv

# 3. redraw the charts
python3 scripts/make_charts.py
```

## What the cleaning does

Starting from 541,909 rows, in this order:

1. Trim leading and trailing spaces from `Description` (113,452 rows changed, none removed).
2. Drop 5,268 exact duplicate rows (0.97%).
3. Move 9,251 cancellation rows (`InvoiceNo` starting with "C") to a separate returns table.
4. Drop 1,336 negative-quantity rows that are not cancellations (all zero-priced stock adjustments).
5. Drop 1,176 rows with `UnitPrice` of zero or below.
6. Drop 2,374 rows whose `StockCode` is not a product (postage, fees, manual entries, gift vouchers).
7. Keep rows with a missing `CustomerID` and flag them instead of imputing.
8. Add `TotalPrice = Quantity x UnitPrice`.

Result: **522,504 rows (96.42%)**, 19,773 invoices, 4,334 identified customers, 3,900 products,
38 countries, and cleaned sales of **GBP 10,246,820.87** (against GBP 9,747,747.93 in the raw file,
which nets cancellations and fees against sales).

## Intended purpose of the cleaned data

The cleaned table is for descriptive and analytical work on the shop's sales: revenue and volume by
product, country and month; basket and order-value analysis; product rankings; and customer analysis
for the identified customers (RFM, repeat purchase, country mix). It is a starting point for the
segmentation and modelling work that follows this assignment.

It is not an accounting ledger. Cancellations, zero-value adjustments and postage have been moved
out, so summing line values will not reproduce the invoices the shop issued, and it should not be
used to reconcile accounts.

## Known limitations

- 25.14% of the cleaned rows (131,354) have no `CustomerID`. They are kept, but any customer-level
  result covers only the 4,334 identified customers.
- Removing 5,268 duplicates assumes two identical lines on one invoice are a recording error; if
  they were genuine repeat lines, order values are understated by up to GBP 21,740.98 in total.
- Cancellations are not matched to the invoices they reverse, so the file supports counts and values
  of returns, not a true net revenue per order.
- The IQR fences describe the data rather than define errors. No row was removed for being an
  outlier: large quantities are wholesale orders, which are the shop's normal business.
