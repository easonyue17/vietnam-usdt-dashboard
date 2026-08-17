import streamlit as st
import requests
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="Vietnam USDT Dashboard",
    layout="wide"
)

# ----------------------------------
# FX
# ----------------------------------

@st.cache_data(ttl=300)
def get_usdvnd():

    try:
        r = requests.get(
            "https://open.er-api.com/v6/latest/USD"
        )

        data = r.json()

        return float(data["rates"]["VND"])

    except:
        return None


# ----------------------------------
# BINANCE
# ----------------------------------

def get_binance(side):

    url = "https://p2p.binance.com/bapi/c2c/v2/friendly/c2c/adv/search"

    payload = {
        "asset": "USDT",
        "fiat": "VND",
        "tradeType": side,
        "page": 1,
        "rows": 20
    }

    r = requests.post(
        url,
        json=payload
    )

    data = r.json()["data"]

    prices = []

    liquidity = 0

    for row in data:

        price = float(row["adv"]["price"])

        amount = float(
            row["adv"]["surplusAmount"]
        )

        prices.append(price)

        liquidity += amount

    return {
        "best_price": prices[0],
        "avg_top5": round(
            sum(prices[:5]) / 5,
            2
        ),
        "liquidity": round(
            liquidity,
            0
        )
    }


# ----------------------------------
# MAIN
# ----------------------------------

st.title("🇻🇳 Vietnam USDT/VND Dashboard")

st.caption(
    f"Updated: {datetime.now()}"
)

usdvnd = get_usdvnd()

buy = get_binance("BUY")
sell = get_binance("SELL")

mid_price = (
    buy["best_price"] +
    sell["best_price"]
) / 2

premium = (
    mid_price /
    usdvnd
    - 1
) * 100

# ----------------------------------
# KPI
# ----------------------------------

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "USD/VND",
    f"{usdvnd:,.0f}"
)

c2.metric(
    "Buy USDT",
    f"{buy['best_price']:,.0f}"
)

c3.metric(
    "Sell USDT",
    f"{sell['best_price']:,.0f}"
)

c4.metric(
    "Premium %",
    f"{premium:.2f}%"
)

# ----------------------------------
# TABLE
# ----------------------------------

df = pd.DataFrame([
    {
        "Exchange":"Binance",
        "Buy": buy["best_price"],
        "Sell": sell["best_price"],
        "Spread":
            buy["best_price"]
            -
            sell["best_price"],
        "Top5 Avg Buy":
            buy["avg_top5"],
        "Top5 Avg Sell":
            sell["avg_top5"],
        "Liquidity":
            buy["liquidity"]
    }
])

st.subheader("Market Overview")

st.dataframe(
    df,
    use_container_width=True
)

# ----------------------------------
# PREMIUM
# ----------------------------------

st.subheader("Premium Analysis")

st.write(f"""
Premium Formula

USDT/VND ÷ USD/VND - 1

Current Premium:
**{premium:.2f}%**
""")

# ----------------------------------
# NOTES
# ----------------------------------

st.subheader("Notes")

st.write("""
- Buy = User buying USDT
- Sell = User selling USDT
- Data source: Binance P2P
- Refresh every 5 minutes
""")
