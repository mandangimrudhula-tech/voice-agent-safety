
import streamlit as st
import pandas as pd
import plotly.express as px

from src.database.repository import (
    get_recent_calls,
    get_call_violations,
    get_dashboard_stats
)

st.set_page_config(
    page_title="Yubi AI Safety Dashboard",
    page_icon="🛡️",
    layout="wide"
)

from datetime import datetime

st.title("🛡️ Yubi AI Voice Agent Safety Dashboard")
st.caption(
    "Monitor AI voice agent conversations and detect safety violations."
)

st.caption(
    f"🕒 Last refreshed: {datetime.now().strftime('%d-%m-%Y %I:%M:%S %p')}"
)

st.divider()

if st.sidebar.button("🔄 Refresh Dashboard"):
    st.cache_data.clear()
    st.rerun()


@st.cache_data(ttl=10)
def load_dashboard_data():
    stats = get_dashboard_stats()
    calls = get_recent_calls(100)
    return stats, calls


try:
    stats, calls = load_dashboard_data()

    # Overall statistics
    st.subheader("📊 Overall Statistics")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Calls", stats["total_calls"])
    col2.metric("Flagged Calls", stats["flagged_calls"])
    col3.metric("Total Violations", stats["total_violations"])
    col4.metric("Requires Review", stats["calls_requiring_review"])

    st.divider()

    if calls:
        calls_df = pd.DataFrame(calls)

        calls_df["created_at"] = pd.to_datetime(
            calls_df["created_at"],
            errors="coerce"
        )

        # Search and status filters
        st.sidebar.subheader("🔎 Filter Calls")

        search_text = st.sidebar.text_input(
            "Search Call ID or Agent ID"
        )

        available_statuses = calls_df["status"].unique().tolist()

        selected_statuses = st.sidebar.multiselect(
            "Filter by Status",
            available_statuses,
            default=available_statuses
        )

        filtered_calls_df = calls_df[
            calls_df["status"].isin(selected_statuses)
        ].copy()

        if search_text.strip():
            filtered_calls_df = filtered_calls_df[
                filtered_calls_df["call_id"].astype(str).str.contains(
                    search_text.strip(),
                    case=False,
                    na=False
                )
                | filtered_calls_df["agent_id"].astype(str).str.contains(
                    search_text.strip(),
                    case=False,
                    na=False
                )
            ]

        # Date filter
        st.sidebar.subheader("📅 Filter by Date")

        valid_dates = calls_df["created_at"].dropna()

        if not valid_dates.empty:
            min_date = valid_dates.min().date()
            max_date = valid_dates.max().date()

            selected_dates = st.sidebar.date_input(
                "Select date range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date
            )

            if len(selected_dates) == 2:
                start_date, end_date = selected_dates

                filtered_calls_df = filtered_calls_df[
                    filtered_calls_df["created_at"].dt.date.between(
                        start_date,
                        end_date
                    )
                ]

        # Call status analytics
        flagged_count = int(stats["flagged_calls"])
        no_match_count = max(
            0,
            int(stats["total_calls"]) - flagged_count
        )

        status_df = pd.DataFrame({
            "Call Status": [
                "Flagged",
                "No match detected"
            ],
            "Count": [
                flagged_count,
                no_match_count
            ]
        })

        st.subheader("📈 Call Status Analytics")

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            fig = px.pie(
                status_df,
                names="Call Status",
                values="Count",
                title="Call Status Distribution",
                hole=0.45
            )
            st.plotly_chart(fig, width="stretch")

        with chart_col2:
            fig = px.bar(
                status_df,
                x="Call Status",
                y="Count",
                title="Calls by Status",
                text="Count"
            )
            st.plotly_chart(fig, width="stretch")

        st.divider()

        # Collect violation records
        all_violations = []

        for call in calls:
            violations = get_call_violations(call["call_id"])
            all_violations.extend(violations)

        violations_df = pd.DataFrame(all_violations)

        # Violation analytics and severity filter
        st.subheader("🚨 Violation Analytics")

        if not violations_df.empty:
            severity_summary = (
                violations_df["severity"]
                .value_counts()
                .reindex(
                    ["critical", "high", "medium", "low"],
                    fill_value=0
                )
            )

        st.markdown("### ⚠️ Severity Summary")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("🔴 Critical", int(severity_summary["critical"]))
        col2.metric("🟠 High", int(severity_summary["high"]))
        col3.metric("🟡 Medium", int(severity_summary["medium"]))
        col4.metric("🟢 Low", int(severity_summary["low"]))

        if not violations_df.empty:

            st.sidebar.subheader("⚠️ Filter by Severity")

            available_severities = sorted(
                violations_df["severity"].dropna().unique().tolist()
            )

            selected_severities = st.sidebar.multiselect(
                "Select Severity",
                available_severities,
                default=available_severities
            )

            filtered_violations_df = violations_df[
                violations_df["severity"].isin(selected_severities)
            ].copy()

            st.caption(
                f"Showing {len(filtered_violations_df)} of "
                f"{len(violations_df)} violations"
            )

            if not filtered_violations_df.empty:

                chart_col3, chart_col4 = st.columns(2)

                severity_df = (
                    filtered_violations_df["severity"]
                    .value_counts()
                    .reset_index()
                )
                severity_df.columns = ["Severity", "Count"]

                category_df = (
                    filtered_violations_df["category"]
                    .value_counts()
                    .reset_index()
                )
                category_df.columns = ["Category", "Count"]

                with chart_col3:
                    fig = px.bar(
                        severity_df,
                        x="Severity",
                        y="Count",
                        color="Severity",
                        title="Violations by Severity",
                        text="Count"
                    )
                    st.plotly_chart(fig, width="stretch")

                with chart_col4:
                    fig = px.bar(
                        category_df,
                        x="Category",
                        y="Count",
                        title="Violations by Category",
                        text="Count"
                    )
                    fig.update_layout(xaxis_tickangle=-35)
                    st.plotly_chart(fig, width="stretch")

                st.subheader("📋 Filtered Violation Records")

                st.dataframe(
                    filtered_violations_df,
                    width="stretch",
                    hide_index=True
                )

            else:
                st.info(
                    "No violations match the selected severity."
                )

        else:
            st.info("No violations recorded yet.")

        st.divider()

        # Recent calls
        st.subheader("📞 Recent Calls")

        st.caption(
            f"Showing {len(filtered_calls_df)} of {len(calls_df)} calls"
        )

        st.dataframe(
            filtered_calls_df,
            width="stretch",
            hide_index=True
        )
        csv_data = filtered_violations_df.to_csv(
                    index=False
                ).encode("utf-8")

        st.download_button(
                    label="📥 Download Violations CSV",
                    data=csv_data,
                    file_name="yubi_filtered_violations.csv",
                    mime="text/csv"
                )

        # Individual call details
        st.subheader("🔍 Individual Call Details")

        if not filtered_calls_df.empty:

            call_ids = filtered_calls_df["call_id"].tolist()

            selected_call = st.selectbox(
                "Select a Call ID",
                call_ids
            )

            selected_violations = get_call_violations(selected_call)

            if selected_violations:
                st.dataframe(
                    pd.DataFrame(selected_violations),
                    width="stretch",
                    hide_index=True
                )
            else:
                st.success("No violations detected for this call.")

        else:
            st.info("No calls match the selected filters.")

    else:
        st.info("No call records found in the database yet.")

except Exception as error:
    st.error(
        "Unable to load dashboard data. "
        "Please check the PostgreSQL connection."
    )
    st.exception(error)

st.divider()

st.caption("Yubi AI Voice Agent Safety Monitoring System")
