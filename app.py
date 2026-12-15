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

# Reset
def reset_filters():
    st.session_state["platform"] = "All"
    st.session_state["app"] = "All"

platform = st.sidebar.selectbox("Platform", ["All", "Desktop", "Mobile"], key="platform")
app = st.sidebar.selectbox("App", ["All"] + sorted(df["app_name"].unique()), key="app")
st.sidebar.button("Reset filters", on_click=reset_filters)

#platform = st.sidebar.selectbox("Platform", ["All", "Desktop", "Mobile"])
#app = st.sidebar.selectbox("App", ["All"] + sorted(df["app_name"].unique()))

if platform != "All":
    df = df[df["platform"] == platform]
if app != "All":
    df = df[df["app_name"] == app]

st.title("App Support Tickets Dashboard")
col1, col2, col3 = st.columns(3)
col1.metric("Tickets", f"{len(df):,}")
col2.metric("Avg days to resolve", f"{df['resolution_days'].mean():.1f}")
col3.metric("Avg rating (1-5)", f"{df['rating'].mean():.2f}")

def show(fig):
    st.pyplot(fig)
    plt.close(fig)


# Chart 1: tickets by issue type
def issue_chart():

    ax = df["issue_type"].value_counts().sort_values().plot.barh(figsize=(12, 5),color="#A7C7E7")
    ax.bar_label(ax.containers[0], padding=3)

    plt.title("Tickets by issue type")
    plt.xlabel("Tickets")
    plt.ylabel("Issue type")
    st.pyplot(ax.figure)
    plt.close(ax.figure)

# Chart 2: issues by platform (%)
def platform_chart():

    platform_issue = pd.crosstab(df["issue_type"],df["platform"],normalize="columns") * 100

    ax = platform_issue.plot.barh(figsize=(12, 5),color=["#A7C7E7", "#BDBDBD"])

    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f%%", padding=3)

    plt.title("Issues by platform (%)")
    plt.xlabel("Platform tickets (%)")
    plt.ylabel("Issue type")
    st.pyplot(ax.figure)
    plt.close(ax.figure)


# Chart 3: average days to resolve by priority
def days_chart():

    df["resolution_days"] = (df["resolved"] - df["created"]).dt.days
    priority_order = ["Critical", "High", "Medium", "Low"]

    days = df.groupby("priority")["resolution_days"].mean()
    days = days.reindex(priority_order)

    print(days.round(2))

    ax = days.plot.bar(figsize=(12, 5), color=["#A7C7E7", "#BDBDBD"])
    ax.bar_label(ax.containers[0], fmt="%.2f", padding=3)
    
    plt.title("Average days to resolve by priority")
    plt.xlabel("Priority")
    plt.ylabel("Average resolution days")
    st.pyplot(ax.figure)
    plt.close(ax.figure)


# Chart 4: correlation
def correlation_chart():

    number_columns = ["failed_logins", "response_days", "resolution_days", "rating"]
    corr = df[number_columns].corr()
    colours = sns.diverging_palette(230, 30, s=90, l=70, center="light", as_cmap=True)
    
    ax = sns.heatmap(corr,annot=True,fmt=".2f",cmap=colours,vmin=-1,vmax=1)
    
    plt.title("Correlation by user rating")
    st.pyplot(ax.figure)
    plt.close(ax.figure)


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
