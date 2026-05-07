# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

pio.templates.default = "plotly_white"

from data_loader import (
    load_municipal_data,
    load_regional_data,
    load_regions_geojson,
    REGION_CODE_TO_SAE_NAME,
    REGION_DISPLAY_NAMES,
)

st.set_page_config(
    page_title="Philippine Poverty Dashboard",
    page_icon="🇵🇭",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp { background-color: #f0f4f8; }

section[data-testid="stSidebar"] {
    background-color: #1e3a8a;
}
section[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stRadio label,
section[data-testid="stSidebar"] p {
    color: #cbd5e1 !important;
    font-size: 0.88rem !important;
}
section[data-testid="stSidebar"] h1 {
    color: #ffffff !important;
    font-size: 1.1rem !important;
    font-weight: 700 !important;
}
section[data-testid="stSidebar"] hr {
    border-color: #3b5fc0 !important;
}

.kpi-card {
    background: #ffffff;
    border-radius: 14px;
    padding: 18px 20px 14px 20px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    margin-bottom: 4px;
    min-height: 110px;
}
.kpi-label {
    font-size: 0.72rem;
    font-weight: 700;
    color: #1e3a8a;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 8px;
    line-height: 1.3;
}
.kpi-value {
    font-size: 1.95rem;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.1;
    margin-bottom: 5px;
}
.kpi-delta-good  { font-size: 0.82rem; font-weight: 600; color: #16a34a; }
.kpi-delta-bad   { font-size: 0.82rem; font-weight: 600; color: #dc2626; }
.kpi-delta-neutral { font-size: 0.82rem; font-weight: 600; color: #64748b; }
.kpi-caption { font-size: 0.72rem; color: #64748b; margin-top: 3px; }

.section-header {
    font-size: 1.15rem;
    font-weight: 700;
    color: #1e3a8a;
    margin: 8px 0 12px 0;
    padding-bottom: 6px;
    border-bottom: 2px solid #e2e8f0;
}

.hotspot-badge-worst {
    display: inline-block;
    background: #fef2f2;
    color: #b91c1c;
    border: 1px solid #fecaca;
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 0.8rem;
    font-weight: 600;
    margin: 2px;
}
.hotspot-badge-best {
    display: inline-block;
    background: #f0fdf4;
    color: #15803d;
    border: 1px solid #bbf7d0;
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 0.8rem;
    font-weight: 600;
    margin: 2px;
}

.stTabs [data-baseweb="tab-list"] { gap: 8px; background: transparent; }
.stTabs [data-baseweb="tab"] {
    background: #ffffff;
    border-radius: 8px 8px 0 0;
    padding: 10px 18px;
    font-weight: 600;
    font-size: 0.88rem;
    color: #475569;
    border: 1px solid #e2e8f0;
    border-bottom: none;
}
.stTabs [aria-selected="true"] {
    background: #1e3a8a !important;
    color: #ffffff !important;
    border-color: #1e3a8a !important;
}

/* Force dark text in main content area */
.block-container p,
.block-container li,
.block-container strong,
.block-container em,
.block-container blockquote,
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] strong,
[data-testid="stMarkdownContainer"] em,
.stCaption p {
    color: #1e293b !important;
}
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {
    color: #0f172a !important;
}
[data-testid="stAlert"] p {
    color: #1e293b !important;
}
</style>
""", unsafe_allow_html=True)


def kpi_card(label: str, value: str, delta: str = "", delta_type: str = "neutral", caption: str = ""):
    _delta_colors = {"good": "#16a34a", "bad": "#dc2626", "neutral": "#64748b"}
    delta_color = _delta_colors.get(delta_type, "#64748b")
    delta_html = (
        f'<div style="font-size:0.82rem;font-weight:600;color:{delta_color};margin-top:4px">{delta}</div>'
        if delta else ""
    )
    caption_html = (
        f'<div style="font-size:0.72rem;color:#64748b;margin-top:3px">{caption}</div>'
        if caption else ""
    )
    st.markdown(
        f'<div style="background:#ffffff;border-radius:14px;padding:18px 20px 14px 20px;'
        f'border:1px solid #e2e8f0;box-shadow:0 2px 8px rgba(0,0,0,0.06);'
        f'margin-bottom:4px;min-height:110px">'
        f'<div style="font-size:0.72rem;font-weight:700;color:#1e3a8a;text-transform:uppercase;'
        f'letter-spacing:0.06em;margin-bottom:8px;line-height:1.3">{label}</div>'
        f'<div style="font-size:1.95rem;font-weight:800;color:#0f172a;line-height:1.1;margin-bottom:5px">{value}</div>'
        f'{delta_html}{caption_html}</div>',
        unsafe_allow_html=True,
    )


# ── Load data ────────────────────────────────────────────────────────────────
df_muni = load_municipal_data()
rdf = load_regional_data()
geojson = load_regions_geojson()

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        '<div style="text-align:center;padding:14px 0 10px 0;border-bottom:1px solid #3b5fc0;margin-bottom:4px">'
        '<div style="font-size:0.6rem;font-weight:700;color:#93c5fd !important;letter-spacing:0.1em;text-transform:uppercase">Philippine Statistics Authority</div>'
        '<div style="font-size:1.6rem;font-weight:800;color:#ffffff !important;line-height:1.1;margin-top:4px">PSA</div>'
        '<div style="font-size:0.6rem;color:#94a3b8 !important;margin-top:3px">Official Data Source</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.title("Filters")

    year_display = {"pi_2023": "2023", "pi_2021": "2021"}
    selected_year = st.radio(
        "Reference Year (Map & Charts)",
        options=list(year_display.keys()),
        format_func=lambda x: year_display[x],
        horizontal=True,
    )

    st.markdown("---")

    region_options = ["All Philippines"] + sorted(rdf["region_code"].tolist())
    selected_region_code = st.selectbox(
        "Filter Region (Tab 3)",
        region_options,
        format_func=lambda x: REGION_DISPLAY_NAMES.get(x, x) if x != "All Philippines" else x,
    )
    selected_sae_name = REGION_CODE_TO_SAE_NAME.get(selected_region_code)

    st.markdown("---")
    st.markdown(
        '<p style="font-size:0.75rem;color:#94a3b8;">Data: PSA 2023 Full Year<br>Poverty Statistics & 2021 SAE<br><br>'
        'Developed for NAPC Research</p>',
        unsafe_allow_html=True,
    )

# ── Header ───────────────────────────────────────────────────────────────────
st.markdown(
    '<h1 style="color:#1e3a8a;font-size:1.7rem;font-weight:800;margin-bottom:4px;">'
    '🇵🇭 Philippine Poverty Incidence Dashboard</h1>'
    '<p style="color:#64748b;font-size:0.9rem;margin-bottom:18px;">'
    'Preliminary 2023 Full Year Statistics &amp; 2021 Small Area Estimates | Source: PSA</p>',
    unsafe_allow_html=True,
)

# ── KPI Cards ─────────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card("National Poverty Incidence (2023)", "15.5%", delta="&#9660; 2.6 pp from 2021", delta_type="good", caption="Target: 9% by 2028")
with c2:
    kpi_card("Poor Population (2023)", "17.54 M", delta="&#9660; 2.45 M from 2021", delta_type="good")
with c3:
    kpi_card("Poverty Threshold (Monthly)", "&#8369;13,873", caption="Per family of 5 &middot; National avg")
with c4:
    kpi_card("Food Threshold (Monthly)", "&#8369;9,581", caption="Per family of 5 &middot; National avg")

st.markdown("<br>", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "🗺️ Overview & Map",
    "📊 Regional Analysis",
    "📍 Municipal Explorer",
    "ℹ️ About the Data",
])

# ─────────────────────────────────────────────────────────────────────────────
# TAB 1 – Overview & Map
# ─────────────────────────────────────────────────────────────────────────────
with tab1:
    year_label = year_display[selected_year]

    st.markdown(f'<div class="section-header">Poverty Hotspot Map — {year_label}</div>', unsafe_allow_html=True)

    if geojson is not None:
        plot_rdf = rdf[rdf[selected_year].notna()].copy()
        vmax = float(plot_rdf[selected_year].quantile(0.97))

        fig_map = px.choropleth_mapbox(
            plot_rdf,
            geojson=geojson,
            locations="geojson_name",
            featureidkey="properties.ADM1_EN",
            color=selected_year,
            color_continuous_scale=[
                [0.00, "#1a9850"],
                [0.25, "#91cf60"],
                [0.50, "#fee08b"],
                [0.75, "#fc8d59"],
                [1.00, "#d73027"],
            ],
            range_color=(0, vmax),
            mapbox_style="carto-positron",
            zoom=4.8,
            center={"lat": 12.5, "lon": 122.5},
            opacity=0.82,
            hover_name="display_name",
            hover_data={
                selected_year: ":.1f",
                "island_group": True,
                "geojson_name": False,
                "display_name": False,
            },
            labels={
                selected_year: f"PI {year_label} (%)",
                "island_group": "Island Group",
            },
        )
        fig_map.update_layout(
            margin={"r": 0, "t": 10, "l": 0, "b": 0},
            height=520,
            paper_bgcolor="#f0f4f8",
            font=dict(color="#1e293b"),
            coloraxis_colorbar=dict(
                title=dict(text=f"PI {year_label} (%)", font=dict(size=12, color="#1e293b")),
                ticksuffix="%",
                len=0.55,
                thickness=14,
                x=0.98,
                tickfont=dict(size=11, color="#1e293b"),
            ),
        )
        st.plotly_chart(fig_map, use_container_width=True, theme=None)

        # Legend note
        col_leg1, col_leg2, col_leg3 = st.columns(3)
        with col_leg1:
            st.markdown('<span style="color:#1a9850;font-weight:700;">■</span> <span style="font-size:0.8rem;color:#475569;">Low poverty (green)</span>', unsafe_allow_html=True)
        with col_leg2:
            st.markdown('<span style="color:#fee08b;font-weight:700;">■</span> <span style="font-size:0.8rem;color:#475569;">Moderate poverty (yellow)</span>', unsafe_allow_html=True)
        with col_leg3:
            st.markdown('<span style="color:#d73027;font-weight:700;">■</span> <span style="font-size:0.8rem;color:#475569;">High poverty (red)</span>', unsafe_allow_html=True)
    else:
        st.info("Map unavailable — could not load boundary data. Check your internet connection and restart the app.")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<div class="section-header">Regional Ranking — {year_label}</div>', unsafe_allow_html=True)

    bar_df = rdf[rdf[selected_year].notna()].sort_values(selected_year, ascending=True).copy()
    bar_df["label"] = bar_df[selected_year].map(lambda x: f"{x:.1f}%")

    fig_bar = px.bar(
        bar_df,
        x=selected_year,
        y="region_code",
        orientation="h",
        color=selected_year,
        color_continuous_scale=[
            [0.0, "#1a9850"], [0.4, "#fee08b"], [0.7, "#fc8d59"], [1.0, "#d73027"]
        ],
        text="label",
        hover_name="display_name",
        hover_data={selected_year: ":.1f", "island_group": True, "region_code": False, "label": False},
        labels={selected_year: f"Poverty Incidence {year_label} (%)", "region_code": "Region"},
        height=480,
    )
    fig_bar.update_traces(textposition="outside", marker_line_width=0)
    fig_bar.update_layout(
        showlegend=False,
        coloraxis_showscale=False,
        plot_bgcolor="white",
        paper_bgcolor="#f0f4f8",
        font=dict(color="#1e293b"),
        margin=dict(l=10, r=70, t=10, b=10),
        xaxis=dict(
            title=dict(text=f"Poverty Incidence {year_label} (%)", font=dict(color="#1e293b")),
            gridcolor="#e2e8f0",
            tickfont=dict(color="#1e293b"),
        ),
        yaxis=dict(
            title="",
            tickfont=dict(color="#1e293b"),
        ),
    )
    st.plotly_chart(fig_bar, use_container_width=True, theme=None)

# ─────────────────────────────────────────────────────────────────────────────
# TAB 2 – Regional Analysis
# ─────────────────────────────────────────────────────────────────────────────
with tab2:
    st.markdown('<div class="section-header">Island Group Comparison</div>', unsafe_allow_html=True)

    col_left, col_right = st.columns([6, 4])

    with col_left:
        island_df = pd.DataFrame({
            "Island Group": ["Luzon", "Visayas", "Mindanao"] * 2,
            "Year":         ["2021"] * 3 + ["2023"] * 3,
            "PI (%)":       [15.9, 18.9, 19.9, 15.5, 17.6, 17.6],
        })
        fig_island = px.bar(
            island_df, x="Island Group", y="PI (%)", color="Year",
            barmode="group",
            color_discrete_map={"2021": "#93c5fd", "2023": "#1e3a8a"},
            text_auto=".1f",
            title="Island Group Poverty Incidence: 2021 vs 2023",
            height=380,
        )
        fig_island.update_traces(textposition="outside")
        fig_island.update_layout(
            plot_bgcolor="white", paper_bgcolor="#f0f4f8",
            font=dict(color="#1e293b"),
            margin=dict(l=10, r=10, t=40, b=10),
            yaxis_title="Poverty Incidence (%)",
            xaxis=dict(tickfont=dict(color="#1e293b"), title_font=dict(color="#1e293b")),
            yaxis=dict(tickfont=dict(color="#1e293b"), title_font=dict(color="#1e293b")),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(color="#1e293b")),
            title_font=dict(color="#1e293b"),
        )
        st.plotly_chart(fig_island, use_container_width=True, theme=None)

    with col_right:
        st.markdown('<div class="section-header">Regional Figures</div>', unsafe_allow_html=True)
        table_df = rdf[["region_code", "island_group", "pi_2023", "pi_2021", "pi_change"]].copy()
        table_df.columns = ["Region", "Island Group", "2023 PI %", "2021 PI %", "Change pp"]
        st.dataframe(
            table_df.sort_values("2023 PI %", ascending=False),
            column_config={
                "2023 PI %": st.column_config.ProgressColumn(
                    "2023 PI %", min_value=0, max_value=40, format="%.1f%%"
                ),
                "Change pp": st.column_config.NumberColumn("Change", format="%.1f pp"),
            },
            hide_index=True,
            use_container_width=True,
            height=360,
        )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-header">Regional Progress: 2021 → 2023</div>', unsafe_allow_html=True)

    scatter_rdf = rdf[rdf["pi_2021"].notna() & rdf["pi_2023"].notna()].copy()
    if len(scatter_rdf) > 0:
        ax_max = max(scatter_rdf["pi_2021"].max(), scatter_rdf["pi_2023"].max()) * 1.08
        fig_rscat = px.scatter(
            scatter_rdf,
            x="pi_2021", y="pi_2023",
            text="region_code",
            color="island_group",
            color_discrete_map={"Luzon": "#3b82f6", "Visayas": "#f59e0b", "Mindanao": "#ef4444"},
            hover_name="display_name",
            hover_data={"pi_2021": ":.1f", "pi_2023": ":.1f", "pi_change": ":.1f", "region_code": False},
            labels={
                "pi_2021": "2021 Poverty Incidence (%)",
                "pi_2023": "2023 Poverty Incidence (%)",
                "pi_change": "Change (pp)",
            },
            title="Below the diagonal line = improved from 2021 to 2023",
            height=420,
        )
        fig_rscat.add_shape(
            type="line", x0=0, y0=0, x1=ax_max, y1=ax_max,
            line=dict(color="#94a3b8", dash="dash", width=1.5),
        )
        fig_rscat.update_traces(textposition="top center", marker_size=12)
        fig_rscat.update_layout(
            plot_bgcolor="white", paper_bgcolor="#f0f4f8",
            font=dict(color="#1e293b"),
            margin=dict(l=10, r=10, t=40, b=10),
            xaxis=dict(tickfont=dict(color="#1e293b"), title_font=dict(color="#1e293b"), gridcolor="#e2e8f0"),
            yaxis=dict(tickfont=dict(color="#1e293b"), title_font=dict(color="#1e293b"), gridcolor="#e2e8f0"),
            legend_title="Island Group",
            legend=dict(font=dict(color="#1e293b"), title_font=dict(color="#1e293b")),
            title_font=dict(color="#1e293b", size=14),
        )
        st.plotly_chart(fig_rscat, use_container_width=True, theme=None)

    # Callout highlights
    worst = rdf.nlargest(1, "pi_2023").iloc[0]
    best_non_ncr = rdf[rdf["region_code"] != "NCR"].nsmallest(1, "pi_2023").iloc[0]
    most_improved = rdf.nsmallest(1, "pi_change").iloc[0]

    hi1, hi2, hi3 = st.columns(3)
    with hi1:
        st.error(f"**Highest poverty:** {worst['display_name']} at {worst['pi_2023']:.1f}%")
    with hi2:
        st.success(f"**Lowest outside NCR:** {best_non_ncr['display_name']} at {best_non_ncr['pi_2023']:.1f}%")
    with hi3:
        st.info(f"**Most improved:** {most_improved['display_name']} (−{abs(most_improved['pi_change']):.1f} pp)")

# ─────────────────────────────────────────────────────────────────────────────
# TAB 3 – Municipal Explorer
# ─────────────────────────────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="section-header">Municipal / City Level Data</div>', unsafe_allow_html=True)

    search_col, info_col = st.columns([3, 1])
    with search_col:
        search_text = st.text_input(
            "Search municipality or city",
            placeholder="e.g. Tondo, Davao City, Cotabato...",
        )
    with info_col:
        st.markdown('<br>', unsafe_allow_html=True)
        st.caption(f"Region filter: **{selected_region_code}**")

    # Apply filters
    if selected_region_code == "All Philippines":
        disp = df_muni.copy()
    else:
        disp = df_muni[df_muni["region_province"] == selected_sae_name].copy()

    if search_text.strip():
        disp = disp[disp["municipality_city"].str.contains(search_text.strip(), case=False, na=False)]

    # Summary KPIs
    m1, m2, m3, m4 = st.columns(4)
    valid = disp["pi_2023"].dropna()
    with m1:
        kpi_card("Municipalities shown", f"{len(disp):,}", caption="matching current filters")
    with m2:
        kpi_card("Average PI (2023)", f"{valid.mean():.1f}%" if len(valid) > 0 else "N/A")
    with m3:
        kpi_card("Highest PI (2023)", f"{valid.max():.1f}%" if len(valid) > 0 else "N/A")
    with m4:
        kpi_card("Lowest PI (2023)", f"{valid.min():.1f}%" if len(valid) > 0 else "N/A")

    st.markdown("<br>", unsafe_allow_html=True)

    # Data table
    table_cols = {
        "psgc": "PSGC",
        "municipality_city": "City / Municipality",
        "region_province": "Region / Province",
        "pi_2018": "2018 PI (%)",
        "pi_2021": "2021 PI (%)",
        "pi_2023": "2023 PI (%)",
    }
    show_df = disp[list(table_cols.keys())].rename(columns=table_cols)
    st.dataframe(
        show_df,
        use_container_width=True,
        height=320,
        column_config={
            "2023 PI (%)": st.column_config.ProgressColumn(
                "2023 PI (%)", min_value=0, max_value=60, format="%.2f%%"
            ),
        },
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # Scatter + Top-10 side by side
    scat_col, rank_col = st.columns([6, 4])

    with scat_col:
        st.markdown('<div class="section-header">2021 vs 2023 Scatter</div>', unsafe_allow_html=True)
        scatter_df = disp[["pi_2021", "pi_2023", "municipality_city", "region_province"]].dropna()
        if len(scatter_df) >= 2:
            ax_max = max(scatter_df["pi_2021"].max(), scatter_df["pi_2023"].max()) * 1.08
            fig_mscat = px.scatter(
                scatter_df,
                x="pi_2021", y="pi_2023",
                hover_name="municipality_city",
                hover_data={"region_province": True, "pi_2021": ":.2f", "pi_2023": ":.2f"},
                color="pi_2023",
                color_continuous_scale=[[0, "#1a9850"], [0.5, "#fee08b"], [1, "#d73027"]],
                labels={"pi_2021": "2021 PI (%)", "pi_2023": "2023 PI (%)"},
                opacity=0.65,
                height=380,
            )
            fig_mscat.add_shape(
                type="line", x0=0, y0=0, x1=ax_max, y1=ax_max,
                line=dict(color="#94a3b8", dash="dash", width=1.5),
            )
            fig_mscat.update_layout(
                plot_bgcolor="white", paper_bgcolor="#f0f4f8",
                font=dict(color="#1e293b"),
                margin=dict(l=10, r=10, t=30, b=10),
                coloraxis_showscale=False,
                xaxis=dict(tickfont=dict(color="#1e293b"), title_font=dict(color="#1e293b"), gridcolor="#e2e8f0"),
                yaxis=dict(tickfont=dict(color="#1e293b"), title_font=dict(color="#1e293b"), gridcolor="#e2e8f0"),
                title="Below diagonal = improved",
                title_font=dict(size=12, color="#64748b"),
            )
            st.plotly_chart(fig_mscat, use_container_width=True, theme=None)
        elif len(disp) > 0:
            st.info("Not enough complete 2021+2023 data for scatter plot in this selection.")
        else:
            st.info("No municipalities match the current filters.")

    with rank_col:
        st.markdown('<div class="section-header">Top 10 Highest PI (2023)</div>', unsafe_allow_html=True)
        valid_disp = disp[disp["pi_2023"].notna()]
        worst_10 = valid_disp.nlargest(10, "pi_2023")[["municipality_city", "region_province", "pi_2023"]]
        for _, row in worst_10.iterrows():
            st.markdown(
                f'<span class="hotspot-badge-worst">{row["municipality_city"]} '
                f'<b>{row["pi_2023"]:.1f}%</b></span>',
                unsafe_allow_html=True,
            )

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="section-header">Top 10 Lowest PI (2023)</div>', unsafe_allow_html=True)
        best_10 = valid_disp.nsmallest(10, "pi_2023")[["municipality_city", "region_province", "pi_2023"]]
        for _, row in best_10.iterrows():
            st.markdown(
                f'<span class="hotspot-badge-best">{row["municipality_city"]} '
                f'<b>{row["pi_2023"]:.1f}%</b></span>',
                unsafe_allow_html=True,
            )

# ─────────────────────────────────────────────────────────────────────────────
# TAB 4 – About
# ─────────────────────────────────────────────────────────────────────────────
with tab4:
    c_def, c_src = st.columns([1, 1])

    with c_def:
        st.markdown('<div class="section-header">Definitions</div>', unsafe_allow_html=True)
        st.markdown("""
**Poverty Incidence**
The proportion of families (or individuals) whose income falls below the poverty threshold. Expressed as a percentage of the total population.

**Poverty Threshold**
The minimum monthly income required for a family of five to meet both basic food and non-food needs. The 2023 national average is **₱13,873/month**.

**Food Threshold**
The minimum monthly income required for a family of five to meet only basic nutritional requirements. The 2023 national average is **₱9,581/month**.

**Subsistence Incidence**
The proportion of families whose income falls below the food threshold — unable to meet even basic caloric needs.

**Small Area Estimates (SAE)**
Municipal and city-level poverty estimates produced using the Census Empirical Best/Bayes (CEBB) method, combining survey and census data to produce reliable local-level estimates.
        """)

    with c_src:
        st.markdown('<div class="section-header">Data Sources & Notes</div>', unsafe_allow_html=True)
        st.markdown("""
**Primary Sources**
- Philippine Statistics Authority (PSA) — *Preliminary Full Year 2023 Poverty Statistics*, released 2024
- PSA — *2021 City and Municipal Level Poverty Estimates*, released 2024 (SAE methodology)

**Data Coverage**
- Regional data: 18 regions, 2023 Full Year estimates
- Municipal data: 1,647 cities and municipalities, 2018/2021/2023 SAE

**Limitations**
- 2023 figures are **preliminary** and subject to revision
- SAE estimates carry confidence intervals not shown in this dashboard
- Select municipalities (e.g., Kalayaan Island Group) have no SAE due to survey coverage constraints
- NIR (Negros Island Region) is a statistical region for PSA purposes

**Map Boundaries**
- Administrative boundaries from faeldon/philippines-json-maps (2019 PSGC reference)

**Citation**
> Philippine Statistics Authority. (2024). *Preliminary 2023 Full Year Official Poverty Statistics of the Philippines*. PSA, Quezon City.
        """)

    st.markdown("---")
    st.caption("Dashboard developed for NAPC Research Analysis | Data: PSA 2023/2021")
