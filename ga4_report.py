from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    RunReportRequest, RunRealtimeReportRequest,
    Dimension, Metric, DateRange,
)
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
import json, os

PROPERTY_ID = "541262514"

def get_client():
    token_json = os.environ.get("GA4_TOKEN")
    creds = Credentials.from_authorized_user_info(json.loads(token_json))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    return BetaAnalyticsDataClient(credentials=creds)

def get_realtime_users(client):
    request = RunRealtimeReportRequest(
        property=f"properties/{PROPERTY_ID}",
        metrics=[Metric(name="activeUsers")],
    )
    response = client.run_realtime_report(request)
    return int(response.rows[0].metric_values[0].value) if response.rows else 0

def get_daily_stats(client):
    request = RunReportRequest(
        property=f"properties/{PROPERTY_ID}",
        date_ranges=[DateRange(start_date="today", end_date="today")],
        metrics=[Metric(name="sessions"), Metric(name="activeUsers"), Metric(name="screenPageViews")],
    )
    response = client.run_report(request)
    if response.rows:
        row = response.rows[0]
        return {"sessions": row.metric_values[0].value, "users": row.metric_values[1].value, "pageviews": row.metric_values[2].value}
    return {"sessions": 0, "users": 0, "pageviews": 0}

def get_weekly_stats(client):
    request = RunReportRequest(
        property=f"properties/{PROPERTY_ID}",
        date_ranges=[DateRange(start_date="7daysAgo", end_date="today")],
        metrics=[Metric(name="sessions"), Metric(name="activeUsers")],
    )
    response = client.run_report(request)
    if response.rows:
        row = response.rows[0]
        return {"sessions": row.metric_values[0].value, "users": row.metric_values[1].value}
    return {"sessions": 0, "users": 0}

def get_top_countries(client):
    request = RunReportRequest(
        property=f"properties/{PROPERTY_ID}",
        date_ranges=[DateRange(start_date="7daysAgo", end_date="today")],
        dimensions=[Dimension(name="country")],
        metrics=[Metric(name="activeUsers")],
    )
    response = client.run_report(request)
    return [{"country": row.dimension_values[0].value, "users": row.metric_values[0].value} for row in response.rows[:5]]

def get_all_time_users(client):
    request = RunReportRequest(
        property=f"properties/{PROPERTY_ID}",
        date_ranges=[DateRange(start_date="2020-01-01", end_date="today")],
        metrics=[Metric(name="activeUsers")],
    )
    response = client.run_report(request)
    return response.rows[0].metric_values[0].value if response.rows else 0

def generate_report():
    client    = get_client()
    realtime  = get_realtime_users(client)
    today     = get_daily_stats(client)
    weekly    = get_weekly_stats(client)
    countries = get_top_countries(client)
    all_time  = get_all_time_users(client)

    flags = {"Malaysia": "🇲🇾", "United States": "🇺🇸", "Indonesia": "🇮🇩",
             "United Kingdom": "🇬🇧", "Singapore": "🇸🇬", "India": "🇮🇳",
             "Australia": "🇦🇺", "Germany": "🇩🇪", "France": "🇫🇷", "Brazil": "🇧🇷"}
    country_lines = ""
    for c in countries:
        flag = flags.get(c["country"], "🌍")
        country_lines += f"  {flag} {c['country']}: {c['users']} users\n"

    return f"""⚽ *WorldCup2026 Website Report*
━━━━━━━━━━━━━━━━━━━━
🟢 *Live right now:* {realtime} user(s)

📅 *Today:*
  • Sessions: {today['sessions']}
  • Unique users: {today['users']}
  • Page views: {today['pageviews']}

📊 *Last 7 days:*
  • Sessions: {weekly['sessions']}
  • Unique users: {weekly['users']}

🌍 *Top Countries (7 days):*
{country_lines}
👥 *All-time visitors:* {all_time}
━━━━━━━━━━━━━━━━━━━━
🔗 worldcup2026-x6bv.onrender.com""".strip()
