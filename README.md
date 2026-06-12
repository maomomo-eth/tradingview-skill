# OpenClaw TradingView Skill

这是一个面向 OpenClaw/Codex 的 TradingView 查询 skill，使用 [maomomo-eth/TradingView-SDK](https://github.com/maomomo-eth/TradingView-SDK) 的 Python SDK 查询 TradingView 非官方前端 scanner 接口。

本仓库重点面向 Ubuntu 部署和使用。

## 功能

- 搜索 TradingView 标的，并补出 `BINANCE:BTCUSDT`、`NASDAQ:AAPL` 这类 `full_name`。
- 查询单个标的的报价、详情、表现和技术评级。
- 批量扫描同一 market 下的多个标的。
- 查询外汇报价和相关外汇标的。
- 输出 JSON，方便 OpenClaw/Codex 继续处理。

## 目录结构

```text
openclaw-tradingview/
  SKILL.md
  README.md
  DEPLOY.md
  agents/
    openai.yaml
  references/
    fields.md
  scripts/
    tradingview_cli.py
```

## Ubuntu 快速开始

安装基础依赖：

```bash
sudo apt update
sudo apt install -y git python3 python3-venv
```

克隆 TradingView SDK 和本 skill：

```bash
mkdir -p ~/openclaw-skills
cd ~/openclaw-skills

git clone https://github.com/maomomo-eth/TradingView-SDK.git
git clone https://github.com/<你的用户名>/openclaw-tradingview.git
```

测试 CLI：

```bash
cd ~/openclaw-skills/openclaw-tradingview
python3 scripts/tradingview_cli.py field-groups --compact
```

搜索标的：

```bash
python3 scripts/tradingview_cli.py search BTC --type crypto --exchange BINANCE --compact
```

查询报价：

```bash
python3 scripts/tradingview_cli.py quote BINANCE:BTCUSDT
```

## SDK 路径

CLI 默认从以下位置加载 SDK：

```text
../tradingview-sdk/python
../TradingView-SDK/python
./tradingview-sdk/python
./TradingView-SDK/python
```

如果你的 SDK 不在这些位置，设置环境变量：

```bash
export TRADINGVIEW_SDK_PYTHON="$HOME/openclaw-skills/TradingView-SDK/python"
```

## 代理

如果 Ubuntu 服务器直连 TradingView 不稳定，可以设置代理：

```bash
export TRADINGVIEW_PROXY="http://127.0.0.1:7890"
python3 scripts/tradingview_cli.py search BTC --type crypto --exchange BINANCE
```

也可以单次传入：

```bash
python3 scripts/tradingview_cli.py --proxy http://127.0.0.1:7890 quote NASDAQ:AAPL
```

## 安装到 OpenClaw/Codex

把整个 `openclaw-tradingview` 目录放到 OpenClaw/Codex 可发现的 skills 目录。例如：

```bash
mkdir -p ~/.codex/skills
cp -a ~/openclaw-skills/openclaw-tradingview ~/.codex/skills/
```

如果 skill 目录和 TradingView SDK 不在同一个父目录，请在运行环境中设置：

```bash
export TRADINGVIEW_SDK_PYTHON="$HOME/openclaw-skills/TradingView-SDK/python"
```

更多部署、验证和发布步骤见 [DEPLOY.md](DEPLOY.md)。

## 注意事项

- TradingView scanner 接口来自前端使用的非官方接口，不保证长期稳定。
- 不要提交 `sessionid`、`sessionid_sign` 或任何登录 Cookie。
- 高频使用前请增加缓存、限速、重试和字段缺失兼容。
- 本项目只提供查询工具，不构成投资建议。
