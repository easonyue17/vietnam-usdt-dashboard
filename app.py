import streamlit as st
import requests
import pandas as pd

st.set_page_config(
    page_title="Vietnam USDT Dashboard",
    layout="wide"
)

# =========================
# USD/VND
# =========================

@st.cache_data(ttl=300)
def get_usdvnd():

    try:

        r = requests.get(
            "https://open.er-api.com/v6/latest/USD",
            timeout=15
        )

        data = r.json()

        return float(
            data["rates"]["VND"]
        )

    except:

        return None


# =========================
# Binance P2P
# =========================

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

    headers = {
        "User-Agent":
        "Mozilla/5.0"
    }

    try:

        r = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=20
        )

        result = r.json()

        if "data" not in result:
            return []

        ads = []

        for row in result["data"]:

            try:

                ads.append({
                    "price":
                    float(
                        row["adv"]["price"]
                    ),

                    "amount":
                    float(
                        row["adv"][
                            "surplusAmount"
                        ]
                    )
                })

            except:
                pass

        return ads

    except:
        return []


# =========================
# VWAP
# =========================

def calculate_vwap(
        ads,
        target_size):

    remain = target_size

    notional = 0

    for ad in ads:

        qty = min(
            remain,
            ad["amount"]
        )

        notional += (
            qty *
            ad["price"]
        )

        remain -= qty

        if remain <= 0:
            break

    filled = target_size - remain

    if filled == 0:
        return None

    return round(
        notional / filled,
        2
    )


# =========================
# DATA
# =========================

buy_ads = get_ads("BUY")
sell_ads = get_ads("SELL")

if len(buy_ads) == 0:
    st.error(
        "Unable to load Binance BUY data"
    )
    st.stop()

if len(sell_ads) == 0:
    st.error(
        "Unable to load Binance SELL data"
    )
    st.stop()

usdvnd = get_usdvnd()

sizes = [
    10000,
    50000,
    100000,
    300000,
    500000
]

buy_vwaps = []

for size in sizes:

    buy_vwaps.append(
        calculate_vwap(
            buy_ads,
            size
        )
    )

sell_vwaps = []

for size in sizes:

    sell_vwaps.append(
        calculate_vwap(
            sell_ads,
            size
        )
    )

top_buy = buy_ads[0]["price"]
top_sell = sell_ads[0]["price"]

buy_liquidity = sum(
    x["amount"]
    for x in buy_ads
)

sell_liquidity = sum(
    x["amount"]
    for x in sell_ads
)

mid_price = (
    top_buy +
    top_sell
) / 2

premium = None

if usdvnd:

    premium = round(
        (
            mid_price
            / usdvnd
            - 1
        ) * 100,
        2
    )

# =========================
# UI
# =========================

st.title(
    "🇻🇳 Vietnam USDT/VND Dashboard"
)

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "USD/VND",
    f"{usdvnd:,.0f}"
)

k2.metric(
    "Best Buy",
    f"{top_buy:,.0f}"
)

k3.metric(
    "Best Sell",
    f"{top_sell:,.0f}"
)

k4.metric(
    "Premium %",
    f"{premium:.2f}%"
)

# =========================
# Liquidity
# =========================

st.subheader(
    "Liquidity"
)

l1, l2 = st.columns(2)

l1.metric(
    "Buy Liquidity",
    f"{buy_liquidity:,.0f}"
)

l2.metric(
    "Sell Liquidity",
    f"{sell_liquidity:,.0f}"
)

# =========================
# VWAP
# =========================

st.subheader(
    "Buy VWAP"
)

buy_df = pd.DataFrame({
    "Size":[
        "10K",
        "50K",
        "100K",
        "300K",
        "500K"
    ],
    "VWAP":buy_vwaps
})

st.dataframe(
    buy_df,
    use_container_width=True
)

st.subheader(
    "Sell VWAP"
)

sell_df = pd.DataFrame({
    "Size":[
        "10K",
        "50K",
        "100K",
        "300K",
        "500K"
    ],
    "VWAP":sell_vwaps
})

st.dataframe(
    sell_df,
    use_container_width=True
)
