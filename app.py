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


# Sidebar filters
st.sidebar.header("Filters")
platform = st.sidebar.selectbox("Platform", ["All", "Desktop", "Mobile"], key="platform")
app = st.sidebar.selectbox("App", ["All"] + sorted(df["app_name"].unique()), key="app")
st.sidebar.button("Reset filters", on_click=reset_filters)

# Apply filters
data = df.copy()
if platform != "All":
    data = data[data["platform"] == platform]
if app != "All":
    data = data[data["app_name"] == app]

# Stop early if the filters return no tickets
if data.empty:
    st.warning("No tickets match these filters.")
    st.stop()

# Summary numbers
top = data["issue_type"].value_counts()
days_by_priority = data.groupby("priority")["resolution_days"].mean()
same_day_rating = data.loc[data["resolution_days"] == 0, "rating"].mean()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Tickets", f"{len(data):,}")
c2.metric("Issues", f"{top.iloc[0]:,}")
c3.metric("Priority average days", f"{days_by_priority.max():.1f}")
c4.metric("Rating average days", f"{same_day_rating:.2f}")

st.caption(
    f"Most common issue: {top.index[0]} ({top.iloc[0]:,} tickets). "
    f"Slowest priority: {days_by_priority.idxmax()}. "
    "Rating: same-day tickets, out of 5."
)

# Chart 1: Monthly Tickets
monthly = data.set_index("created").resample("MS").size()

plt.figure(figsize=(16, 4))
plt.plot(monthly.index, monthly.values, marker="o", color="#2F6690")
for month, count in monthly.items():
    plt.annotate(f"{count:,}", (month, count), textcoords="offset points", xytext=(0, 8), ha="center")
plt.xticks(monthly.index, monthly.index.strftime("%b %Y"))
plt.title("Monthly Tickets")
plt.xlabel("Month")
plt.ylabel("Number of tickets")
plt.ylim(0, monthly.max() * 1.2)
st.pyplot(plt.gcf())
plt.close()

left, right = st.columns(2)

# Chart 2: Tickets by issue type
with left:
    issue_order = data["issue_type"].value_counts().index

    plt.figure(figsize=(8, 5))
    sns.countplot(data=data, y="issue_type", order=issue_order, color="#A7C7E7")
    plt.bar_label(plt.gca().containers[0], fmt="{:,.0f}", padding=3)
    plt.title("Tickets by issue type")
    plt.xlabel("Number of tickets")
    plt.ylabel("Issue type")
    plt.xlim(0, plt.xlim()[1] * 1.1)
    st.pyplot(plt.gcf())
    plt.close()

# Chart 3: Issues by platform (%)
with right:
    pct = pd.crosstab(data["issue_type"], data["platform"], normalize="columns") * 100
    pct_long = pct.reset_index().melt(id_vars="issue_type", var_name="platform", value_name="pct")

    plt.figure(figsize=(8, 5))
    sns.barplot(
        data=pct_long,
        y="issue_type",
        x="pct",
        hue="platform",
        order=issue_order,
        palette={"Desktop": "#A7C7E7", "Mobile": "#BDBDBD"},
    )
    for container in plt.gca().containers:
        plt.bar_label(container, fmt="%.1f%%", padding=3)
    plt.title("Issues by platform (%)")
    plt.xlabel("Platform tickets (%)")
    plt.ylabel("Issue type")
    plt.xlim(0, plt.xlim()[1] * 1.1)
    st.pyplot(plt.gcf())
    plt.close()

left, right = st.columns(2)

# Chart 4: Average days to resolve by priority
with left:
    priority_order = ["Critical", "High", "Medium", "Low"]
    average_days = data.groupby("priority")["resolution_days"].mean().reindex(priority_order)

    plt.figure(figsize=(8, 5))
    sns.barplot(x=average_days.index, y=average_days.values, color="#A7C7E7")
    plt.bar_label(plt.gca().containers[0], fmt="%.1f")
    plt.title("Average days to resolve by priority")
    plt.xlabel("Priority")
    plt.ylabel("Average resolution days")
    st.pyplot(plt.gcf())
    plt.close()

# Chart 5: Average rating by days to resolve
with right:
    bins = [-1, 0, 1, 2, 4, 1000]
    labels = ["Same day", "1 day", "2 days", "3-4 days", "5+ days"]
    data["resolve_category"] = pd.cut(data["resolution_days"], bins=bins, labels=labels)
    rating_category = data.groupby("resolve_category", observed=True)["rating"].mean()

    plt.figure(figsize=(8, 5))
    sns.barplot(x=rating_category.index.astype(str), y=rating_category.values, color="#A7C7E7")
    plt.bar_label(plt.gca().containers[0], fmt="%.2f")
    plt.title("Average rating by days to resolve")
    plt.xlabel("Days to resolve")
    plt.ylabel("Average rating")
    plt.ylim(0, 5)
    st.pyplot(plt.gcf())
    plt.close()
