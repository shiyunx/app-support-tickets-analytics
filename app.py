import pandas as pd
import streamlit as st

st.set_page_config(page_title="App Support Tickets", layout="wide")


def load_data():
    date_columns = ["last_login", "created", "first_response", "resolved"]
    df = pd.read_csv("app_support_tickets_cleaned.csv", parse_dates=date_columns)
    # days taken to resolve each ticket
    df["resolution_days"] = (df["resolved"] - df["created"]).dt.days
    return df


def bar_chart(values, title, label):
    """Horizontal bar chart in the same order as the data."""
    st.subheader(title)
    st.bar_chart(values.round(2).rename(label), horizontal=True, sort=False)


df = load_data()


st.sidebar.title("Filters")
platform = st.sidebar.selectbox("Platform", ["All", "Desktop", "Mobile"])
app = st.sidebar.selectbox("App", ["All"] + sorted(df["app_name"].unique()))

if platform != "All":
    df = df[df["platform"] == platform]
if app != "All":
    df = df[df["app_name"] == app]


st.title("App Support Tickets Dashboard")
st.caption("Simulated data for a beginner portfolio project.")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Tickets", f"{len(df):,}")
col2.metric("Resolved", f"{(df['ticket_status'] == 'Resolved').mean():.0%}")
col3.metric("Avg days to resolve", f"{df['resolution_days'].mean():.1f}")
col4.metric("Avg rating (1-5)", f"{df['rating'].mean():.2f}")


tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Support issues", "App performance", "Login", "Response time", "Satisfaction"])

with tab1:
    bar_chart(df["issue_type"].value_counts(), "Tickets by issue type", "Tickets")

with tab2:
    crash = df["issue_type"] == "App Crash"
    version = df["platform"] + " " + df["app_version"]
    bar_chart(crash.groupby(version).mean() * 100,
              "Tickets that are app crashes, by version (%)", "Crashes (%)")

with tab3:
    login = df[df["issue_type"] == "Login Issue"]
    st.metric("Login tickets", f"{len(login):,}")
    bar_chart(login["account_status"].value_counts(),
              "Login tickets by account status", "Tickets")

with tab4:
    answered = df.dropna(subset=["first_response"])
    same_day = answered["first_response"] == answered["created"]
    bar_chart(same_day.groupby(answered["channel"]).mean() * 100,
              "First response on the same day, by channel (%)", "Same day (%)")
    days = df.groupby("priority")["resolution_days"].mean()
    bar_chart(days.reindex(["Critical", "High", "Medium", "Low"]),
              "Average days to resolve, by priority", "Days")

with tab5:
    waiting = pd.cut(df["resolution_days"], bins=[-1, 0, 1, 2, 4, 1000],
                     labels=["Same day", "1 day", "2 days", "3-4 days", "5+ days"])
    rating = df.groupby(waiting, observed=True)["rating"].mean()
    rating.index = rating.index.astype(str)
    bar_chart(rating, "Average rating by days to resolve", "Rating")
    bar_chart(df.groupby("issue_type")["rating"].mean().sort_values(),
              "Average rating by issue type (lowest first)", "Rating")
