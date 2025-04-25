
# Real-Time GA4 to Tableau Automation System

**Prepared by**: Product Optimization Team  
**Date**: April 25, 2025

---

## ✨ Executive Summary

We have successfully implemented two automated pipelines to extract Google Analytics 4 (GA4) data, transform it, and publish it to Tableau Cloud for real-time and daily monitoring. This system is currently running on a local macOS workstation but is designed for flexible deployment.

---

## 📅 System Overview

### Pipelines

#### **Real-Time Pipeline** (`com.neatplay.realtime`)
- **Frequency**: Every 5 minutes
- **Function**: Extracts live GA4 event data
- **Output**: Publishes to Tableau Cloud as `.hyper`

#### **Daily Pipeline** (`com.neatplay.ga4daily`)
- **Frequency**: Once daily at 10:00 AM
- **Function**: Extracts detailed event data from the previous day
- **Output**: Publishes `.hyper` and optionally refreshes the Tableau workbook

---

## 🔧 Technical Components

### 1. **Realtime Extractor** (`realtime_extractor.py`)
- Uses GA4 Data API
- Extracts `eventCount`, `totalUsers`, and `activeUsers`
- Writes `realtime_30min_all_brands_long.csv`
- Handles multiple brands & tracked events
- Includes robust logging and retry mechanisms

### 2. **Publisher** (`publish_workbook.py`)
- Converts CSV to `.hyper` using `tableauhyperapi`
- Publishes to Tableau Cloud using `tableauserverclient`
- Uses `.env` for token-based authentication
- Publishes **datasource only** (not full workbook)

### 3. **Main Entrypoint** (`main.py`)
- Sets up logs (`logs/` or `/tmp` fallback)
- Calls extractor and publisher sequentially
- Logs results to file and console

### 4. **LaunchAgent** (`.plist`)
- Automates execution of scripts
- **Real-Time** uses `StartInterval = 300`
- **Daily** uses `StartCalendarInterval` at 10:00
- **WorkingDirectory** specified to prevent path errors

---

## 🚀 Achievements

✅ Fully automated extraction & publishing pipeline  
✅ Smart `.plist` configuration to manage launch intervals  
✅ Log files written and rotated cleanly  
✅ Real-time dashboards auto-update upon `.hyper` publication  
✅ Proven working deployment on macOS using native tools

---

## ⚡ Observations & Challenges

### **Log Visibility**
- Real-time: logs visible in terminal and file
- Daily: logs only visible in file (likely due to missing `WorkingDirectory`)

### **Tableau Dashboard Refresh**
- `.hyper` publication **does not** auto-refresh browser view
- Manual browser refresh or JavaScript API workaround is needed

---

## 🌐 Deployment Options

### **1. GCP Virtual Machine (Preferred)**
**Pros**:
- Always-on, centrally managed
- Use crontab/systemd or Cloud Scheduler
- Push logs to Cloud Logging

### **2. Dedicated Laptop**
**Pros**: Simple, replicable  
**Cons**: Physical failure, reboot/sleep issues, manual overhead

### **3. Kubernetes (Future Option)**
- Dockerize the pipeline
- Store `.env` as a secret
- Deploy to GKE or Cloud Run
- Scheduler + retry logic

---

## 📈 Smart TV Dashboard Display

### **Limitations**
- `.hyper` publishing doesn't auto-refresh Tableau browser tab
- Tabs need manual switching and refreshing

### **Solutions**
- Use **Fully Kiosk Browser** (Android TV)
- Rotate tabs via **Tableau JavaScript API**
- Trigger tab refresh on `.hyper` update

---

## ✏️ Recommended Next Steps

| Task | Priority | Benefit |
|------|----------|---------|
| Containerize the pipeline | 🔷 High | Enables cloud migration |
| Deploy to GCP or GKE | 🔶 Medium | Scalability & reliability |
| Setup centralized logging | 🔶 Medium | Easier debugging |
| JavaScript tab refresher | 🔷 High | Solves Smart TV update issue |
| Archive `.csv` / `.hyper` to GCS | 🔶 Medium | Backup and audit trail |

---

## 📓 Appendix

### **Environment Variables (`.env`)**
- `TABLEAU_SITE`, `TABLEAU_SERVER`
- `TABLEAU_TOKEN_NAME`, `TABLEAU_TOKEN_SECRET`
- `TABLEAU_DATASOURCE`, `TABLEAU_PROJECT`
- `GOOGLE_APPLICATION_CREDENTIALS`

### **Brands (as of April 2025)**
Jetbahis, Betchip, Betelli, Betroad, Bluffbet, Davegas, Discount Casino, Genzobet, Hovarda, Intobet, Milyar, Rexbet, Slotbon, VidaVegas (BR & LATAM)

---

# ✅ Current Status Summary

### **Real-Time Pipeline**
- Script: Runs every 5 minutes via `com.neatplay.realtime`
- Status: ✔ CSV → HYPER → Tableau Cloud
- Fixes: Working directory added, extractor reverted to stable
- ✅ FileNotFoundError fixed

### **Daily Pipeline**
- Script: Runs daily at 10:00 AM via `com.neatplay.ga4daily`
- Status: ✔ All steps complete including workbook publish
- Curiosity: Terminal log not shown

---

## 🧭 Strategic Planning & Next Steps

### 1. 🐞 Log Visibility Fix
- Add `WorkingDirectory` to daily `.plist`
- Use `RunAtLoad` and test with `launchctl kickstart`

### 2. ☁️ Cloud Migration
- **Preferred**: GCP VM (stable, scalable)
- Backup data to GCS, logs to GCP Logging

### 3. 📦 Containerization
- Dockerize pipeline
- Deploy via Cloud Run or GKE

### 4. 📊 Dashboard Refresh Automation
- Use Tableau JavaScript API or Chrome Kiosk Mode
- Auto-refresh dashboard tabs

### 5. 📁 Logging & Monitoring
- Add centralized viewer
- Push alerts via Slack/email
- Rotate logs and clean up

### 6. ⚙️ Pipeline Enhancements

| Task | Priority | Benefit |
|------|----------|---------|
| Add retry logic to publish | 🔶 Medium | Prevent rare failures |
| Health checks on stale data | 🔶 Medium | Increase reliability |
| Auto-refresh Tableau | 🔷 High | Seamless dashboard |
| Archive historical files | 🔷 High | Compliance and restore |

---

**Prepared for internal planning and infrastructure evaluation**  
**Contact**: Product Optimization Team for further support
