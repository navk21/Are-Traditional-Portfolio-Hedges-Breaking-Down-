import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# 1. DOWNLOAD ASSET DATA
# ============================================================
tickers = ['^GSPC', 'GLD', 'CL=F', 'DX-Y.NYB', '^TNX']
data = yf.download(tickers, start='2006-01-01', end='2026-02-01')['Close']

# Rename columns to readable labels
data.columns = ['Oil', 'DXY', 'Gold', 'S&P 500', '10Y Treasury']

monthly_returns = data.resample('ME').last().pct_change().dropna()
assets = ['Oil', 'DXY', 'Gold', 'S&P 500', '10Y Treasury']

# ============================================================
# 2. FULL PERIOD CORRELATION
# ============================================================
print("\nFull Period Correlation Matrix (2006-2026):")
print(monthly_returns.corr().round(2))

# ============================================================
# 3. PERIOD BY PERIOD CORRELATION
# ============================================================
periods = {
    'Pre-Crisis (2006-2008)': ('2006-01-01', '2008-09-01'),
    'Post-Crisis / QE Era (2009-2019)': ('2009-01-01', '2019-12-31'),
    'COVID & Rate Hike Era (2020-Present)': ('2020-01-01', '2026-02-01')
}

for period, (start, end) in periods.items():
    period_returns = monthly_returns.loc[start:end]
    print(f"\n{period} Correlation Matrix:")
    print(period_returns.corr().round(2))

# ============================================================
# 4. ROLLING 12-MONTH CORRELATION CHART
# ============================================================
rolling_corr_gold_sp = monthly_returns['Gold'].rolling(12).corr(monthly_returns['S&P 500'])
rolling_corr_gold_bonds = monthly_returns['Gold'].rolling(12).corr(monthly_returns['10Y Treasury'])
rolling_corr_sp_bonds = monthly_returns['S&P 500'].rolling(12).corr(monthly_returns['10Y Treasury'])

fig, ax = plt.subplots(figsize=(16, 7))

ax.plot(rolling_corr_gold_sp, label='Gold vs S&P 500', color='gold', linewidth=1.5)
ax.plot(rolling_corr_gold_bonds, label='Gold vs 10Y Treasury', color='blue', linewidth=1.5)
ax.plot(rolling_corr_sp_bonds, label='S&P 500 vs 10Y Treasury', color='red', linewidth=1.5)
ax.axhline(y=0, color='black', linestyle='--', linewidth=0.8)

ax.set_title('Rolling 12-Month Correlations: Are Traditional Hedges Breaking Down?',
             fontsize=14, fontweight='bold')
ax.set_xlabel('Date')
ax.set_ylabel('Correlation')
ax.legend(loc='lower left', fontsize=10)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('rolling_correlations.png', dpi=150)
plt.show()
print("Chart saved")

import matplotlib.pyplot as plt

def save_table(df, title, filename):
    fig, ax = plt.subplots(figsize=(8, 3))
    ax.axis('off')
    table = ax.table(
        cellText=df.round(2).values,
        rowLabels=df.index,
        colLabels=df.columns,
        cellLoc='center',
        loc='center'
    )
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1.2, 1.5)
    ax.set_title(title, fontsize=13, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    plt.close()

save_table(monthly_returns.corr(), 'Full Period Correlations (2006-2026)', 'corr_full.png')

for period, (start, end) in periods.items():
    period_returns = monthly_returns.loc[start:end]
    filename = 'corr_' + period[:4].strip() + '.png'
    save_table(period_returns.corr(), period, filename)