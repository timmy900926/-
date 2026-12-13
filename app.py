import pandas as pd
import plotly.express as px
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="宏觀輪動 × 質押槓桿戰情室", layout="wide")
st.title("🧭 大宗商品全產業鏈輪動 × 個人資產配置儀表板")
st.caption(
    "適用架構：00662 + 2330 (80%) / 短債現金 (20%) | 質押區間 1.2x–1.4x | OTM"
    " Put 收租與左側 CTA 控管"
)

# 完整對應兩段順口溜的 18 個環節（使用流動性佳之美股 ETF 作為代理指標）
RHYME_CHAIN = [
    # --- 上篇：交易員資金輪動 ---
    ("1. 貴金屬起手", "先漲黃金", "黃金 (GLD)", "GLD"),
    ("1. 貴金屬起手", "後起白銀", "白銀 (SLV)", "SLV"),
    ("2. 基本與小金屬", "銅來飛起", "銅 (CPER)", "CPER"),
    ("2. 基本與小金屬", "鋁來接棒", "基本金屬-鋁鋅銅 (DBB)", "DBB"),
    ("2. 基本與小金屬", "鋅鉛鎳鉑小金屬跟", "鎳/電池金屬 (NIKL)", "NIKL"),
    ("2. 基本與小金屬", "鋅鉛鎳鉑小金屬跟", "鉑金 (PPLT)", "PPLT"),
    ("3. 能源與見頂訊號", "原油上行", "WTI原油 (USO)", "USO"),
    ("3. 能源與見頂訊號", "燃氣跟上", "天然氣 (UNG)", "UNG"),
    ("3. 能源與見頂訊號", "煤炭既動 令起不牢", "煤炭能源 (ARCH)", "ARCH"),
    ("4. 農糧收官", "莫看天氣 農糧結尾", "綜合農產品 (DBA)", "DBA"),
    ("4. 農糧收官", "玉米壓軸", "玉米 (CORN)", "CORN"),
    ("4. 農糧收官", "大豆收官", "大豆 (SOYB)", "SOYB"),
    # --- 下篇：產業鏈成本傳導 ---
    ("5. 化工與加工傳導", "化工化肥來登場", "全球農業化工化肥 (MOO)", "MOO"),
    ("5. 化工與加工傳導", "化工化肥來登場", "基礎原物料化工 (XLB)", "XLB"),
    ("5. 化工與加工傳導", "糧油蛋奶跟著漲", "畜牧與糧油 (COW)", "COW"),
    ("5. 化工與加工傳導", "橡膠加工順勢強", "全球林業與橡膠材料 (WOOD)", "WOOD"),
    ("6. 公用與終端消費", "燃氣電力接力扛", "美國公用事業電力 (XLU)", "XLU"),
    ("6. 公用與終端消費", "食品消費最後上", "必需消費品龍頭 (XLP)", "XLP"),
]


@st.cache_data(ttl=3600)
def load_macro_data():
  tickers = list(set([item[3] for item in RHYME_CHAIN]))
  df = yf.download(tickers, period="6mo", progress=False)["Close"]

  rows = []
  for stage, lyric, name, ticker in RHYME_CHAIN:
    s = df[ticker].dropna()
    if len(s) < 61:
      continue
    curr = s.iloc[-1]
    r5 = (curr / s.iloc[-6] - 1) * 100
    r20 = (curr / s.iloc[-21] - 1) * 100
    r60 = (curr / s.iloc[-61] - 1) * 100
    rows.append({
        "階段": stage,
        "口訣對應": lyric,
        "指標商品": name,
        "代碼": ticker,
        "現價": round(curr, 2),
        "近5日 (%)": round(r5, 2),
        "近20日 (%)": round(r20, 2),
        "近60日 (%)": round(r60, 2),
    })
  return pd.DataFrame(rows), df


with st.spinner("同步全球全產業鏈商品報價中..."):
  data_df, prices = load_macro_data()

# --- 頂部個人化決策儀表板 ---
st.subheader("🎯 個人部位風控建議（即時運算）")
c1, c2, c3, c4 = st.columns(4)

