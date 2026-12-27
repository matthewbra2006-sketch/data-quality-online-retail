"""Charts for the UCI Online Retail data-quality report.
Input : Online Retail.xlsx (UCI ML Repository, dataset 352)
Output: chart_missing_values.png, chart_quantity_price_iqr.png
"""
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

plt.rcParams.update({'font.size':11.5,'axes.edgecolor':'black','axes.linewidth':0.9,
                     'xtick.color':'black','ytick.color':'black','figure.dpi':200})
df = pd.read_excel('Online Retail.xlsx')
n = len(df)

# ---------- Figure 1: missing values per column ----------
miss = df.isna().sum().sort_values()
fig, ax = plt.subplots(figsize=(8.2,4.6))
vals = [int(miss[c]) for c in miss.index]
ax.barh(range(len(vals)), vals, color=['#111111' if v else '#cfcfcf' for v in vals],
        edgecolor='black', linewidth=0.4)
ax.set_yticks(range(len(vals))); ax.set_yticklabels(list(miss.index), fontsize=11)
ax.set_xlabel('Number of missing values (rows)', fontsize=11.5)
ax.set_title('Missing values per column\nUCI Online Retail dataset, 541,909 rows', fontsize=12.5, loc='left')
ax.set_xlim(0, 178000)
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, p: f"{int(x):,}"))
for i, (c, v) in enumerate(zip(miss.index, vals)):
    ax.text(v + 2800, i, f"{v:,}  ({v/n*100:.2f}% of rows)" if v else "none", va='center', fontsize=10.5)
ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
ax.grid(axis='x', color='#dddddd', linewidth=0.6); ax.set_axisbelow(True)
fig.text(0.01, 0.01, 'Source: UCI Machine Learning Repository, Online Retail dataset (541,909 rows, 01 Dec 2010 - 09 Dec 2011).',
         fontsize=8, color='#333333')
fig.tight_layout(rect=[0, 0.035, 1, 1]); fig.savefig('chart_missing_values.png', facecolor='white'); plt.close(fig)

# ---------- Figure 2: distributions with IQR fences ----------
q, p = df.Quantity, df.UnitPrice
def fences(s):
    q1, q3 = s.quantile(.25), s.quantile(.75); i = q3 - q1
    return q1, q3, i, q1 - 1.5*i, q3 + 1.5*i
fig, axes = plt.subplots(2, 1, figsize=(8.2, 8.6))
specs = [dict(s=q, xlim=(-50, 50), bins=np.arange(-50, 51, 1),
              title='(a) Quantity per line item', xlabel='Quantity (units per line)'),
         dict(s=p, xlim=(0, 10), bins=np.arange(0, 10.2, 0.2),
              title='(b) UnitPrice per line item', xlabel='UnitPrice (GBP per unit)')]
for ax, sp in zip(axes, specs):
    s, lo, hi = sp['s'], *sp['xlim']
    q1, q3, iqr, flo, fhi = fences(s)
    ax.hist(s.clip(lo, hi), bins=sp['bins'], color='#4d4d4d', edgecolor='none')
    ax.set_yscale('log'); ax.set_ylim(0.9, 2e6)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, pp: f"{int(v):,}" if v >= 1 else ''))
    ax.tick_params(labelsize=10.5)
    ax.set_title(sp['title'], fontsize=11.5, loc='left')
    ax.set_xlabel(sp['xlabel'], fontsize=11); ax.set_ylabel('Rows (log scale)', fontsize=11)
    ax.set_xlim(lo, hi)
    ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
    ax.grid(axis='y', color='#e2e2e2', linewidth=0.6); ax.set_axisbelow(True)
    for f in (flo, fhi):
        if lo <= f <= hi:
            ax.axvline(f, color='black', linestyle=(0, (4, 3)), linewidth=1.6)
    below, above = int((s < flo).sum()), int((s > fhi).sum()); outside = below + above
    ax.annotate(f"Q1 = {q1:g}    Q3 = {q3:g}    IQR = {iqr:g}    fences (dashed): {flo:g} and {fhi:g}\n"
                f"outside fences: {outside:,} rows ({outside/n*100:.2f}%)      "
                f"axis shows {lo:g} to {hi:g}: {int((s < lo).sum()):,} rows below, {int((s > hi).sum()):,} above",
                xy=(0.5, -0.27), xycoords='axes fraction', ha='center', va='top', fontsize=9.5, color='#222222')
fig.suptitle('Quantity and UnitPrice distributions, with 1.5 x IQR fences', fontsize=12.5, x=0.055, ha='left', y=0.995)
fig.text(0.01, 0.004, 'Source: UCI Machine Learning Repository, Online Retail dataset, 541,909 rows, raw data.',
         fontsize=8, color='#333333')
fig.tight_layout(rect=[0, 0.025, 1, 0.975]); fig.savefig('chart_quantity_price_iqr.png', facecolor='white'); plt.close(fig)
print('charts written')
