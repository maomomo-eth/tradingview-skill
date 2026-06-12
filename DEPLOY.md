# OpenClaw TradingView Skill Ubuntu 部署文档

本文档面向 Ubuntu 服务器或 Ubuntu 桌面环境。Windows/PowerShell 仅作为兼容补充，不作为主部署路径。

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

## 依赖要求

- Ubuntu 22.04/24.04 或兼容 Linux 发行版。
- Python 3.10 或更高版本。
- Git。
- maomomo-eth/TradingView-SDK 的 Python SDK。
- OpenClaw 或兼容 Codex skill 目录结构的运行环境。

安装基础依赖：

```bash
sudo apt update
sudo apt install -y git python3 python3-venv
```

## 获取代码

推荐把 TradingView SDK 和本 skill 放在同一个父目录下：

```bash
mkdir -p ~/openclaw-skills
cd ~/openclaw-skills

git clone https://github.com/maomomo-eth/TradingView-SDK.git
git clone https://github.com/<你的用户名>/openclaw-tradingview.git
```

推荐目录：

```text
~/openclaw-skills/
  TradingView-SDK/
    python/
  openclaw-tradingview/
    SKILL.md
```

## SDK 加载路径

本 skill 不把 TradingView SDK 代码复制进仓库。CLI 默认从以下位置查找 SDK：

```text
../tradingview-sdk/python
../TradingView-SDK/python
./tradingview-sdk/python
./TradingView-SDK/python
```

如果 SDK 放在其他目录，设置环境变量：

```bash
export TRADINGVIEW_SDK_PYTHON="$HOME/openclaw-skills/TradingView-SDK/python"
```

需要长期生效时写入 `~/.bashrc`：

```bash
echo 'export TRADINGVIEW_SDK_PYTHON="$HOME/openclaw-skills/TradingView-SDK/python"' >> ~/.bashrc
source ~/.bashrc
```

## 本地验证

进入 skill 目录：

```bash
cd ~/openclaw-skills/openclaw-tradingview
```

验证 CLI 能加载 SDK：

```bash
python3 scripts/tradingview_cli.py field-groups --compact
```

如果想直接执行脚本，可以加执行权限：

```bash
chmod +x scripts/tradingview_cli.py
./scripts/tradingview_cli.py field-groups --compact
```

常用查询：

```bash
python3 scripts/tradingview_cli.py search BTC --type crypto --exchange BINANCE --compact
python3 scripts/tradingview_cli.py quote BINANCE:BTCUSDT
python3 scripts/tradingview_cli.py technicals NASDAQ:AAPL
python3 scripts/tradingview_cli.py scan america NASDAQ:AAPL,NASDAQ:MSFT --fields name,description,close,change,volume --map-rows
```

## 安装到 OpenClaw/Codex Skills 目录

把整个目录放到 OpenClaw/Codex 可发现的 skills 目录。例如：

```bash
mkdir -p ~/.codex/skills
cp -a ~/openclaw-skills/openclaw-tradingview ~/.codex/skills/
```

如果 OpenClaw/Codex 的运行环境不会读取当前 shell 的环境变量，请在它的启动脚本或服务配置里设置：

```bash
export TRADINGVIEW_SDK_PYTHON="$HOME/openclaw-skills/TradingView-SDK/python"
```

## 代理和超时

如果 Ubuntu 机器直连 TradingView 超时或被网络拦截，可以设置代理：

```bash
export TRADINGVIEW_PROXY="http://127.0.0.1:7890"
python3 scripts/tradingview_cli.py search BTC --type crypto --exchange BINANCE
```

也可以单次传入：

```bash
python3 scripts/tradingview_cli.py --proxy http://127.0.0.1:7890 search BTC --type crypto --exchange BINANCE
```

超时配置：

```bash
export TRADINGVIEW_TIMEOUT="30"
export TRADINGVIEW_CONNECT_TIMEOUT="15"
```

## Windows 兼容补充

Windows 下可以使用 PowerShell：

```powershell
$env:TRADINGVIEW_SDK_PYTHON = "C:\dev\sdk\TradingView-SDK\python"
python .\scripts\tradingview_cli.py field-groups --compact
```

如果 `python` 指向 Microsoft Store 占位符，请改用明确的 Python 可执行文件路径。

## 注意事项

- TradingView scanner 接口是非官方前端接口，不保证长期稳定。
- 不要把 `sessionid`、`sessionid_sign` 或其他登录 Cookie 写进代码或仓库。
- 确认 `.env`、代理地址、临时输出和缓存文件没有被纳入版本控制。
- 生产或高频使用时应增加缓存、限速、重试和字段缺失兼容。
