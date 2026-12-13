import pandas as pd
import plotly.express as px
import streamlit as st
import yfinance as yf

# 1. 頁面設定
st.set_page_config(
    page_title="大宗商品全產業鏈輪動監控系統",
    page_icon="📊",
    layout="wide",
)

st.title("📊 大宗商品全產業鏈輪動監控系統")
st.caption(
    "宏觀定價邏輯：流動性與避險（貴金屬） ➔ 製造業週期（基本/小金屬） ➔"
    " 通膨擴散（能源） ➔ 成本傳導與末端（農糧/化工/公用/消費）"
)

# 2. 完整順口溜獨立文字區（加上適當標點符號，雙欄對照）
with st.expander(
    "📜 大宗商品全產業鏈輪動口訣（點擊展開／收合）", expanded=True
):
  rhyme_col1, rhyme_col2 = st.columns(2)
  with rhyme_col1:
    st.markdown("""
            **【上篇：交易員資金輪動序列】**
            > 先漲黃金，後起白銀；  
            > 銅來飛起，鋁來接棒；  
            > 鋅鉛鎳鉑，小金屬跟。  
            > 原油上行，燃氣跟上；  
            > 煤炭既動，令起不牢。  
            > 莫看天氣，農糧結尾；  
            > 玉米壓軸，大豆收官。
            """)
  with rhyme_col2:
    st.markdown("""
            **【下篇：PPI 向 CPI 成本傳導序列】**
            > 石油漲完煤炭漲，  
            > 化工化肥來登場；  
            > 糧油蛋奶跟著漲，  
            > 橡膠加工順勢強；  
            > 燃氣電力接力扛，  
            > 食品消費最後上。
            """)

st.divider()

# 3. 追蹤標的清單（嚴格維持由上而下的產業鏈傳導順序，移除口訣標籤欄位）
COMMODITY_CHAIN = [
    # --- 1. 貴金屬 ---
    ("1. 貴金屬（流動性與避險）", "黃金 (GLD)", "GLD"),
    ("1. 貴金屬（流動性與避險）", "白銀 (SLV)", "SLV"),
    # --- 2. 基本與小金屬 ---
    ("2. 工業與小金屬（製造業週期）", "精銅 (CPER)", "CPER"),
    ("2. 工業與小金屬（製造業週期）", "基本金屬-鋁鋅銅 (DBB)", "DBB"),
    ("2. 工業與小金屬（製造業週期）", "鎳與電池金屬 (NIKL)", "NIKL"),
    ("2. 工業與小金屬（製造業週期）", "鉑金 (PPLT)", "PPLT"),
    # --- 3. 能源 ---
    ("3. 能源鏈（總需求與通膨擴散）", "WTI原油 (USO)", "USO"),
    ("3. 能源鏈（總需求與通膨擴散）", "天然氣 (UNG)", "UNG"),
    ("3. 能源鏈（總需求與通膨擴散）", "煤炭能源 (BTU)", "BTU"),
    # --- 4. 農糧 ---
    ("4. 農糧鏈（週期末端與替代效應）", "綜合農產品 (DBA)", "DBA"),
    ("4. 農糧鏈（週期末端與替代效應）", "玉米 (CORN)", "CORN"),
    ("4. 農糧鏈（週期末端與替代效應）", "大豆 (SOYB)", "SOYB"),
    # --- 5. 中游化工與加工 ---
    ("5. 中游原料傳導（PPI 擴散）", "農業化工與化肥 (MOO)", "MOO"),
    ("5. 中游原料傳導（PPI 擴散）", "基礎材料與化工 (XLB)", "XLB"),
    ("5. 中游原料傳導（PPI 擴散）", "畜牧與糧油 (COW)", "COW"),
    ("5. 中游原料傳導（PPI 擴散）", "林業與工業材料 (WOOD)", "WOOD"),
    # --- 6. 公用與終端消費 ---
    (
        "6. 公用事業與終端消費（CPI 落後反映）",
        "公用事業電力燃氣 (XLU)",
        "XLU",
    ),
    ("6. 公用事業與終端消費（CPI 落後反映）", "必需消費與食品 (XLP)", "XLP"),
]


@st.cache_data(ttl=3600)
def fetch_market_data():
  tickers = list(set([item[2] for item in COMMODITY_CHAIN]))
  raw = yf.download(tickers, period="6mo", progress=False)["Close"]

  records = []
  for stage, name, ticker in COMMODITY_CHAIN:
    if ticker not in raw.columns:
      continue
    s = raw[ticker].dropna()
    if len(s) < 61:
      continue
    curr = float(s.iloc[-1])
    r5 = (curr / float(s.iloc[-6]) - 1) * 100
    r20 = (curr / float(s.iloc[-21]) - 1) * 100
    r60 = (curr / float(s.iloc[-61]) - 1) * 100
    records.append({
        "產業鏈階段": stage,
        "追蹤標的": name,
        "代碼": ticker,
        "最新報價": round(curr, 2),
        "近5日 (%)": round(r5, 2),
        "近20日 (%)": round(r20, 2),
        "近60日 (%)": round(r60, 2),
    })
  return pd.DataFrame(records), raw


