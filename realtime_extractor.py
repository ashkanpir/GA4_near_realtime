import os
import time
import logging
import pandas as pd
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from google.oauth2 import service_account
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    RunReportRequest, DateRange, Dimension, Metric, Filter, FilterExpression
)

# === Load .env ===
load_dotenv()
SERVICE_ACCOUNT_FILE = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
SCOPES = ["https://www.googleapis.com/auth/analytics.readonly"]

# === Logging Config ===
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(
    filename=os.path.join(LOG_DIR, "realtime_event_extraction.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger()

# === GA4 Setup ===
credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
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

# === Events to Track ===
TRACKED_EVENTS = [
    "login", "login_submit", "login_error",
    "registration", "registration_submit", "registration_error",
    "deposit_initiated", "deposit_success", "deposit_failed",
    "casino_bet_placed", "sb_bet_placed"
]

# === Core Function ===
def fetch_realtime_event_data(property_id: str, brand: str) -> pd.DataFrame:
    now = datetime.now()  # Returns naive datetime in your local time
    thirty_min_ago = now - timedelta(minutes=30)

    request = RunReportRequest(
        property=f"properties/{property_id}",
        dimensions=[Dimension(name="eventName"), Dimension(name="dateHourMinute")],
        metrics=[Metric(name="eventCount"), Metric(name="totalUsers"), Metric(name="activeUsers")],
        date_ranges=[DateRange(start_date="today", end_date="today")],
        dimension_filter=FilterExpression(
            filter=Filter(field_name="eventName", in_list_filter={"values": TRACKED_EVENTS})
        )
    )

    response = client.run_report(request)

    rows = []
    for row in response.rows:
        event = row.dimension_values[0].value
        dt_str = row.dimension_values[1].value
        dt = datetime.strptime(dt_str, "%Y%m%d%H%M")

        rows.append({
            "datetime": dt,
            "brand": brand,
            "event_name": event,
            "event_count": int(row.metric_values[0].value),
            "total_users": int(row.metric_values[1].value),
            "active_users": int(row.metric_values[2].value)
        })

    return pd.DataFrame(rows)

# === Orchestration Function ===
def run_all_brands():
    all_data = []
    print("\n🚀 Starting GA4 Real-Time Event Extraction...\n")
    logger.info("🚀 Starting real-time event extraction for all brands")

    for brand, prop_id in PROPERTIES.items():
        print(f"🔍 Fetching data for {brand}...")
        logger.info(f"🔍 Fetching data for {brand} (property_id={prop_id})")

        try:
            df = fetch_realtime_event_data(prop_id, brand)

            if not df.empty:
                print(f"✅ {brand}: {len(df)} rows collected.")
                logger.info(f"✅ {brand}: {len(df)} rows collected.")
                all_data.append(df)
            else:
                print(f"⚠️ {brand}: No data in the last 30 minutes.")
                logger.info(f"⚠️ {brand}: No data in the last 30 minutes.")

        except Exception as e:
            print(f"❌ Error fetching data for {brand}: {e}")
            logger.error(f"❌ Error fetching data for {brand}: {e}")

        time.sleep(1)  # light delay between calls

    if all_data:
        combined_df = pd.concat(all_data, ignore_index=True)
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, "realtime_30min_all_brands_long.csv")
        combined_df.to_csv(output_path, index=False)
        print(f"\n📦 Final file saved: {output_path} ({len(combined_df)} rows total)")
        logger.info(f"📦 Final file saved: {output_path} ({len(combined_df)} rows total)")
    else:
        print("\n❗ No data was collected from any brand.")
        logger.warning("❗ No data collected from any brand.")

# === Entry Point ===
if __name__ == "__main__":
    run_all_brands()