# 1. 計算上半場 (金銀銅) vs 下半場 (煤炭農糧消費) 動能差
early_mom = data_df[
    data_df["階段"].str.contains("1. 貴金屬|2. 基本與小金屬")
]["近20日 (%)"].mean()
late_mom = data_df[
    data_df["階段"].str.contains("3. 能源|4. 農糧|6. 公用")
]["近20日 (%)"].mean()
coal_mom = data_df[data_df["代碼"] == "ARCH"]["近20日 (%)"].values[0]

# 2. 建議質押槓桿倍率
if coal_mom > 10 or late_mom > 6:
  lev_advice = "1.20x（防守下限）"
  lev_note = "煤炭/下游通膨動能過熱，嚴控維持率"
  lev_color = "inverse"
elif early_mom > 3 and late_mom < 3:
  lev_advice = "1.35x – 1.40x（積極區間）"
  lev_note = "資金集中金銀銅，科技股順風期"
  lev_color = "normal"
else:
  lev_advice = "1.25x – 1.30x（中性配置）"
  lev_note = "輪動過渡期，維持 80/20 紀律"
  lev_color = "off"

c1.metric("建議質押槓桿水位", lev_advice, lev_note, delta_color=lev_color)

# 3. 賣 OTM Put 風險燈號
if coal_mom > 10 or late_mom > 6:
  put_advice = "🔴 暫停新開倉 / 退至極深價外"
  put_note = "防範通膨引發殺估值急跌"
elif early_mom > 0:
  put_advice = "🟢 正常執行 OTM Put 收租"
  put_note = "波動率溫和，權利金勝率高"
else:
  put_advice = "🟡 縮減口數 / 留意 CTA 訊號"
  put_note = "商品全面走弱，觀察是否轉衰退"

c2.metric("台指期 OTM Put 策略", put_advice, put_note)

# 4. 銅金比（檢驗科技與半導體景氣底氣）
cg = prices["CPER"].iloc[-1] / prices["GLD"].iloc[-1]
cg_20 = prices["CPER"].iloc[-21] / prices["GLD"].iloc[-21]
c3.metric(
    "銅金比 (景氣 vs 避險)",
    f"{cg:.4f}",
    f"{(cg/cg_20 - 1)*100:.2f}% (20日)",
    help="上升代表製造業與 AI 硬體需求強勁，支撐 2330 基本面",
)

# 5. 「煤炭既動，令起不牢」警報器
c4.metric(
    "煤炭動能警報 (ARCH 20日)",
    f"{coal_mom:.2f}%",
    "觸發緊縮警戒 (>10%)" if coal_mom > 10 else "尚未失控",
    delta_color="inverse" if coal_mom > 10 else "normal",
)

st.divider()

# --- 主視覺：全產業鏈 18 節點輪動瀑布圖 ---
timeframe = st.radio(
    "切換觀察時間維度：",
    ["近20日 (%) — 短期資金輪動", "近60日 (%) — 季度通膨傳導", "近5日 (%) — 本週最新變化"],
    horizontal=True,
)
col_name = timeframe.split(" ")[0]

data_df["Y軸標籤"] = data_df["口訣對應"] + " ｜ " + data_df["指標商品"]

fig = px.bar(
    data_df,
    x=col_name,
    y="Y軸標籤",
    color="階段",
    orientation="h",
    text=col_name,
    title=f"全產業鏈 18 節點輪動分佈（{col_name}）",
    height=680,
)
fig.update_yaxes(autorange="reversed")  # 嚴格保持口訣由上而下的順序
fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
fig.update_layout(xaxis_title="報酬率 (%)", yaxis_title="")
st.plotly_chart(fig, use_container_width=True)

# --- 底部完整對照表 ---
with st.expander("展開完整 18 節點報價明細表"):
  st.dataframe(
      data_df[[
          "階段",
          "口訣對應",
          "指標商品",
          "代碼",
          "現價",
          "近5日 (%)",
          "近20日 (%)",
          "近60日 (%)",
      ]],
      use_container_width=True,
      hide_index=True,
  )