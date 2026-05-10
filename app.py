import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import time

st.set_page_config(page_title="Hibrit Veri Borsa", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    /* Metrik kutuları ve yazılarını görünür yap */
    [data-testid="stMetricLabel"] { color: #8892b0 !important; font-size: 16px !important; }
    [data-testid="stMetricValue"] { color: #ffffff !important; font-size: 30px !important; font-weight: bold !important; }
    .stMetric { background-color: #161b22; border: 1px solid #64ffda; padding: 20px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
    </style>
    """, unsafe_allow_html=True)

@st.cache_data
def load_data():
    df = pd.read_csv("sunum_verisi.csv")
    return df

df = load_data()

with st.sidebar:
    st.title("⚙️ Strateji Ayarları")
    conf_threshold = st.slider("Minimum Güven Eşiği (%)", 58, 80, 63) / 100
    st.divider()
    sim_speed = st.slider("Simülasyon Hızı", 0.5, 3.0, 1.5)

st.title("📊 Hibrit Veri Analizi ile Borsa Tahmin Test Arayüzü")

m1, m2, m3, m4 = st.columns(4)
total_spot, win_spot, loss_spot, rate_spot = m1.empty(), m2.empty(), m3.empty(), m4.empty()

col_left, col_right = st.columns([2, 1])
with col_left:
    chart_spot = st.empty()
    table_spot = st.empty()

with col_right:
    st.markdown("### 🤖 Model Kararı")
    decision_spot = st.empty()

if st.button("▶️ Testi Başlat"):
    wins, losses = 0, 0
    trade_history = []
    
    # Terminalden gelen veriyi filtrele
    filtered_df = df[df['confidence'] >= conf_threshold].reset_index()

    for i in range(len(filtered_df)):
        row = filtered_df.iloc[i]
        outcome = row['status'] # <--- TERMİNALDEN GELEN GERÇEK SONUÇ

        if outcome == "✅ KAR": wins += 1
        elif outcome == "❌ STOP": losses += 1

        total_trades = wins + losses
        win_rate = (wins / total_trades * 100) if total_trades > 0 else 0
        
        total_spot.metric("Toplam İşlem", total_trades)
        win_spot.metric("Başarılı", wins)
        loss_spot.metric("Zarar", losses)
        rate_spot.metric("Başarı Oranı", f"%{win_rate:.1f}")

        trade_history.insert(0, {"Zaman": row['timestamp'], "Yön": row['direction'], "Güven": f"%{row['confidence']*100:.1f}", "Sonuç": outcome})

        fig = go.Figure(data=[go.Candlestick(x=filtered_df['timestamp'][:i+1], open=filtered_df['close'][:i+1], high=filtered_df['high'][:i+1], low=filtered_df['low'][:i+1], close=filtered_df['close'][:i+1])])
        fig.update_layout(template="plotly_dark", height=400, margin=dict(l=0,r=0,b=0,t=0), xaxis_rangeslider_visible=False)
        chart_spot.plotly_chart(fig, use_container_width=True)
        table_spot.table(pd.DataFrame(trade_history).head(5))
        
        color = "#3fb950" if outcome == "✅ KAR" else "#f85149"
        decision_spot.markdown(f"""
            <div style="padding:20px; border-radius:10px; border: 2px solid {color}; text-align:center; background:#161b22;">
                <h3 style="color:{color}; margin:0;">{row['direction']} SİNYALİ</h3>
                <h1 style="margin:10px 0; color:white;">{outcome}</h1>
                <p style="color:#8892b0;">Confidence: %{row['confidence']*100:.1f}</p>
            </div>
            """, unsafe_allow_html=True)
        time.sleep(1 / sim_speed)
    st.balloons()