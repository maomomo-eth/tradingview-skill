---
name: openclaw-tradingview
description: 使用 maomomo-eth/TradingView-SDK 的 Python SDK 查询 TradingView 非官方前端 scanner 接口。适用于 OpenClaw/Codex 需要搜索 TradingView 标的、解析 BINANCE:BTCUSDT 或 NASDAQ:AAPL 这类 full_name、获取报价/详情/表现/技术评级、批量扫描市场、查看常用 scanner 字段，或在代理环境下诊断 TradingView 标的数据。
---

# OpenClaw TradingView

## 概览

使用这个 skill 通过 [maomomo-eth/TradingView-SDK](https://github.com/maomomo-eth/TradingView-SDK) 的 Python SDK 查询 TradingView 标的搜索和 scanner 数据。CLI 默认从当前工作区旁边的 `tradingview-sdk/python` 或 `TradingView-SDK/python` 加载 SDK，也可以用 `TRADINGVIEW_SDK_PYTHON` 指定路径。这些接口来自 TradingView 前端使用的非官方接口，不是 TradingView 承诺稳定的公开行情 API；请低频使用、按需缓存、兼容字段缺失，不要把 `sessionid` 等登录 Cookie 写入代码。

## 快速开始

在这个 skill 目录下运行内置 CLI：

```bash
python3 scripts/tradingview_cli.py search BTC --type crypto --exchange BINANCE
python3 scripts/tradingview_cli.py quote BINANCE:BTCUSDT
python3 scripts/tradingview_cli.py technicals NASDAQ:AAPL
python3 scripts/tradingview_cli.py scan crypto BINANCE:BTCUSDT --fields name,description,close,change,volume
python3 scripts/tradingview_cli.py field-groups
```

Ubuntu 下优先使用 `python3`。Windows 下如果 `python` 指向 Windows Store 占位符，请改用明确的 Python 可执行文件路径。

## 工作流程

1. 用户只给出松散 ticker、币种名或资产名时，先用 `search` 搜索。后续查询优先使用 TradingView 返回的 `full_name`，例如 `BINANCE:BTCUSDT`、`NASDAQ:AAPL`、`OANDA:EURUSD`。
2. 查当前基础报价用 `quote`，查公司/市场详情用 `details`，查涨跌表现用 `performance`，查 TradingView 技术评级用 `technicals`。
3. 批量查询同一市场的多个标的时用 `scan`。常见 market 包括 `crypto`、`america`、`forex`、`cfd`、`hongkong`，也可以使用其他 TradingView scanner market slug。
4. 外汇报价用 `forex-quotes`，发现相关外汇标的用 `forex-related`。
5. 选择字段组或自定义 scanner columns 前，读取 `references/fields.md`。

## CLI 说明

所有命令向 stdout 输出 JSON，错误向 stderr 输出。需要单行 JSON 时使用 `--compact`。

全局参数示例：

```bash
python3 scripts/tradingview_cli.py --proxy http://127.0.0.1:7890 quote NASDAQ:AAPL
python3 scripts/tradingview_cli.py --timeout 30 --connect-timeout 15 search AAPL --type stock
```

代理读取顺序：

1. `--proxy`
2. `TRADINGVIEW_PROXY`
3. 直连

超时环境变量：

- `TRADINGVIEW_TIMEOUT`
- `TRADINGVIEW_CONNECT_TIMEOUT`

## 输出原则

回答用户时优先总结关键字段，不要默认整段粘贴原始 JSON，除非用户明确要求原始数据。需要说明数据来自 TradingView 非官方前端接口，可能与券商、交易所或第三方行情源存在差异。
