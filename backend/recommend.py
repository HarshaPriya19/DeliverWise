"""Rule-based recommendation engine with supporting statistics."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from backend.data import FILTER_COLUMNS, filtered_frame, load_dataframe


def _delay_rate(df) -> float:
    if df.empty:
        return 0.0
    if "is_delayed" in df.columns:
        return float(df["is_delayed"].mean() * 100)
    if "delay_status" in df.columns:
        return float((df["delay_status"].astype(str) == "Delayed").mean() * 100)
    return 0.0


def _avg(df, col: str) -> float:
    if df.empty or col not in df.columns:
        return 0.0
    return float(df[col].mean())


def _filter_key(filters: dict[str, str | None]) -> tuple[str, ...]:
    return tuple(str(filters.get(col) or "") for col in FILTER_COLUMNS)


def _card(rule: str, title: str, message: str, stat: str) -> dict[str, str]:
    return {"rule": rule, "title": title, "message": message, "stat": stat}


def _slice_delay(df, col: str, value: str) -> float:
    if col not in df.columns:
        return 0.0
    part = df[df[col].astype(str).str.lower() == value.lower()]
    return _delay_rate(part)


@lru_cache(maxsize=32)
def _cached_recommendations(key: tuple[str, ...]) -> tuple[dict[str, str], ...]:
    filters = dict(zip(FILTER_COLUMNS, [v or None for v in key]))
    df = filtered_frame(filters)
    full = load_dataframe()

    if df.empty:
        return (
            _card(
                "empty_filter",
                "No rows in this filter",
                "The current branch / weekend / weather / traffic / channel combination has no matching orders. Clear a filter and generate again.",
                "0 matching orders",
            ),
        )

    tips: list[dict[str, str]] = []
    n = len(df)
    delay_pct = _delay_rate(df)
    overall_delay = _delay_rate(full)

    active = [f"{k.replace('_', ' ')} = {v}" for k, v in filters.items() if v]
    if active:
        tips.append(
            _card(
                "filter_context",
                "Filtered operational view",
                "Recommendations below are computed only on the selected slice, not the full uploaded dataset.",
                " · ".join(active) + f" · {n:,} orders",
            )
        )

    required_for_delay = ("delay_status",)
    if not all(col in df.columns for col in required_for_delay):
        tips.append(
            _card(
                "limited_schema",
                "Limited recommendation coverage",
                "Delay status is missing in this file, so delay-driven staffing and dispatch tips cannot be scored. Analytics still works for columns that are present.",
                f"{n:,} orders in view",
            )
        )
        return tuple(tips)

    if "traffic" in df.columns:
        high_delay = _slice_delay(df, "traffic", "High")
        if high_delay >= max(overall_delay, 1.0) and high_delay >= delay_pct:
            tips.append(
                _card(
                    "traffic_delay",
                    "Heavy traffic is lifting delay risk",
                    "High-traffic orders in this slice are delayed more often than the dataset average. Buffer kitchen-ready time and avoid promising tight ETAs when traffic is High.",
                    f"High-traffic delay rate: {high_delay:.2f}%  ·  overall: {overall_delay:.2f}%",
                )
            )

    if "weather" in df.columns:
        rain_delay = 0.0
        for label in ("Rainy", "Rain", "Stormy", "Cloudy"):
            rain_delay = max(rain_delay, _slice_delay(df, "weather", label))
        if rain_delay >= max(overall_delay * 1.1, 1.2):
            tips.append(
                _card(
                    "rain_delivery",
                    "Weather is slowing fulfilment",
                    "Wet or overcast conditions in this slice coincide with a higher delay rate. Add a weather buffer to promised delivery time and keep extra packed orders ready for dispatch.",
                    f"Adverse-weather delay rate: {rain_delay:.2f}%",
                )
            )

    if "peak_hour" in df.columns and "staff_count" in df.columns:
        peak = df[df["peak_hour"].astype(str).str.lower() == "yes"]
        off = df[df["peak_hour"].astype(str).str.lower() != "yes"]
        peak_delay = _delay_rate(peak)
        peak_staff = _avg(peak, "staff_count")
        off_staff = _avg(off, "staff_count") if not off.empty else peak_staff
        if not peak.empty and peak_delay >= delay_pct:
            tips.append(
                _card(
                    "peak_staffing",
                    "Peak hours need a staff buffer",
                    "Lunch and dinner peaks show more delay pressure. Raise on-floor / kitchen headcount in those windows rather than spreading staff evenly across the day.",
                    f"Peak delay: {peak_delay:.2f}%  ·  avg staff peak vs off-peak: {peak_staff:.1f} vs {off_staff:.1f}",
                )
            )

    if "restaurant_branch" in df.columns and df["restaurant_branch"].nunique() >= 2:
        if "delay_status" in df.columns:
            delayed = df["delay_status"].astype(str) == "Delayed"
            rates = (
                delayed.groupby(df["restaurant_branch"].astype(str)).mean().mul(100).sort_values(ascending=False)
            )
        else:
            rates = None
        if rates is not None and len(rates) >= 2 and (rates.iloc[0] - rates.iloc[-1]) >= 0.4:
            tips.append(
                _card(
                    "branch_gap",
                    "Branch delay gap needs coaching",
                    f"{rates.index[0]} has a materially higher delay rate than {rates.index[-1]}. Compare prep time, staffing, and channel mix on the weaker branch before changing menu or pricing.",
                    f"{rates.index[0]}: {rates.iloc[0]:.2f}%  ·  {rates.index[-1]}: {rates.iloc[-1]:.2f}%",
                )
            )

    if "discount_percent" in df.columns and "order_amount_rs" in df.columns:
        disc = df[df["discount_percent"].fillna(0) > 0]
        if not disc.empty:
            share = 100.0 * len(disc) / max(n, 1)
            tips.append(
                _card(
                    "discount_volume",
                    "Discounted orders are a large slice of volume",
                    "A noticeable share of orders carry a discount. Check whether discount windows overlap with already-delayed peak hours before widening offers.",
                    f"Discounted orders: {share:.1f}% of this slice  ·  avg discount: {_avg(disc, 'discount_percent'):.1f}%",
                )
            )

    if "weekend" in df.columns:
        weekend = df[df["weekend"].astype(str).str.lower() == "yes"]
        weekday = df[df["weekend"].astype(str).str.lower() != "yes"]
        if not weekend.empty and not weekday.empty:
            w_delay = _delay_rate(weekend)
            d_delay = _delay_rate(weekday)
            if w_delay >= d_delay:
                tips.append(
                    _card(
                        "weekend_demand",
                        "Weekend demand needs extra capacity",
                        "Weekend orders in this slice delay at least as often as weekdays. Pre-prep high-volume items on Friday and roster extra kitchen staff for Saturday–Sunday peaks.",
                        f"Weekend delay: {w_delay:.2f}%  ·  weekday delay: {d_delay:.2f}%",
                    )
                )

    if "cuisine_type" in df.columns and "order_amount_rs" in df.columns:
        cuisine = (
            df.groupby(df["cuisine_type"].astype(str))["order_amount_rs"]
            .sum()
            .sort_values(ascending=False)
        )
        if not cuisine.empty:
            top = cuisine.index[0]
            share = 100.0 * cuisine.iloc[0] / max(float(cuisine.sum()), 1.0)
            tips.append(
                _card(
                    "cuisine_revenue",
                    f"{top} is the revenue lead in this slice",
                    "Protect prep capacity for the leading cuisine during peaks. Stock-outs here lose more revenue than gaps in lower-share cuisines.",
                    f"{top}: {share:.1f}% of slice revenue",
                )
            )

    if "order_amount_rs" in df.columns:
        high = df[df["order_amount_rs"] >= df["order_amount_rs"].quantile(0.8)]
        if not high.empty:
            tips.append(
                _card(
                    "premium_spend",
                    "High-value orders deserve tighter ETAs",
                    "The top spending quintile is a small share of tickets but a large share of revenue. Prioritise packing accuracy and rider assignment on these tickets.",
                    f"Top 20% tickets: {len(high):,} orders  ·  avg value ₹{_avg(high, 'order_amount_rs'):.0f}",
                )
            )

    if not tips:
        tips.append(
            _card(
                "filter_context",
                "Operations look stable in this slice",
                "No high-priority delay rule fired for the current filters. Keep monitoring peak hours and traffic, and regenerate after the next upload.",
                f"{n:,} orders  ·  delay rate {delay_pct:.2f}%",
            )
        )

    return tuple(tips)


def generate_recommendations(filters: dict[str, str | None] | None = None) -> list[dict[str, str]]:
    """Return evidence-backed recommendation cards for the active dataset slice."""
    load_dataframe()
    payload = filters or {}
    return list(_cached_recommendations(_filter_key(payload)))


def clear_recommendation_cache() -> None:
    _cached_recommendations.cache_clear()
