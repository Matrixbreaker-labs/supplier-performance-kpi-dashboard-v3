import asyncio
import io
import random
import time
from datetime import datetime
from typing import List, Literal, Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from pydantic import BaseModel, Field, ValidationError, model_validator

# ==============================================================
# 1. Page Configuration & Custom Styling
# ==============================================================
st.set_page_config(
    page_title="Supplier Performance & Risk KPI Engine v3.0",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
    <style>
    .metric-card {
        background-color: #1E293B;
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #3B82F6;
    }
    </style>
""", unsafe_allow_html=True)


# ==============================================================
# 2. Core Data Schemas & Pydantic v2 Validation Layer
# ==============================================================
class VendorMetricsModel(BaseModel):
    vendor_id: str = Field(..., min_length=3)
    vendor_name: str = Field(..., min_length=2)
    category: str = Field(default="General Supply")
    total_orders: int = Field(..., gt=0)
    on_time_deliveries: int = Field(..., ge=0)
    defective_items: int = Field(..., ge=0)
    total_items_received: int = Field(..., gt=0)
    avg_lead_time_days: float = Field(default=7.0, gt=0)
    promised_lead_time_days: float = Field(default=7.0, gt=0)
    total_spend_usd: float = Field(default=10000.0, ge=0)

    @model_validator(mode="after")
    def validate_operational_consistency(self) -> "VendorMetricsModel":
        if self.on_time_deliveries > self.total_orders:
            raise ValueError(
                f"[{self.vendor_id}] On-time deliveries ({self.on_time_deliveries}) cannot exceed total orders ({self.total_orders})."
            )
        if self.defective_items > self.total_items_received:
            raise ValueError(
                f"[{self.vendor_id}] Defective items ({self.defective_items}) cannot exceed total items received ({self.total_items_received})."
            )
        return self


class VendorScoreboardOutput(BaseModel):
    vendor_id: str
    vendor_name: str
    category: str
    total_orders: int
    total_spend_usd: float
    on_time_delivery_rate: float
    quality_rate: float
    lead_time_efficiency: float
    composite_kpi_score: float
    vendor_tier: Literal["GOLD (Preferred)", "SILVER (Compliant)", "BRONZE (Probation)"]
    risk_status: Literal["Low Risk", "Moderate Risk", "High Risk"]


# ==============================================================
# 3. Async Ingestion Engine (Simulated Enterprise ERP Portals)
# ==============================================================
async def fetch_vendor_portal_data(vendor_index: int) -> dict:
    """Simulates concurrent non-blocking API/Portal extraction across supplier networks."""
    await asyncio.sleep(random.uniform(0.05, 0.25))
    vendors = [
        ("Apex Logistics", "Freight & 3PL"),
        ("Titan Manufacturing", "Raw Materials"),
        ("Nexus Global Supply", "Electronics"),
        ("Horizon Freight", "Cold Chain"),
        ("Delta Matrix Group", "Packaging"),
        ("Vanguard Industrial", "Machinery"),
        ("Orion Semiconductor", "Components"),
        ("Meridian Polymers", "Chemicals"),
    ]
    name, category = vendors[vendor_index % len(vendors)]
    total_orders = random.randint(80, 600)
    on_time = int(total_orders * random.uniform(0.80, 0.995))
    total_items = total_orders * random.randint(15, 60)
    defective = int(total_items * random.uniform(0.002, 0.045))
    promised_lt = random.choice([5.0, 7.0, 10.0, 14.0])
    actual_lt = round(promised_lt * random.uniform(0.85, 1.25), 1)
    spend = round(total_orders * random.uniform(250.0, 1200.0), 2)

    return {
        "vendor_id": f"VND-{1001 + vendor_index}",
        "vendor_name": name,
        "category": category,
        "total_orders": total_orders,
        "on_time_deliveries": on_time,
        "defective_items": defective,
        "total_items_received": total_items,
        "avg_lead_time_days": actual_lt,
        "promised_lead_time_days": promised_lt,
        "total_spend_usd": spend,
    }


async def run_async_ingestion(num_vendors: int) -> List[dict]:
    tasks = [fetch_vendor_portal_data(i) for i in range(num_vendors)]
    return await asyncio.gather(*tasks)


# ==============================================================
# 4. KPI Evaluation & Weighted Scoring Matrix
# ==============================================================
def evaluate_vendor_kpi(
    raw_data: dict,
    otd_weight: float,
    quality_weight: float,
    lt_weight: float,
    gold_threshold: float,
    silver_threshold: float,
) -> VendorScoreboardOutput:
    metrics = VendorMetricsModel(**raw_data)

    # Core KPIs
    otd_rate = round((metrics.on_time_deliveries / metrics.total_orders) * 100, 2)
    quality_rate = round(
        ((metrics.total_items_received - metrics.defective_items) / metrics.total_items_received) * 100, 2
    )
    
    # Lead Time Efficiency (capped at 100%)
    lt_ratio = (metrics.promised_lead_time_days / metrics.avg_lead_time_days) * 100
    lt_efficiency = round(min(lt_ratio, 100.0), 2)

    # Weighted Composite Score
    composite_score = round(
        (otd_rate * otd_weight) + (quality_rate * quality_weight) + (lt_efficiency * lt_weight),
        2,
    )

    # Tier & Risk Classification
    if composite_score >= gold_threshold and quality_rate >= 98.0:
        tier = "GOLD (Preferred)"
        risk = "Low Risk"
    elif composite_score >= silver_threshold and quality_rate >= 95.5:
        tier = "SILVER (Compliant)"
        risk = "Moderate Risk"
    else:
        tier = "BRONZE (Probation)"
        risk = "High Risk"

    return VendorScoreboardOutput(
        vendor_id=metrics.vendor_id,
        vendor_name=metrics.vendor_name,
        category=metrics.category,
        total_orders=metrics.total_orders,
        total_spend_usd=metrics.total_spend_usd,
        on_time_delivery_rate=otd_rate,
        quality_rate=quality_rate,
        lead_time_efficiency=lt_efficiency,
        composite_kpi_score=composite_score,
        vendor_tier=tier,
        risk_status=risk,
    )


# ==============================================================
# 5. Streamlit UI Controller & Analytics Dashboard
# ==============================================================
def main():
    st.title("🏭 Supplier Performance & Risk KPI Engine `v3.0`")
    st.caption("Asynchronous ERP Data Ingestion • Pydantic v2 Schema Governance • Weighted Vendor Scorecard")

    # Sidebar Controls
    with st.sidebar:
        st.header("⚙️ Engine Configuration")
        data_source = st.radio(
            "Select Ingestion Source",
            ["Async Portal Simulator (Live)", "Upload Custom CSV"],
        )

        num_vendors = 8
        uploaded_file = None
        if data_source == "Async Portal Simulator (Live)":
            num_vendors = st.slider("Simulated Supplier Portals", min_value=5, max_value=25, value=8)
            if st.button("🔄 Trigger Async Sync", use_container_width=True, type="primary"):
                st.session_state["refresh_seed"] = random.randint(1, 100000)
        else:
            uploaded_file = st.file_uploader("Upload Vendor Metrics CSV", type=["csv"])
            st.info(
                "Required columns: `vendor_id`, `vendor_name`, `total_orders`, `on_time_deliveries`, `defective_items`, `total_items_received`"
            )

        st.divider()
        st.subheader("⚖️ KPI Weighting Matrix")
        w_otd = st.slider("On-Time Delivery (OTD) Weight", 0.1, 0.8, 0.45, 0.05)
        w_qual = st.slider("Quality Rate Weight", 0.1, 0.8, 0.40, 0.05)
        w_lt = round(max(0.0, 1.0 - (w_otd + w_qual)), 2)
        st.write(f"**Lead Time Efficiency Weight:** `{w_lt:.2f}`")

        if round(w_otd + w_qual + w_lt, 2) != 1.0:
            st.error("Weights must sum to 1.0! Adjust OTD or Quality sliders.")
            st.stop()

        st.divider()
        st.subheader("🎯 Tier Thresholds")
        gold_min = st.number_input("Gold Tier Min Score", 85.0, 99.0, 95.0, 0.5)
        silver_min = st.number_input("Silver Tier Min Score", 70.0, 94.0, 88.0, 0.5)

    # Data Ingestion Execution
    start_time = time.perf_counter()
    raw_records = []

    if data_source == "Async Portal Simulator (Live)":
        raw_records = asyncio.run(run_async_ingestion(num_vendors))
    elif uploaded_file is not None:
        df_uploaded = pd.read_csv(uploaded_file)
        raw_records = df_uploaded.to_dict(orient="records")
    else:
        st.warning("👈 Please upload a CSV file from the sidebar or switch to the Live Simulator.")
        st.stop()

    # Validation & KPI Processing
    valid_scorecards: List[VendorScoreboardOutput] = []
    validation_errors = []

    for record in raw_records:
        try:
            card = evaluate_vendor_kpi(record, w_otd, w_qual, w_lt, gold_min, silver_min)
            valid_scorecards.append(card)
        except ValidationError as e:
            validation_errors.append(e.errors()[0]["msg"])

    elapsed_ms = (time.perf_counter() - start_time) * 1000

    if validation_errors:
        with st.expander(f"⚠️ Schema Governance Alerts ({len(validation_errors)} records quarantined)", expanded=False):
            for err in validation_errors:
                st.error(err)

    if not valid_scorecards:
        st.error("No valid vendor records passed Pydantic schema validation.")
        st.stop()

    df_results = pd.DataFrame([c.model_dump() for c in valid_scorecards])

    # Top Executive KPI Summary Row
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Active Vendors", len(df_results), f"{elapsed_ms:.1f} ms sync")
    col2.metric("Avg OTD Rate", f"{df_results['on_time_delivery_rate'].mean():.2f}%", "Target: 95.0%")
    col3.metric("Avg Quality Rate", f"{df_results['quality_rate'].mean():.2f}%", "Target: 98.5%")
    col4.metric("Gold Tier Partners", len(df_results[df_results["vendor_tier"] == "GOLD (Preferred)"]))
    col5.metric("Total Audited Spend", f"${df_results['total_spend_usd'].sum():,.0f}")

    st.divider()

    # Visualizations Row
    chart_col1, chart_col2 = st.columns([3, 2])

    with chart_col1:
        st.subheader("📈 Supplier Risk & Performance Matrix (OTD vs. Quality)")
        fig_scatter = px.scatter(
            df_results,
            x="on_time_delivery_rate",
            y="quality_rate",
            size="total_spend_usd",
            color="vendor_tier",
            hover_name="vendor_name",
            text="vendor_id",
            color_discrete_map={
                "GOLD (Preferred)": "#10B981",
                "SILVER (Compliant)": "#F59E0B",
                "BRONZE (Probation)": "#EF4444",
            },
            labels={
                "on_time_delivery_rate": "On-Time Delivery Rate (%)",
                "quality_rate": "Quality Compliance Rate (%)",
                "vendor_tier": "Performance Tier",
            },
        )
        fig_scatter.update_traces(textposition="top center")
        fig_scatter.add_hline(y=98.0, line_dash="dash", line_color="gray", annotation_text="Quality Target (98%)")
        fig_scatter.add_vline(x=95.0, line_dash="dash", line_color="gray", annotation_text="OTD Target (95%)")
        fig_scatter.update_layout(height=420, margin=dict(l=20, r=20, t=30, b=20))
        st.plotly_chart(fig_scatter, use_container_width=True)

    with chart_col2:
        st.subheader("🏆 Composite KPI Score Ranking")
        df_sorted = df_results.sort_values(by="composite_kpi_score", ascending=True)
        fig_bar = px.bar(
            df_sorted,
            x="composite_kpi_score",
            y="vendor_name",
            orientation="h",
            color="vendor_tier",
            text="composite_kpi_score",
            color_discrete_map={
                "GOLD (Preferred)": "#10B981",
                "SILVER (Compliant)": "#F59E0B",
                "BRONZE (Probation)": "#EF4444",
            },
            labels={"composite_kpi_score": "Weighted Score (0-100)", "vendor_name": ""},
        )
        fig_bar.update_layout(height=420, showlegend=False, margin=dict(l=20, r=20, t=30, b=20))
        st.plotly_chart(fig_bar, use_container_width=True)

    # Interactive Scorecard Table & Export
    st.subheader("📋 Executive Vendor Audit Scoreboard")
    
    tier_filter = st.multiselect(
        "Filter by Vendor Tier:",
        options=df_results["vendor_tier"].unique().tolist(),
        default=df_results["vendor_tier"].unique().tolist(),
    )
    filtered_df = df_results[df_results["vendor_tier"].isin(tier_filter)]

    st.dataframe(
        filtered_df.style.format(
            {
                "total_spend_usd": "${:,.2f}",
                "on_time_delivery_rate": "{:.2f}%",
                "quality_rate": "{:.2f}%",
                "lead_time_efficiency": "{:.2f}%",
                "composite_kpi_score": "{:.2f}",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    # Export Buttons
    exp_col1, exp_col2, _ = st.columns([1, 1, 3])
    csv_data = filtered_df.to_csv(index=False).encode("utf-8-sig")
    json_data = filtered_df.to_json(orient="records", indent=2).encode("utf-8")

    exp_col1.download_button(
        label="📥 Export Scoreboard (CSV)",
        data=csv_data,
        file_name=f"supplier_kpi_scoreboard_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv",
        use_container_width=True,
    )
    exp_col2.download_button(
        label="📥 Export Audit Payload (JSON)",
        data=json_data,
        file_name=f"supplier_kpi_audit_{datetime.now().strftime('%Y%m%d')}.json",
        mime="application/json",
        use_container_width=True,
    )


if __name__ == "__main__":
    main()