import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

light_blue = "#A7C7E7"
light_grey = "#BDBDBD"

platform_colours = {"Desktop": light_blue, "Mobile": light_grey}

st.set_page_config(page_title="App Support Tickets", layout="wide")


def load_data():
    date_columns = ["last_login", "created", "first_response", "resolved"]
    df = pd.read_csv("data/app_support_tickets_cleaned.csv", parse_dates=date_columns)
    # days taken for the first response and to resolve each ticket
    df["response_days"] = (df["first_response"] - df["created"]).dt.days
    df["resolution_days"] = (df["resolved"] - df["created"]).dt.days
    return df


def bar_chart(ax, values, title, number_format):
    ax.barh(values.index, values.values, color=light_blue)
    ax.bar_label(ax.containers[0], fmt=number_format, padding=3)
    ax.set_title(title)
    ax.margins(x=0.15)
    ax.invert_yaxis()


df = load_data()

st.sidebar.title("Filters")
app = st.sidebar.selectbox("App", ["All"] + sorted(df["app_name"].unique()))
platform = st.sidebar.selectbox("Platform", ["All", "Desktop", "Mobile"])

if app != "All":
    df = df[df["app_name"] == app]
if platform != "All":
    df = df[df["platform"] == platform]


st.title("App Support Tickets Dashboard")
st.subheader("All apps" if app == "All" else app)

login = df[df["issue_type"] == "Login Issue"]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Tickets", f"{len(df):,}")
col2.metric("Avg days to resolve", f"{df['resolution_days'].mean():.1f}")
col3.metric("Avg rating (1-5)", f"{df['rating'].mean():.2f}")
col4.metric("Login tickets: inactive accounts",
            f"{(login['account_status'] == 'Inactive').mean():.0%}")

# Four charts
fig, axes = plt.subplots(2, 2, figsize=(14, 11))

# Tickets by issue type
issues = df["issue_type"].value_counts()
bar_chart(axes[0, 0], issues, "Tickets by issue type", "%d")
axes[0, 0].set_xlabel("Tickets")

# Issue by platform (% of each platform's tickets)
share = pd.crosstab(df["issue_type"], df["platform"], normalize="columns") * 100
share = share.reindex(issues.index)
share.plot.barh(ax=axes[0, 1], width=0.8,
                color=[platform_colours[name] for name in share.columns])
for bars in axes[0, 1].containers:
    axes[0, 1].bar_label(bars, fmt="%.1f%%", padding=3, fontsize=8)
axes[0, 1].set_title("Issues by platform (%)")
axes[0, 1].set_xlabel("Platform tickets (%)")
axes[0, 1].set_ylabel("")
axes[0, 1].legend(title="", loc="lower right")
axes[0, 1].margins(x=0.15)
axes[0, 1].invert_yaxis()

# Average days to resolve by priority
days = df.groupby("priority")["resolution_days"].mean()
days = days.reindex(["Critical", "High", "Medium", "Low"])
axes[1, 0].bar(days.index, days.values, color=[light_blue, light_grey])
axes[1, 0].bar_label(axes[1, 0].containers[0], fmt="%.2f", padding=3)
axes[1, 0].set_title("Average days to resolve by priority")
axes[1, 0].set_xlabel("Priority")
axes[1, 0].set_ylabel("Average resolution days")
axes[1, 0].margins(y=0.15)

# Correlation
numbers = df[["failed_logins", "response_days", "resolution_days", "rating"]]
numbers.columns = ["Failed logins", "Days to first reply", "Days to resolve", "Rating"]

# Light colours: blue = negative, orange = positive
colours = sns.diverging_palette(230, 30, s=90, l=70, center="light", as_cmap=True)
sns.heatmap(numbers.corr(), annot=True, fmt=".2f", cmap=colours, vmin=-1, vmax=1)
axes[1, 1].set_title("Correlation by user rating")
st.pyplot(fig)
plt.close(fig)