with st.spinner("正在同步全球大宗商品與產業鏈報價..."):
  df_chain, raw_prices = fetch_market_data()

if df_chain.empty:
  st.error("目前無法取得 Yahoo Finance 報價資料，請稍後重新整理頁面。")
  st.stop()


def get_metric_val(ticker, col_name):
  sub = df_chain[df_chain["代碼"] == ticker]
  return float(sub[col_name].values[0]) if not sub.empty else 0.0


# 4. 頂部四大宏觀交叉指標儀表
st.subheader("🧭 宏觀週期與跨市場比率監控")
col1, col2, col3, col4 = st.columns(4)

if "GLD" in raw_prices.columns and "SLV" in raw_prices.columns:
  gs_now = float(
      raw_prices["GLD"].dropna().iloc[-1] / raw_prices["SLV"].dropna().iloc[-1]
  )
  gs_20d = float(
      raw_prices["GLD"].dropna().iloc[-21]
      / raw_prices["SLV"].dropna().iloc[-21]
  )
  col1.metric(
      label="金銀比 (GLD / SLV)",
      value=f"{gs_now:.2f}",
      delta=f"{gs_now - gs_20d:+.2f} (20日變化)",
      delta_color="inverse",
      help=(
          "比值下降代表白銀漲幅超越黃金，資金從純避險轉向通膨與工業屬性擴散"
      ),
  )

if "CPER" in raw_prices.columns and "GLD" in raw_prices.columns:
  cg_now = float(
      raw_prices["CPER"].dropna().iloc[-1] / raw_prices["GLD"].dropna().iloc[-1]
  )
  cg_20d = float(
      raw_prices["CPER"].dropna().iloc[-21]
      / raw_prices["GLD"].dropna().iloc[-21]
  )
  cg_pct = (cg_now / cg_20d - 1) * 100
  col2.metric(
      label="銅金比 (CPER / GLD)",
      value=f"{cg_now:.4f}",
      delta=f"{cg_pct:+.2f}% (20日)",
      help="比值上升代表實體製造業需求與利率預期轉強；下降代表避險主導",
  )

coal_20d = get_metric_val("BTU", "近20日 (%)")
col3.metric(
    label="煤炭動能指標 (BTU 20日)",
    value=f"{coal_20d:+.2f}%",
    delta="觸發緊縮警戒 (>10%)" if coal_20d > 10 else "尚未過熱",
    delta_color="inverse" if coal_20d > 10 else "normal",
    help=(
        "煤炭屬於基礎能源底線，若短期急漲代表通膨全面失控，貨幣或行政緊縮隨時介入"
    ),
)

stage_perf = df_chain.groupby("產業鏈階段")["近20日 (%)"].mean()
leading_stage = stage_perf.idxmax()
leading_val = stage_perf.max()
col4.metric(
    label="近20日領漲產業鏈階段",
    value=leading_stage.split("（")[0],
    delta=f"板塊均漲 {leading_val:+.2f}%",
    help="顯示目前市場動能最強的產業鏈區段，用以定位宏觀時鐘所處位置",
)

st.divider()

# 5. 主視覺：全產業鏈動能分佈圖（乾淨版 Y 軸標籤）
left_ctrl, right_ctrl = st.columns([2, 1])
with left_ctrl:
  period_choice = st.radio(
      "選擇動能觀察週期：",
      ["近20日 (%)", "近60日 (%)", "近5日 (%)"],
      horizontal=True,
  )
with right_ctrl:
  show_table = st.checkbox("同步展開下方數據明細表", value=True)

fig = px.bar(
    df_chain,
    x=period_choice,
    y="追蹤標的",
    color="產業鏈階段",
    orientation="h",
    text=period_choice,
    title=f"全產業鏈動能分佈圖 — {period_choice}",
    height=700,
    color_discrete_sequence=px.colors.qualitative.Set2,
)

fig.update_yaxes(autorange="reversed")
fig.update_traces(
    texttemplate="%{text:+.1f}%", textposition="outside", cliponaxis=False
)
fig.update_layout(
    xaxis_title="區間報酬率 (%)",
    yaxis_title="",
    legend_title="產業鏈輪動階段",
    margin=dict(l=10, r=40, t=50, b=20),
    hovermode="y unified",
)
fig.add_vline(x=0, line_width=1, line_dash="dash", line_color="gray")

st.plotly_chart(fig, use_container_width=True)

# 6. 下方結構化數據總表（移除口訣節點欄位）
if show_table:
  st.subheader("📋 全產業鏈定量數據總表")
  display_cols = [
      "產業鏈階段",
      "追蹤標的",
      "代碼",
      "最新報價",
      "近5日 (%)",
      "近20日 (%)",
      "近60日 (%)",
  ]
  st.dataframe(df_chain[display_cols], use_container_width=True, hide_index=True)