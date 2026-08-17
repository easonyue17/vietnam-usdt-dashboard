import streamlit as st
import requests
import pandas as pd

st.set_page_config(
    page_title="Vietnam USDT Dashboard",
    layout="wide"
)

# ----------------------------------------
# FX
# ----------------------------------------

@st.cache_data(ttl=300)
def get_usdvnd():

    try:

        r = requests.get(
            "https://open.er-api.com/v6/latest/USD"
        )

        return float(
            r.json()["rates"]["VND"]
        )

    except:

        return None


# ----------------------------------------
# Binance P2P
# ----------------------------------------

@st.cache_data(ttl=60)
def get_ads(side):

    url = (
        "https://p2p.binance.com/"
        "bapi/c2c/v2/friendly/c2c/adv/search"
    )

    payload = {
        "asset": "USDT",
        "fiat": "VND",
        "tradeType": side,
        "page": 1,
        "rows": 50
    }

    r = requests.post(
        url,
        json=payload,
        timeout=20
    )

    data = r.json()["data"]

    ads = []

    for row in data:

        ads.append({
            "price": float(
                row["adv"]["price"]
            ),
            "amount": float(
                row["adv"]["surplusAmount"]
            )
        })

    return ads


# ----------------------------------------
# VWAP
# ----------------------------------------

def calculate_vwap(
        ads,
        target_size):

    remain = target_size

    total_notional = 0

    for ad in ads:

        qty = min(
            remain,
            ad["amount"]
        )

        total_notional += (
            qty *
            ad["price"]
        )

        remain -= qty

        if remain <= 0:
            break

    filled = target_size - remain

    if filled <= 0:
        return None

    return round(
        total_notional / filled,
        2
    )


# ----------------------------------------
# DATA
# ----------------------------------------

buy_ads = get_ads("BUY")
sell_ads = get_ads("SELL")

usdvnd = get_usdvnd()

top_buy = buy_ads[0]["price"]
top_sell = sell_ads[0]["price"]

buy_liquidity = sum(
    ad["amount"]
    for ad in buy_ads
)

sell_liquidity = sum(
    ad["amount"]
    for ad in sell_ads
)

sizes = [
    10000,
    50000,
    100000,
    300000,
    500000
]

buy_vwaps = [
    calculate_vwap(
        buy_ads,
        size
    )
    for size in sizes
]

sell_vwaps = [
    calculate_vwap(
        sell_ads,
        size
    )
    for size in sizes
]

mid_price = (
    top_buy +
    top_sell
) / 2

premium = round(
    (
        mid_price /
        usdvnd
        - 1
    ) * 100,
    2
)

benchmark_300k = round(
    (
        buy_vwaps[3]
        +
        sell_vwaps[3]
    ) / 2,
    2
)

benchmark_500k = round(
    (
        buy_vwaps[4]
        +
        sell_vwaps[4]
    ) / 2,
    2
)

# ----------------------------------------
# HEADER
# ----------------------------------------

st.title(
    "🇻🇳 Vietnam USDT/VND Dashboard"
)

st.caption(
    "Binance P2P Benchmark"
)

# ----------------------------------------
# KPI
# ----------------------------------------

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "USD/VND",
    f"{usdvnd:,.0f}"
)

c2.metric(
    "Best Buy",
    f"{top_buy:,.0f}"
)

c3.metric(
    "Best Sell",
    f"{top_sell:,.0f}"
)

c4.metric(
    "Premium",
    f"{premium}%"
)

# ----------------------------------------
# OTC BENCHMARK
# ----------------------------------------

st.subheader(
    "OTC Benchmark"
)

b1, b2 = st.columns(2)

b1.metric(
    "300K Benchmark",
    f"{benchmark_300k:,.0f}"
)

b2.metric(
    "500K Benchmark",
    f"{benchmark_500k:,.0f}"
)

# ----------------------------------------
# LIQUIDITY
# ----------------------------------------

st.subheader(
    "Liquidity"
)

l1, l2 = st.columns(2)

l1.metric(
    "Buy Side Liquidity",
    f"{buy_liquidity:,.0f} USDT"
)

l2.metric(
    "Sell Side Liquidity",
    f"{sell_liquidity:,.0f} USDT"
)

# ----------------------------------------
# VWAP TABLES
# ----------------------------------------

buy_df = pd.DataFrame({
    "Size": [
        "10K",
        "50K",
        "100K",
        "300K",
        "500K"
    ],
    "Buy VWAP": buy_vwaps
})

sell_df = pd.DataFrame({
    "Size": [
        "10K",
        "50K",
        "100K",
        "300K",
        "500K"
    ],
    "Sell VWAP": sell_vwaps
})

col1, col2 = st.columns(2)

with col1:

    st.subheader(
        "Buy Side VWAP"
    )

    st.dataframe(
        buy_df,
        use_container_width=True
    )

with col2:

    st.subheader(
        "Sell Side VWAP"
    )

    st.dataframe(
        sell_df,
        use_container_width=True
    )

# ----------------------------------------
# NOTES
# ----------------------------------------

st.subheader(
    "Benchmark Methodology"
)

st.markdown("""
**Benchmark Formula**

300K Benchmark

(Buy VWAP 300K + Sell VWAP 300K) / 2

500K Benchmark

(Buy VWAP 500K + Sell VWAP 500K) / 2

Premium Formula

USDT/VND ÷ USD/VND - 1
""")
