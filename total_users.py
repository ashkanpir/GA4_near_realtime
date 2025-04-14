import os
import pandas as pd
from google.oauth2 import service_account
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import RunReportRequest, DateRange, Metric
from dotenv import load_dotenv
from datetime import datetime, timedelta

# === Load Environment Variables ===
load_dotenv()
SERVICE_ACCOUNT_FILE = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
SCOPES = ["https://www.googleapis.com/auth/analytics.readonly"]

# === Brand → GA4 Property Mapping ===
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

# === Client Setup ===
credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
client = BetaAnalyticsDataClient(credentials=credentials)

# === Generate Monthly Ranges from Nov 2023 to last full month ===
def get_monthly_ranges(start="2023-11-01"):
    start_date = datetime.strptime(start, "%Y-%m-%d")
    today = datetime.now()
    last_month = (today.replace(day=1) - timedelta(days=1)).replace(day=1)

    ranges = []
    current = start_date
    while current <= last_month:
        end_of_month = (current.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        ranges.append((current.strftime("%Y-%m-%d"), end_of_month.strftime("%Y-%m-%d"), current.strftime("%Y-%m")))
        current = (end_of_month + timedelta(days=1)).replace(day=1)

    return ranges

# === Run Monthly Extraction ===
def extract_total_users_monthly():
    monthly_data = []

    for brand, property_id in BRANDS.items():
        print(f"🔍 Fetching monthly data for: {brand}")
        for start_date, end_date, year_month in get_monthly_ranges():
            try:
                request = RunReportRequest(
                    property=f"properties/{property_id}",
                    metrics=[Metric(name="totalUsers")],
                    date_ranges=[DateRange(start_date=start_date, end_date=end_date)],
                )
                response = client.run_report(request)
                total_users = int(response.rows[0].metric_values[0].value) if response.rows else 0

                monthly_data.append({
                    "brand": brand,
                    "year_month": year_month,
                    "total_users": total_users
                })
                print(f"✅ {brand} | {year_month}: {total_users}")
            except Exception as e:
                print(f"❌ Error for {brand} | {year_month}: {e}")
                monthly_data.append({
                    "brand": brand,
                    "year_month": year_month,
                    "total_users": None
                })

    return pd.DataFrame(monthly_data)

# === Run & Save ===
if __name__ == "__main__":
    df = extract_total_users_monthly()
    output_path = "/Users/ashkanpirme.com/Downloads/ga4_total_users_monthly.csv"
    df.to_csv(output_path, index=False)
    print(f"\n📁 Saved total users monthly report to:\n{output_path}")
