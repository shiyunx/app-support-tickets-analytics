import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

st.set_page_config(page_title="App Support Tickets", layout="wide")
st.title("App Support Tickets Dashboard")

def load_data():
    df = pd.read_csv(
        "data/app_support_tickets_cleaned.csv",
        parse_dates=["created", "resolved"],
    )
    # Days taken to resolve each ticket
    df["resolution_days"] = (df["resolved"] - df["created"]).dt.days
    return df

df = load_data()

def reset_filters():
    st.session_state["platform"] = "All"
    st.session_state["app"] = "All"

st.sidebar.header("Filters")
platform = st.sidebar.selectbox("Platform", ["All", "Desktop", "Mobile"], key="platform")
app = st.sidebar.selectbox("App", ["All"] + sorted(df["app_name"].unique()), key="app")
st.sidebar.button("Reset filters", on_click=reset_filters)

data = df.copy()
if platform != "All":
    data = data[data["platform"] == platform]
if app != "All":
    data = data[data["app_name"] == app]

# Numbers for the summary tiles (same as the charts below)
issue_counts = data["issue_type"].value_counts()
days_by_priority = data.groupby("priority")["resolution_days"].mean()
same_day_rating = data.loc[data["resolution_days"] == 0, "rating"].mean()

c1, c2, c3 = st.columns(3)
c1.metric("Tickets", f"{len(data):,}")
c2.metric("Avg days to resolve", f"{data['resolution_days'].mean():.1f}")
c3.metric("Avg rating", f"{same_day_rating:.2f}")

left, right = st.columns(2)

# Chart 1: Tickets by issue type
with left:
    issue_order = data["issue_type"].value_counts().index

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.countplot(data=data, y="issue_type", order=issue_order, color="#A7C7E7", ax=ax)
    ax.bar_label(ax.containers[0], fmt="{:,.0f}", padding=3)
    ax.set_title("Tickets by issue type")
    ax.set_xlabel("Number of tickets")
    ax.set_ylabel("Issue type")
    ax.set_xlim(0, ax.get_xlim()[1] * 1.1)   # space for the labels
    st.pyplot(fig)
    plt.close(fig)

# Chart 2: Issues by platform (%)
with right:
    pct = pd.crosstab(data["issue_type"], data["platform"], normalize="columns") * 100
    pct_long = pct.reset_index().melt(id_vars="issue_type", var_name="platform", value_name="pct")

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=pct_long, y="issue_type", x="pct", hue="platform", order=pct.index,
                palette={"Desktop": "#A7C7E7", "Mobile": "#BDBDBD"}, ax=ax)
    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f%%", padding=3)
    ax.set_title("Issues by platform (%)")
    ax.set_xlabel("Platform tickets (%)")
    ax.set_ylabel("Issue type")
    ax.set_xlim(0, ax.get_xlim()[1] * 1.15)   # space for the labels
    ax.legend(loc="lower right")
    st.pyplot(fig)
    plt.close(fig)

# Chart 3: Average days to resolve by priority
with left:
    priority_order = ["Critical", "High", "Medium", "Low"]
    average_days = data.groupby("priority")["resolution_days"].mean().reindex(priority_order)

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(x=average_days.index, y=average_days.values, color="#A7C7E7", ax=ax)
    ax.bar_label(ax.containers[0], fmt="%.1f")
    ax.set_title("Average days to resolve by priority")
    ax.set_xlabel("Priority")
    ax.set_ylabel("Average resolution days")
    st.pyplot(fig)
    plt.close(fig)

# Chart 4: Average rating by days to resolve
with right:
    bins = [-1, 0, 1, 2, 4, 1000]
    labels = ["Same day", "1 day", "2 days", "3-4 days", "Over 5 days"]
    data["resolve_category"] = pd.cut(data["resolution_days"], bins=bins, labels=labels)
    rating_category = data.groupby("resolve_category", observed=True)["rating"].mean()

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(x=rating_category.index.astype(str), y=rating_category.values, color="#A7C7E7", ax=ax)
    ax.bar_label(ax.containers[0], fmt="%.2f")
    ax.set_title("Average rating by days to resolve")
    ax.set_xlabel("Days to resolve")
    ax.set_ylabel("Average rating")
    ax.set_ylim(0, 5)
    st.pyplot(fig)
    plt.close(fig)