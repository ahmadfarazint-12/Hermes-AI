import io
import datetime
from typing import Dict, List, Optional

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from app.state import AppState
from dashboard.layout import render_panel_header, render_stat_card, render_workspace_shell


def detect_date_column(df: pd.DataFrame) -> Optional[str]:
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            return col
        if pd.api.types.is_string_dtype(df[col]):
            parsed = pd.to_datetime(df[col], errors="coerce")
            if parsed.notna().sum() / max(1, len(parsed)) > 0.8:
                return col
    return None


def aggregate_time_series(df: pd.DataFrame, date_col: str, target_col: str, freq: str) -> pd.DataFrame:
    series = df[[date_col, target_col]].dropna().copy()
    series[date_col] = pd.to_datetime(series[date_col], errors="coerce")
    series = series.dropna(subset=[date_col])
    series = series.sort_values(date_col)
    if series.empty:
        return pd.DataFrame()

    series = series.set_index(date_col).resample(freq).mean()
    series = series.dropna().reset_index()
    return series


def build_linear_forecast(df: pd.DataFrame, date_col: str, target_col: str, periods: int, freq: str) -> pd.DataFrame:
    series = aggregate_time_series(df, date_col, target_col, freq)
    if series.empty:
        raise ValueError("No valid aggregated data found for forecasting.")

    x = series[date_col].map(datetime.datetime.toordinal).astype(float).values
    y = series[target_col].astype(float).values
    coef = np.polyfit(x, y, 1)
    slope, intercept = coef

    offset = pd.tseries.frequencies.to_offset(freq)
    forecast_dates = pd.date_range(start=series[date_col].max() + offset, periods=periods, freq=freq)
    forecast_values = intercept + slope * forecast_dates.map(datetime.datetime.toordinal)

    actual = series.assign(type="Actual")
    forecast = pd.DataFrame({date_col: forecast_dates, target_col: forecast_values, "type": "Forecast"})
    return pd.concat([actual, forecast], ignore_index=True)


def build_moving_average_forecast(df: pd.DataFrame, date_col: str, target_col: str, periods: int, freq: str, window: int = 3) -> pd.DataFrame:
    series = aggregate_time_series(df, date_col, target_col, freq)
    if series.empty:
        raise ValueError("No valid aggregated data found for forecasting.")

    rolling = series[target_col].rolling(window=window, min_periods=1).mean()
    last_value = rolling.iloc[-1]

    offset = pd.tseries.frequencies.to_offset(freq)
    forecast_dates = pd.date_range(start=series[date_col].max() + offset, periods=periods, freq=freq)
    forecast_values = np.full(shape=periods, fill_value=last_value)

    actual = series.assign(type="Actual")
    forecast = pd.DataFrame({date_col: forecast_dates, target_col: forecast_values, "type": "Forecast"})
    return pd.concat([actual, forecast], ignore_index=True)


def export_forecast_csv(df: pd.DataFrame) -> str:
    return df.to_csv(index=False)


def export_forecast_excel(df: pd.DataFrame) -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Forecast")
    return buffer.getvalue()


def render_forecast_summary(forecast_df: pd.DataFrame, date_col: str, target_col: str) -> None:
    actual = forecast_df[forecast_df["type"] == "Actual"]
    predicted = forecast_df[forecast_df["type"] == "Forecast"]
    if actual.empty or predicted.empty:
        st.info("Forecast summary is unavailable due to insufficient data.")
        return

    last_actual = actual[target_col].iloc[-1]
    first_forecast = predicted[target_col].iloc[0]
    last_forecast = predicted[target_col].iloc[-1]
    change = first_forecast - last_actual
    change_pct = (change / last_actual * 100) if last_actual != 0 else 0

    metrics = {
        "Last actual": f"{last_actual:,.2f}",
        "First forecast": f"{first_forecast:,.2f}",
        "Forecast change": f"{change:+,.2f} ({change_pct:+.1f}%)",
        "Forecast horizon": str(len(predicted)),
    }
    cols = st.columns(4)
    for index, (label, value) in enumerate(metrics.items()):
        with cols[index]:
            render_stat_card(label, value)


def render_page(state: AppState) -> None:
    def main_content() -> None:
        render_panel_header(
            "Forecasting",
            "Run a lightweight forecast on time-series metrics and preview future trends.",
        )

        if state.transformed_data is None:
            st.warning("Load and transform a dataset first in Data Sources or Power Query.")
            return

        df = state.transformed_data
        date_col = detect_date_column(df)
        numeric_cols = df.select_dtypes(include="number").columns.tolist()

        if date_col is None:
            st.warning("No date column could be detected in the current dataset.")
            return
        if not numeric_cols:
            st.warning("At least one numeric column is required for forecasting.")
            return

        target_col = st.selectbox("Select forecast metric", numeric_cols, index=0)
        horizon = st.slider("Forecast horizon", min_value=4, max_value=52, value=12, step=4)
        frequency = st.selectbox("Forecast frequency", ["Daily", "Weekly", "Monthly"], index=2)
        model_type = st.selectbox("Forecast method", ["Linear trend", "Moving average"], index=0)
        window = st.slider("Moving average window", min_value=2, max_value=12, value=3) if model_type == "Moving average" else None

        freq_map = {"Daily": "D", "Weekly": "W", "Monthly": "M"}
        freq_code = freq_map[frequency]

        try:
            if model_type == "Linear trend":
                forecast_df = build_linear_forecast(df, date_col, target_col, periods=horizon, freq=freq_code)
            else:
                forecast_df = build_moving_average_forecast(
                    df,
                    date_col,
                    target_col,
                    periods=horizon,
                    freq=freq_code,
                    window=window or 3,
                )

            render_forecast_summary(forecast_df, date_col, target_col)
            st.markdown("---")

            st.markdown(f"### {model_type} forecast for {target_col}")
            fig = px.line(
                forecast_df,
                x=date_col,
                y=target_col,
                color="type",
                labels={"type": "Series"},
                title=f"{target_col} forecast with {frequency.lower()} granularity",
                template="plotly_dark",
            )
            fig.update_layout(plot_bgcolor="#081221", paper_bgcolor="#081221", font_color="#e2e8f0")
            st.plotly_chart(fig, use_container_width=True)

            st.markdown("### Forecast preview")
            st.dataframe(forecast_df.tail(10), height=260)

            st.markdown("---")
            st.markdown("### Export forecast")
            csv_data = export_forecast_csv(forecast_df)
            excel_data = export_forecast_excel(forecast_df)
            col1, col2 = st.columns(2)
            with col1:
                st.download_button(
                    label="Download CSV",
                    data=csv_data,
                    file_name=f"forecast_{target_col.lower()}_{frequency.lower()}.csv",
                    mime="text/csv",
                )
            with col2:
                st.download_button(
                    label="Download Excel",
                    data=excel_data,
                    file_name=f"forecast_{target_col.lower()}_{frequency.lower()}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
        except Exception as exc:
            st.error(f"Forecast failed: {exc}")

    def right_panel() -> None:
        render_panel_header("Forecast Notes", "This page generates short-term forecasts for trending numeric metrics.")
        st.write(
            "- Select a date field and numeric series to forecast.\n"
            "- Use monthly or weekly aggregation when data is periodic.\n"
            "- Linear trend provides a regression-based forecast; moving average smooths near-term volatility.\n"
            "- Export results for stakeholder review or report inclusion."
        )

    render_workspace_shell(main_content=main_content, right_panel=right_panel)


def main() -> None:
    state = AppState()
    render_page(state)


if __name__ == "__main__":
    main()
