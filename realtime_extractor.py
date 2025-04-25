import os
import time
import logging
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv
import tempfile
import time

from google.oauth2 import service_account
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    RunReportRequest, DateRange, Dimension, Metric, Filter, FilterExpression
)

# === Environment ===
load_dotenv()
SERVICE_ACCOUNT_FILE = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
SCOPES = ["https://www.googleapis.com/auth/analytics.readonly"]

# === Google Analytics Client ===
credentials = service_account.Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE, scopes=SCOPES
)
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

TRACKED_EVENTS = [
    "login", "login_submit", "login_error",
    "registration", "registration_submit", "registration_error",
    "deposit_initiated", "deposit_success", "deposit_failed",
    "casino_bet_placed", "sb_bet_placed"
]

def fetch_realtime_event_data(property_id: str, brand: str) -> pd.DataFrame:
    now = datetime.now()
    request = RunReportRequest(
        property=f"properties/{property_id}",
        dimensions=[Dimension(name="eventName"), Dimension(name="dateHourMinute")],
        metrics=[
            Metric(name="eventCount"),
            Metric(name="totalUsers"),
            Metric(name="activeUsers")
        ],
        date_ranges=[DateRange(start_date="today", end_date="today")],
        dimension_filter=FilterExpression(
            filter=Filter(field_name="eventName", in_list_filter={"values": TRACKED_EVENTS})
        )
    )

    response = client.run_report(request)
    rows = []
    for row in response.rows:
        dt = datetime.strptime(row.dimension_values[1].value, "%Y%m%d%H%M")
        rows.append({
            "datetime": dt,
            "brand": brand,
            "event_name": row.dimension_values[0].value,
            "event_count": int(row.metric_values[0].value),
            "total_users": int(row.metric_values[1].value),
            "active_users": int(row.metric_values[2].value),
        })

    return pd.DataFrame(rows)

def run_all_brands():
    logger = logging.getLogger()
    all_data = []
    empty_brands = []
    failed_brands = []

    print("\n🚀 Starting GA4 Real-Time Event Extraction...\n")
    logger.info("🚀 Starting real-time event extraction for all brands")

    for brand, prop_id in PROPERTIES.items():
        print(f"🔍 Fetching data for {brand}...")
        logger.info(f"🔍 Fetching data for {brand} (property_id={prop_id})")
        try:
            df = fetch_realtime_event_data(prop_id, brand)
            if df.empty:
                print(f"⚠️ {brand}: 0 rows in the last 30 minutes.")
                logger.warning(f"⚠️ {brand}: 0 rows in the last 30 minutes.")
                empty_brands.append(brand)
            else:
                print(f"✅ {brand}: {len(df)} rows collected.")
                logger.info(f"✅ {brand}: {len(df)} rows collected.")
                all_data.append(df)
        except Exception as e:
            print(f"❌ Error fetching data for {brand}: {e}")
            logger.error(f"❌ Error fetching data for {brand}: {e}", exc_info=True)
            failed_brands.append(brand)

        time.sleep(1)

    if failed_brands:
        logger.error(f"❌ Failed brands: {', '.join(failed_brands)}")
    if empty_brands:
        logger.warning(f"⚠️ Brands with 0 rows: {', '.join(empty_brands)}")

    if all_data:
        combined_df = pd.concat(all_data, ignore_index=True)

        try:
            output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
            os.makedirs(output_dir, exist_ok=True)
        except OSError:
            print("⚠️ Could not write to 'output/' directory, using /tmp instead.")
            output_dir = tempfile.gettempdir()

        output_path = os.path.join(output_dir, "realtime_30min_all_brands_long.csv")
        combined_df.to_csv(output_path, index=False)

        # Force file to flush and wait a bit before returning
        with open(output_path, 'rb') as f:
            os.fsync(f.fileno())

        time.sleep(1.5)  # short delay to ensure file system sees it

        print(f"\n📦 Final file saved: {output_path} ({len(combined_df)} rows total)")
        logger.info(f"📦 Final file saved: {output_path} ({len(combined_df)} rows total)")
    else:
        print("❗ No data was collected from any brand.")
        logger.warning("❗ No data collected from any brand.")

def run_extraction():
    run_all_brands()

if __name__ == "__main__":
    run_extraction()
