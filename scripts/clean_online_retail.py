"""Data-quality pipeline for the UCI Online Retail dataset.

Input : Online Retail.xlsx  (UCI ML Repository, dataset 352)
Output: online_retail_clean.csv, and every number quoted in the report printed to stdout.

Run: python3 clean_online_retail.py
"""
import pandas as pd

pd.set_option('display.width', 120)
df = pd.read_excel('Online Retail.xlsx')
n0 = len(df)
money = lambda d: float((d.Quantity * d.UnitPrice).sum())

print(f'== Raw file: {n0:,} rows, {df.shape[1]} columns')
print(f'   period {df.InvoiceDate.min()} to {df.InvoiceDate.max()}')
print(f'   {df.InvoiceNo.nunique():,} invoices, {df.CustomerID.nunique():,} customers, '
      f'{df.StockCode.nunique():,} stock codes, {df.Country.nunique()} countries')
print(f'   gross revenue as recorded: {money(df):,.2f}')

# ---- 1. missing values ----
print('\n== Missing values')
for c in df.columns:
    print(f'   {c:<12} {df[c].isna().sum():>7,}  ({df[c].isna().mean()*100:5.2f}%)')
print('   every row with a missing Description has UnitPrice = 0:',
      bool((df.loc[df.Description.isna(), 'UnitPrice'] == 0).all()))

# ---- 2. duplicates ----
dup = df[df.duplicated(keep='first')]
print(f'\n== Exact duplicate rows: {len(dup):,} ({len(dup)/n0*100:.2f}%), '
      f'over {dup.InvoiceNo.nunique():,} invoices, worth {money(dup):,.2f}')

# ---- 3. cancellations and negative quantities ----
inv = df.InvoiceNo.astype(str)
cancel = df[inv.str.startswith('C')]
nonc = df[(df.Quantity < 0) & ~inv.str.startswith('C')]
print(f'\n== Cancellation invoices ("C"): {len(cancel):,} rows, {money(cancel):,.2f}')
print(f'   negative quantity outside cancellations: {len(nonc):,} rows, '
      f'all zero-priced: {bool((nonc.UnitPrice == 0).all())}')
print('   their labels:', nonc.Description.fillna("(missing)").str.strip().str.lower().value_counts().head(4).to_dict())

# ---- 4. prices ----
print(f'\n== UnitPrice zero: {(df.UnitPrice == 0).sum():,}   negative: {(df.UnitPrice < 0).sum():,} '
      f'({money(df[df.UnitPrice < 0]):,.2f})')
print('   negative-price rows:', df.loc[df.UnitPrice < 0, 'Description'].unique().tolist())

# ---- 5. non-product stock codes ----
sc = df.StockCode.astype(str)
nonprod = df[~sc.str.match(r'^\d{5}')]
print(f'\n== Non-product stock codes: {len(nonprod):,} rows, {nonprod.StockCode.nunique()} codes, '
      f'{money(nonprod):,.2f}')

# ---- 6. text quality ----
desc = df.Description.dropna().astype(str)
ws = int((desc != desc.str.strip()).sum())
print(f'\n== Descriptions with leading/trailing spaces: {ws:,} ({ws/n0*100:.2f}% of rows)')
print(f'   distinct descriptions: {df.Description.nunique():,} raw, '
      f'{df.Description.astype(str).str.strip().nunique():,} after trimming')
d = df.dropna(subset=['Description'])
multi = d.groupby('StockCode').Description.nunique()
multi = multi[multi > 1]
print(f'   stock codes with more than one Description: {len(multi):,}, '
      f'{int(d.StockCode.isin(multi.index).sum()):,} rows (of rows that have a Description)')

# ---- 7. IQR fences ----
print('\n== 1.5 x IQR fences')
for name, s in (('Quantity', df.Quantity), ('UnitPrice', df.UnitPrice)):
    q1, q3 = s.quantile(.25), s.quantile(.75); iqr = q3 - q1
    lo, hi = q1 - 1.5*iqr, q3 + 1.5*iqr
    print(f'   {name:<9} Q1={q1:g} Q3={q3:g} IQR={iqr:g} fences {lo:g} / {hi:g}  '
          f'outside {(s < lo).sum() + (s > hi).sum():,} rows '
          f'({(s < lo).sum()} below, {(s > hi).sum()} above)')

# ---- 8. cleaning pipeline ----
print('\n== Cleaning pipeline')
w = df.copy()
w['Description'] = w['Description'].astype(str).str.strip().replace('nan', pd.NA)
removed = {}

def drop(mask, label, keep=False):
    global w
    part = w[~mask] if keep else w[mask]
    removed[label] = (len(part), round(money(part), 2))
    w = w[~mask] if keep else w[~mask]

print(f'   start                      {len(w):>8,}')
drop(w.duplicated(keep='first'), 'exact duplicates')
print(f'   after dropping duplicates  {len(w):>8,}')
drop(w.InvoiceNo.astype(str).str.startswith('C'), 'cancellations')
print(f'   after cancellations        {len(w):>8,}')
drop(w.Quantity <= 0, 'negative quantity')
print(f'   after negative quantity    {len(w):>8,}')
drop(w.UnitPrice <= 0, 'non-positive price')
print(f'   after non-positive price   {len(w):>8,}')
drop(~w.StockCode.astype(str).str.match(r'^\d{5}'), 'non-product codes')
print(f'   final                      {len(w):>8,}  ({len(w)/n0*100:.2f}% of the raw file)')

w['TotalPrice'] = w.Quantity * w.UnitPrice
print('\n   revenue removed with each step:')
for k, (cnt, rev) in removed.items():
    print(f'      {k:<20} {cnt:>7,} rows  {rev:>15,.2f}')
print(f'   raw total {money(df):,.2f}  ->  cleaned sales {w.TotalPrice.sum():,.2f}  '
      f'(difference {w.TotalPrice.sum()-money(df):,.2f})')

# ---- 9. cleaned file summary ----
print('\n== Cleaned file')
print(f'   rows {len(w):,}  invoices {w.InvoiceNo.nunique():,}  customers {w.CustomerID.nunique():,}  '
      f'stock codes {w.StockCode.nunique():,}  countries {w.Country.nunique()}')
print(f'   missing CustomerID {w.CustomerID.isna().sum():,} ({w.CustomerID.isna().mean()*100:.2f}%)   '
      f'missing Description {w.Description.isna().sum():,}')
print(f'   duplicates {w.duplicated().sum()}   negative quantity {(w.Quantity <= 0).sum()}   '
      f'non-positive price {(w.UnitPrice <= 0).sum()}')
print(f'   average invoice value {w.groupby("InvoiceNo").TotalPrice.sum().mean():,.2f}')
print(f'   period {w.InvoiceDate.min().date()} to {w.InvoiceDate.max().date()}')

w.to_csv('online_retail_clean.csv', index=False)
print('\nwrote online_retail_clean.csv')
