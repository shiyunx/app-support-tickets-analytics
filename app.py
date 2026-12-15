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
platform = st.sidebar.selectbox("Platform", ["All", "Desktop", "Mobile"])
app = st.sidebar.selectbox("App", ["All"] + sorted(df["app_name"].unique()))

if app != "All":
    df = df[df["app_name"] == app]
if platform != "All":
    df = df[df["platform"] == platform]


st.title("App Support Tickets Dashboard")
st.subheader(("All apps" if app == "All" else app) + f" | Platform: {platform}")

login = df[df["issue_type"] == "Login Issue"]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Tickets", f"{len(df):,}")
col2.metric("Avg days to resolve", f"{df['resolution_days'].mean():.1f}")
col3.metric("Avg rating (1-5)", f"{df['rating'].mean():.2f}")
col4.metric("Login tickets: inactive accounts",
            f"{(login['account_status'] == 'Inactive').mean():.0%}")


def issue_chart(ax):
    bar_chart(ax, df["issue_type"].value_counts(), "Tickets by issue type", "%d")
    ax.set_xlabel("Tickets")


def platform_chart(ax):
    share = pd.crosstab(df["issue_type"], df["platform"], normalize="columns") * 100
    share = share.reindex(df["issue_type"].value_counts().index)
    share.plot.barh(ax=ax, width=0.8,
                    color=[platform_colours[name] for name in share.columns])
    for bars in ax.containers:
        ax.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=8)
    ax.set_title("Issues by platform (%)")
    ax.set_xlabel("Platform tickets (%)")
    ax.set_ylabel("")
    ax.legend(title="", loc="lower right")
    ax.margins(x=0.15)
    ax.invert_yaxis()


def days_chart(ax):
    days = df.groupby("priority")["resolution_days"].mean()
    days = days.reindex(["Critical", "High", "Medium", "Low"])
    ax.bar(days.index, days.values, color=[LIGHT_BLUE, LIGHT_GREY])
    ax.bar_label(ax.containers[0], fmt="%.2f", padding=3)
    ax.set_title("Average days to resolve by priority")
    ax.set_xlabel("Priority")
    ax.set_ylabel("Average resolution days")
    ax.margins(y=0.15)


def correlation_chart(ax):
    numbers = df[["failed_logins", "response_days", "resolution_days", "rating"]]
    numbers.columns = ["Failed logins", "Days to first reply", "Days to resolve", "Rating"]
    # Light colours: blue = negative, orange = positive
    colours = sns.diverging_palette(230, 30, s=90, l=70, center="light", as_cmap=True)
    sns.heatmap(numbers.corr(), annot=True, fmt=".2f", cmap=colours, vmin=-1, vmax=1,
                linewidths=2, linecolor="white", ax=ax)
    ax.set_title("Correlation by user rating")


if app == "All":
    # Platform view: four charts
    fig, axes = plt.subplots(2, 2, figsize=(14, 11))
    issue_chart(axes[0, 0])
    platform_chart(axes[0, 1])
    days_chart(axes[1, 0])
    correlation_chart(axes[1, 1])
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    st.caption(correlation_note)
else:
    # App view: one chart
    charts = {"Issue type": issue_chart, "Platform": platform_chart,
              "Days to resolve": days_chart, "Correlation": correlation_chart}
    for tab, draw_chart in zip(st.tabs(list(charts)), charts.values()):
        with tab:
            fig, ax = plt.subplots(figsize=(9, 5))
            draw_chart(ax)
            fig.tight_layout()
            left, right = st.columns([3, 1])
            left.pyplot(fig)
            plt.close(fig)
            if draw_chart == correlation_chart:
                st.caption(Ccorrelation_note)
