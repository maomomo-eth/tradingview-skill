# TradingView Scanner 字段

选择 `scripts/tradingview_cli.py` 的 columns 时使用本参考。

## 内置字段组

`quote`：基础报价字段。

```text
name
description
close
bid
ask
change
change_abs
update_mode
```

`details`：详情、市场、区间、期权/基金相关字段。

```text
price_52_week_high
price_52_week_low
sector
country
market
Low.1M
High.1M
Perf.W
Perf.1M
Perf.3M
Perf.6M
Perf.Y
Perf.YTD
Recommend.All
average_volume_10d_calc
average_volume_30d_calc
nav_discount_premium
open_interest
country_code_fund
iv
underlying_symbol
delta
gamma
rho
theta
vega
theoPrice
```

`performance`：表现和区间涨跌字段。

```text
change
Perf.5D
Perf.W
Perf.1M
Perf.6M
Perf.YTD
Perf.Y
Perf.5Y
Perf.10Y
Perf.All
```

`technicals`：TradingView 技术评级字段。

```text
Recommend.Other
Recommend.All
Recommend.MA
```

`related`：外汇相关标的字段。

```text
name
type
typespecs
exchange
description
logo
country_code
maturity_date
yield_to_maturity
root
close
current_coupon
coupon_type_general
```

## 常用组合

快速比较股票或加密货币时使用：

```text
name,description,close,change,change_abs,volume,market_cap_basic
```

查看技术评级时使用：

```text
Recommend.All,Recommend.MA,Recommend.Other
```

技术评级数值可按以下方式理解：

```text
<= -0.5  强烈卖出
<= -0.1  卖出
<   0.1  中性
<   0.5  买入
>=  0.5  强烈买入
```

后续查询尽量使用 `search` 返回的 TradingView 精确 `full_name`，例如 `BINANCE:BTCUSDT`、`NASDAQ:AAPL`、`OANDA:EURUSD`。
