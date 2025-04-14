import os
import time
import logging
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
from google.oauth2 import service_account
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import RunReportRequest, Metric, DateRange

# === Load Environment Variables ===
load_dotenv()
SERVICE_ACCOUNT_FILE = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
SCOPES = ["https://www.googleapis.com/auth/analytics.readonly"]

# === Logging Config ===
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(
    filename=os.path.join(LOG_DIR, "realtime_active_users.log"),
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

# === Core Function ===
def fetch_realtime_active_users(property_id: str, brand: str) -> dict:
    request = RunReportRequest(
        property=f"properties/{property_id}",
        metrics=[Metric(name="activeUsers")],
        date_ranges=[DateRange(start_date="today", end_date="today")]
    )
    response = client.run_report(request)

    if response.rows:
        return {
            "brand": brand,
            "active_users": int(response.rows[0].metric_values[0].value),
            "fetched_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    else:
        return {
            "brand": brand,
            "active_users": 0,
            "fetched_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

# === Orchestration ===
def run_realtime_active_users():
    print("\n⚡ Extracting Realtime Active Users...\n")
    all_rows = []

    for brand, property_id in PROPERTIES.items():
        try:
            print(f"🔍 Checking active users for {brand}...")
            result = fetch_realtime_active_users(property_id, brand)
            all_rows.append(result)
            print(f"✅ {brand}: {result['active_users']} active")
        except Exception as e:
            print(f"❌ Error for {brand}: {e}")
            logger.error(f"❌ Error for {brand}: {e}")
        time.sleep(1)

    if all_rows:
        df = pd.DataFrame(all_rows)
        os.makedirs("output", exist_ok=True)
        output_path = "output/realtime_active_users.csv"
        df.to_csv(output_path, index=False)
        print(f"\n📁 Saved to: {output_path}")
    else:
        print("❗ No active user data fetched.")

if __name__ == "__main__":
    run_realtime_active_users()
