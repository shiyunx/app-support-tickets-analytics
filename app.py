import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

st.set_page_config(page_title="App Support Tickets", layout="wide")

date_columns = ["last_login", "created", "first_response", "resolved"]
df = pd.read_csv("data/app_support_tickets_cleaned.csv", parse_dates=date_columns)

# Days taken for the first response and to resolve each ticket
df["response_days"] = (df["first_response"] - df["created"]).dt.days
df["resolution_days"] = (df["resolved"] - df["created"]).dt.days


def reset_filters():
    st.session_state["platform"] = "All"
    st.session_state["app"] = "All"

platform = st.sidebar.selectbox("Platform", ["All", "Desktop", "Mobile"], key="platform")
app = st.sidebar.selectbox("App", ["All"] + sorted(df["app_name"].unique()), key="app")
st.sidebar.button("Reset filters", on_click=reset_filters)

if platform != "All":
    df = df[df["platform"] == platform]
if app != "All":
    df = df[df["app_name"] == app]

st.title("App Support Tickets Dashboard")
col1, col2, col3 = st.columns(3)
col1.metric("Tickets", f"{len(df):,}")
col2.metric("Avg days to resolve", f"{df['resolution_days'].mean():.1f}")
col3.metric("Avg rating (1-5)", f"{df['rating'].mean():.2f}")

chart_size = (13, 6)


def show(fig):
    st.pyplot(fig)
    plt.close(fig)


# Chart 1: tickets by issue type
def issue_chart():
    fig, ax = plt.subplots(figsize=CHART_SIZE)
    df["issue_type"].value_counts().sort_values().plot.barh(ax=ax, color="#A7C7E7")
    ax.bar_label(ax.containers[0], padding=3)
    ax.margins(x=0.15)
    ax.set_title("Tickets by issue type")
    ax.set_xlabel("Tickets")
    ax.set_ylabel("Issue type")
    show(fig)


# Chart 2: issues by platform (%)
def platform_chart():
    platform_issue = pd.crosstab(df["issue_type"], df["platform"], normalize="columns") * 100
    colours = {"Desktop": "#A7C7E7", "Mobile": "#BDBDBD"}
    fig, ax = plt.subplots(figsize=chart_size)
    platform_issue.plot.barh(ax=ax, color=[colours[name] for name in platform_issue.columns])
    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f%%", padding=3, fontsize=8)
    ax.margins(x=0.15)
    ax.set_title("Issues by platform (%)")
    ax.set_xlabel("Platform tickets (%)")
    ax.set_ylabel("Issue type")
    show(fig)


# Chart 3: average days to resolve by priority
def days_chart():
    priority_order = ["Critical", "High", "Medium", "Low"]
    days = df.groupby("priority")["resolution_days"].mean().reindex(priority_order)
    fig, ax = plt.subplots(figsize=chart_size)
    days.plot.bar(ax=ax, color=["#A7C7E7", "#BDBDBD"], rot=0)
    ax.bar_label(ax.containers[0], fmt="%.2f", padding=3)
    ax.margins(y=0.15)
    ax.set_title("Average days to resolve by priority")
    ax.set_xlabel("Priority")
    ax.set_ylabel("Average resolution days")
    show(fig)


# Chart 4: correlation
def correlation_chart():
    number_columns = ["failed_logins", "response_days", "resolution_days", "rating"]
    corr = df[number_columns].corr()
    colours = sns.diverging_palette(230, 30, s=90, l=70, center="light", as_cmap=True)
    fig, ax = plt.subplots(figsize=chart_size)
    sns.heatmap(corr, annot=True, fmt=".2f", cmap=colours, vmin=-1, vmax=1, ax=ax)
    ax.set_title("Correlation by user rating")
    show(fig)


if app == "All":
    # All apps: four charts
    left, right = st.columns(2)
    with left:
        issue_chart()
        days_chart()
    with right:
        platform_chart()
        correlation_chart()
else:
    # One app: one chart
    left, right = st.columns([2, 1])
    with left:
        tab1, tab2, tab3, tab4 = st.tabs(
            ["Issue type", "Platform", "Days to resolve", "Correlation"])
        with tab1:
            issue_chart()
        with tab2:
            platform_chart()
        with tab3:
            days_chart()
        with tab4:
            correlation_chart()