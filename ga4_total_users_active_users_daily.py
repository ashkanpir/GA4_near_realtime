import os
import pandas as pd
from google.oauth2 import service_account
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import RunReportRequest, DateRange, Metric, Dimension
from dotenv import load_dotenv
from datetime import datetime, timedelta

# === Load .env Variables ===
load_dotenv()
SERVICE_ACCOUNT_FILE = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
SCOPES = ["https://www.googleapis.com/auth/analytics.readonly"]

# === Brand-to-Property Mapping ===
BRANDS = {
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

# === Initialize GA4 Client ===
credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
client = BetaAnalyticsDataClient(credentials=credentials)

# === Date Range: Last 30 Days ===
end_date = datetime.today().strftime('%Y-%m-%d')
start_date = (datetime.today() - timedelta(days=30)).strftime('%Y-%m-%d')

# === Main Extraction Function ===
def extract_daily_users_metrics():
    all_data = []

    for brand, property_id in BRANDS.items():
        print(f"🔍 {brand}: fetching from {start_date} to {end_date}")
        try:
            request = RunReportRequest(
                property=f"properties/{property_id}",
                dimensions=[Dimension(name="date")],
                metrics=[
                    Metric(name="totalUsers"),
                    Metric(name="activeUsers")
                ],
                date_ranges=[DateRange(start_date=start_date, end_date=end_date)],
            )

            response = client.run_report(request)

            for row in response.rows:
                all_data.append({
                    "brand": brand,
                    "date": datetime.strptime(row.dimension_values[0].value, "%Y%m%d").strftime("%Y-%m-%d"),
                    "total_users": int(row.metric_values[0].value),
                    "active_users": int(row.metric_values[1].value)
                })

            print(f"✅ {brand}: {len(response.rows)} rows retrieved.")

        except Exception as e:
            print(f"❌ Error fetching data for {brand}: {e}")

    return pd.DataFrame(all_data)

# === Run & Save to File ===
if __name__ == "__main__":
    df = extract_daily_users_metrics()
    output_path = "/Users/ashkanpirme.com/Downloads/ga4_total_and_active_users_daily.csv"
    df.to_csv(output_path, index=False)
    print(f"\n📁 Saved daily user metrics to:\n{output_path}")
