import streamlit as st
from utils import load_data, kpis

df = load_data()
period = f"{df['order_year'].min()}–{df['order_year'].max()}"

discounted = df[df['discount'] > 0]
full_price = df[df['discount'] == 0]

disc, full, total = kpis(discounted), kpis(full_price), kpis(df)

share_discounted = disc['sales'] / total['sales']
margin_gap = (disc['margin'] - full['margin']) * 100          
loss_lines = len(df[df['profit'] < 0])

st.title('How do discounts affect profit?')
st.caption(f'All Superstore order lines, {period}. Discounted = any line with a discount above 0.')

c1, c2, c3 = st.columns(3)
c1.metric('Sales sold at a discount', f'{share_discounted:.0%}', border=True, height='stretch')

c2.metric('Margin on discounted lines', f"{disc['margin']:.1%}", f'{margin_gap:+.1f} pts vs full price',
          delta_color='blue' if margin_gap >= 0 else 'orange', border=True, height='stretch')
c3.metric('Loss-making order lines', f'{loss_lines:,} of {len(df):,}', border=True, height='stretch')