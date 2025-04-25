
# Realtime GA4 Pipeline – Technical Report

## 1. Overview

This project implements a **fully automated real-time data extraction and publishing pipeline** for GA4 data across multiple brands. It fetches event data every 5 minutes, processes and publishes it as a `.hyper` file to Tableau Cloud.

---

## 2. Key Components
### 🔧 Scripts and Logic

#### `realtime_extractor.py`
- **Purpose**: Extracts event data (e.g., login, registration, deposit events) from GA4 for 15 brands.
- **Tools**: GA4 Data API, Google service account credentials.
- **Output**: `output/realtime_30min_all_brands_long.csv`

#### `publish_workbook.py`
- **Purpose**: Converts CSV to `.hyper`, publishes it to Tableau Cloud.
- **Tools**: Tableau Hyper API, Tableau Server Client (TSC).
- **Data Source**: `GA4_Realtime_30min`

#### `main.py`
- **Purpose**: Orchestrator script, with logging and error handling.
- **Logging**: Writes to `logs/realtime.log` and `logs/stderr.log`

---

## 3. Automation with `launchd`

### Mac Launch Agent (plist)

#### Realtime (every 5 minutes)
- **Label**: `com.neatplay.realtime`
- **Working Directory**: `/Users/ashkanpirme.com/PycharmProjects/GA4_Realtime_All_Brands`
- **Run script**: `main.py`
- **Standard logs**:
  - `stdout.log`
  - `stderr.log`

#### Daily (10:00 AM)
- **Label**: `com.neatplay.ga4daily`
- **Run script**: `run_daily.sh` inside GA4_All_Brands
- **Confirmed Working**: Logs and Tableau show update occurred at 10:00.

---

## 4. Deployment Thoughts

### Current
- Runs on Ashkan’s MacBook
- Local Python + `launchd` based automation

### Future Options
1. **GCP VM**: Stable, cloud-based, remote accessible
2. **Dedicated Laptop**: Simpler deployment, more physical control
3. **Containers / Kubernetes**:
   - Dockerize all scripts
   - Use GKE or VM-based crontab for scheduling
   - Needs proper mount points for logs/output

---

## 5. Dashboard & Smart TV Display

### Problem
- Publishing `.hyper` alone doesn’t refresh Tableau **tabs/views**
- Refresh requires manual browser interaction or scheduling

### Potential Solution
- **Tab Switcher**: Browser extension or script that switches tabs every X seconds
- **Auto Refresher**: Tableau JavaScript API or browser plugin
- **Device**: Android-based Smart TVs, likely Chrome-based apps

---

## 6. Next Steps

1. 🧪 Confirm **realtime launchd** continues to run reliably
2. 🔍 Review `ga4daily` logs after multiple days
3. 🧰 Plan for **GCP deployment** or **containerization**
4. 📺 Set up **auto-refresh strategy** for Smart TV dashboards
5. 📦 Finalize `.env` + config files to ease relocation/deployment

---

Prepared by: **Ashkan Pirasteh Far + GPT4**
Date: **2025-04-25**
