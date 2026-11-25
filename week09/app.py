#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 19:33:35 2026

@author: dina.deifallah
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path


# Page configuration, title and data source
st.set_page_config(page_title="World Happiness Report", page_icon="🌐", layout='wide')
st.title("🌍 World Happiness Dashboard")
st.caption("Source: World Happiness Report 2023 | Kaggle")

# Data Ingestion
DATA = Path(__file__).parent.parent / "data" / "world_happiness_2023.csv"
df = pd.read_csv(DATA)

df.columns = ['Country','Region','Score','GDP','Social_Support',
              'Life_Expectancy','Freedom','Generosity','Corruption']

# Side bar filters
with st.sidebar:
    st.header("Filters")
    regions = ['All Regions'] + sorted(df['Region'].unique().tolist())
    selected_region = st.selectbox("Region", regions)
    top_n = st.slider("Show top N", 5, 25, 15)
    

# filter data by region and top_n
filtered = df if selected_region == 'All Regions' else df[df['Region'] == selected_region]
top = filtered.nlargest(top_n, 'Score').sort_values('Score')

# KPI row 
col1, col2, col3 = st.columns(3)
col1.metric("Countries", len(filtered))
col2.metric("Avg Score", f"{filtered['Score'].mean():.2f}",
            f"{filtered['Score'].mean()-df['Score'].mean():+.2f} vs global")
col3.metric("Happiest", filtered.nlargest(1,'Score')['Country'].values[0])

st.divider()

# create top bar chart
fig = px.bar(top, x='Score', y='Country', orientation='h',
             labels={'Score': 'Happiness Score (0–10)', 'Country': ''},
             template='plotly_white', title=f'Happiest {top_n} Countries in 2023 - {selected_region}')

fig.update_layout(title_font=dict(family='Arial', size=13, color='slategrey'),
                  xaxis=dict(range=[0, 8.0]))


st.plotly_chart(fig, width='stretch', height=600) 


st.divider()

# ── New chart: happiness vs world average (diverging scale) ──────────────────
world_avg = df['Score'].mean()
filtered = filtered.copy()
filtered['Score_vs_average'] = filtered['Score'] - world_avg   # positive = above, negative = below

fig2 = px.choropleth(
    filtered,
    locations='Country',
    locationmode='country names',
    color='Score_vs_average',
    color_continuous_scale='RdBu',          # diverging: red = below avg, blue = above
    color_continuous_midpoint=0,            # white at zero = world average
    hover_name='Country',
    hover_data={'Score': ':.2f', 'Score_vs_average': ':.2f', 'Country': False},
    labels={'Score_vs_average': 'vs World Avg'},
    fitbounds='locations',                  # zoom to the selected countries
    template='plotly_white',
    title=f'Happiness vs World Average - {selected_region}'
)

fig2.update_layout(
    title_font=dict(family='Arial', size=13, color='slategrey'),
    geo=dict(showframe=False),
    coloraxis_colorbar=dict(title='vs Average', thickness=15, len=1),
)

# Label the midpoint
fig2.add_annotation(
    text=f'White = world average ({world_avg:.2f})',
    xref='paper', yref='paper', x=0, y=0,
    showarrow=False, xanchor='left',
    font=dict(color='grey', size=12),
    bgcolor='white', bordercolor='grey', borderwidth=1, borderpad=4
)

st.plotly_chart(fig2, width='stretch', height=600)

st.divider()
st.caption("Built with Streamlit + Plotly")