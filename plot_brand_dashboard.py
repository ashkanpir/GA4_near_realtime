import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import os
import matplotlib.dates as mdates
import matplotlib.ticker as ticker
import warnings

warnings.filterwarnings("ignore")

# Load the file
file_path = "/Users/ashkanpirme.com/PycharmProjects/GA4_Realtime_All_Brands/output/realtime_30min_all_brands_long.csv"
df = pd.read_csv(file_path)

# Convert datetime
df["datetime"] = pd.to_datetime(df["datetime"])

# Filter for one brand
brand = "Jetbahis"
df = df[df["brand"] == brand]

# Filter for the last 2 hours only
latest_time = df["datetime"].max()
cutoff_time = latest_time - timedelta(hours=2)
df = df[df["datetime"] >= cutoff_time]

# Pivot to get one column per event
pivot_df = df.pivot_table(index="datetime", columns="event_name", values="event_count", aggfunc="sum").fillna(0)

# Drop events with too little activity
active_event_counts = pivot_df.sum()
meaningful_events = active_event_counts[active_event_counts > 5].index.tolist()
pivot_df = pivot_df[meaningful_events]

# Plot: line charts for only meaningful events (less cluttered)
sns.set(style="whitegrid")
num_plots = len(pivot_df.columns)
fig, axes = plt.subplots(nrows=(num_plots + 3) // 4, ncols=4, figsize=(20, 10))
axes = axes.flatten()

for i, event in enumerate(pivot_df.columns):
    ax = axes[i]
    sns.lineplot(data=pivot_df, x=pivot_df.index, y=event, ax=ax, marker="o")
    ax.set_title(event, fontsize=10)
    ax.set_xlabel("")
    ax.set_ylabel("Count")
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
    ax.tick_params(axis='x', rotation=45)

# Remove empty subplots
for j in range(i + 1, len(axes)):
    fig.delaxes(axes[j])

fig.suptitle(f"🟢 Event Trends for {brand} - Last 2 Hours", fontsize=16)
fig.tight_layout(rect=[0, 0, 1, 0.95])

# Save to local output directory
output_dir = "./output"
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, f"{brand.lower()}_dashboard_last2hrs_cleaned.png")
fig.savefig(output_path)
print(f"✅ Dashboard saved at {output_path}")

