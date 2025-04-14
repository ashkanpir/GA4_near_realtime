import os
import time
import logging
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv
from google.oauth2 import service_account
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    RunReportRequest, DateRange, Dimension, Metric
)

# === Load .env ===
load_dotenv()
SERVICE_ACCOUNT_FILE = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
SCOPES = ["https://www.googleapis.com/auth/analytics.readonly"]

# === Logging Config ===
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(
    filename=os.path.join(LOG_DIR, "daily_active_users.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger()

# === GA4 Setup ===
credentials = service_account.Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE, scopes=SCOPES)
client = BetaAnalyticsDataClient(credentials=credentials)

# === Brands and Properties ===
PROPERTIES = {
    "Jetbahis": "271552729",
    "Betchip": "420555141",
    "Betelli": "374934400",
    "Betroad": "298828340",
    "Bluffbet": "423856871",
    "Davegas": "411328708",
    "Discount Casino": "271547113",
    "Genzobet": "353463445",
    "Hovarda": "298834809",
    "Intobet": "314402899",
    "Milyar": "424995907",
    "Rexbet": "271530837",
    "Slotbon": "448461531",
    "VidaVegas - Brazil": "415075867",
    "VidaVegas - LATAM": "479167499"
}

# === Core Function: Fetch Daily Total and Active Users ===
def fetch_daily_users(property_id: str, brand: str) -> pd.DataFrame:
    start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    end_date = datetime.now().strftime("%Y-%m-%d")

    request = RunReportRequest(
        property=f"properties/{property_id}",
        dimensions=[Dimension(name="date")],
        metrics=[
            Metric(name="totalUsers"),
            Metric(name="activeUsers")
        ],
        date_ranges=[DateRange(start_date=start_date, end_date=end_date)]
    )

    response = client.run_report(request)

    rows = []
    for row in response.rows:
        rows.append({
            "date": row.dimension_values[0].value,
            "brand": brand,
            "total_users": int(row.metric_values[0].value),
            "active_users": int(row.metric_values[1].value)
        })

    return pd.DataFrame(rows)

# === Orchestration ===
def run_daily_user_extraction():
    print("\n📊 Extracting Daily Active & Total Users (Last 30 Days)...\n")
    logger.info("Starting daily active/total user extraction...")

    all_data = []
    for brand, property_id in PROPERTIES.items():
        try:
            print(f"🔍 Fetching for {brand}...")
            df = fetch_daily_users(property_id, brand)
            all_data.append(df)
            print(f"✅ {brand}: {len(df)} rows.")
        except Exception as e:
            logger.error(f"❌ Failed for {brand}: {e}")
            print(f"❌ Failed for {brand}: {e}")
        time.sleep(1)

    if all_data:
        combined_df = pd.concat(all_data, ignore_index=True)
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, "daily_users_by_brand.csv")
        combined_df.to_csv(output_path, index=False)
        print(f"\n📁 Saved: {output_path} ({len(combined_df)} rows)")
    else:
        print("\n❗ No data collected.")

# === Entry Point ===
if __name__ == "__main__":
    run_daily_user_extraction()
