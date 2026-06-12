#!/usr/bin/env python3
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
from pathlib import Path
from typing import Any


def add_sdk_to_path() -> None:
    candidates = [
        Path(__file__).resolve().parents[2] / "tradingview-sdk" / "python",
        Path(__file__).resolve().parents[2] / "TradingView-SDK" / "python",
        Path(__file__).resolve().parents[1] / "tradingview-sdk" / "python",
        Path(__file__).resolve().parents[1] / "TradingView-SDK" / "python",
        Path.cwd() / "tradingview-sdk" / "python",
        Path.cwd() / "TradingView-SDK" / "python",
    ]
    env_path = os.getenv("TRADINGVIEW_SDK_PYTHON")
    if env_path:
        candidates.insert(0, Path(env_path))

    for candidate in candidates:
        if (candidate / "tradingview" / "__init__.py").is_file():
            sys.path.insert(0, str(candidate))
            return


add_sdk_to_path()

try:
    from tradingview import (  # type: ignore
        DETAIL_FIELDS,
        PERFORMANCE_FIELDS,
        QUOTE_FIELDS,
        RELATED_SYMBOL_COLUMNS,
        TECHNICAL_FIELDS,
        ForexRelatedOptions,
        ScanSymbolsOptions,
        SearchSymbolsOptions,
        SymbolFieldsOptions,
        TradingViewClient,
        TradingViewError,
    )
except ImportError as exc:
    raise SystemExit(
        "无法导入 maomomo-eth/TradingView-SDK 的 Python SDK。"
        "请把这个 skill 放在 tradingview-sdk 或 TradingView-SDK 旁边，或设置 TRADINGVIEW_SDK_PYTHON。"
    ) from exc


FIELD_GROUPS = {
    "quote": QUOTE_FIELDS,
    "details": DETAIL_FIELDS,
    "performance": PERFORMANCE_FIELDS,
    "technicals": TECHNICAL_FIELDS,
    "related": RELATED_SYMBOL_COLUMNS,
}


def split_csv(value: str | None) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def read_json_arg(value: str | None) -> Any:
    if value in (None, ""):
        return None
    path = Path(value)
    if path.is_file():
        value = path.read_text(encoding="utf-8")
    return json.loads(value)


def clean_search_text(value: Any) -> Any:
    if not isinstance(value, str):
        return value
    return html.unescape(re.sub(r"</?em>", "", value))


def enrich_search_items(items: list[Any]) -> list[Any]:
    enriched: list[Any] = []
    for item in items:
        if not isinstance(item, dict):
            enriched.append(item)
            continue

        next_item = dict(item)
        symbol = clean_search_text(next_item.get("symbol"))
        prefix = clean_search_text(next_item.get("prefix") or next_item.get("source_id"))
        if isinstance(symbol, str):
            next_item["symbol"] = symbol
        if isinstance(prefix, str) and prefix:
            next_item["prefix"] = prefix
        if isinstance(prefix, str) and prefix and isinstance(symbol, str) and symbol:
            next_item.setdefault("full_name", f"{prefix}:{symbol}")

        contracts = next_item.get("contracts")
        if isinstance(contracts, list):
            next_contracts: list[Any] = []
            for contract in contracts:
                if not isinstance(contract, dict):
                    next_contracts.append(contract)
                    continue
                next_contract = dict(contract)
                contract_symbol = clean_search_text(next_contract.get("symbol"))
                contract_prefix = clean_search_text(next_contract.get("prefix") or prefix)
                if isinstance(contract_symbol, str):
                    next_contract["symbol"] = contract_symbol
                if isinstance(contract_prefix, str) and contract_prefix:
                    next_contract["prefix"] = contract_prefix
                if isinstance(contract_prefix, str) and contract_prefix and isinstance(contract_symbol, str) and contract_symbol:
                    next_contract.setdefault("full_name", f"{contract_prefix}:{contract_symbol}")
                next_contracts.append(next_contract)
            next_item["contracts"] = next_contracts

        enriched.append(next_item)
    return enriched


def output_json(value: Any, compact: bool) -> None:
    if compact:
        print(json.dumps(value, ensure_ascii=False, separators=(",", ":")))
        return
    print(json.dumps(value, ensure_ascii=False, indent=2))


def get_fields(args: argparse.Namespace, group: str) -> list[str] | None:
    if args.fields:
        return split_csv(args.fields)
    if getattr(args, "field_group", None):
        return list(FIELD_GROUPS[args.field_group])
    return list(FIELD_GROUPS[group])


def build_client(args: argparse.Namespace) -> TradingViewClient:
    proxy = args.proxy if args.proxy is not None else os.getenv("TRADINGVIEW_PROXY")
    timeout = args.timeout or int(os.getenv("TRADINGVIEW_TIMEOUT", "30"))
    connect_timeout = args.connect_timeout or int(os.getenv("TRADINGVIEW_CONNECT_TIMEOUT", "15"))
    return TradingViewClient(
        {
            "timeout": timeout,
            "connect_timeout": connect_timeout,
            "proxy": proxy,
        }
    )


def command_search(client: TradingViewClient, args: argparse.Namespace) -> Any:
    text = args.text.strip()
    if not text:
        raise ValueError("搜索文本不能为空")

    query: dict[str, Any] = {
        "text": text,
        "hl": "1",
        "exchange": args.exchange or "",
        "lang": args.lang,
        "domain": args.domain,
        "enable_grouping": "true",
        "promo": "true",
    }
    if args.type not in (None, ""):
        query["search_type"] = args.type
    if args.sort_by_country not in (None, ""):
        query["sort_by_country"] = args.sort_by_country

    result = client._request(  # noqa: SLF001 - CLI 层兼容 TradingView v3 返回形态。
        "GET",
        "/symbol_search/v3/",
        query=query,
        headers={"accept": "*/*"},
        base_url=client.symbol_search_base_url,
    )
    if args.raw:
        return result
    if isinstance(result, list):
        return enrich_search_items(result)
    if isinstance(result, dict):
        for key in ("symbols", "data", "items", "results"):
            value = result.get(key)
            if isinstance(value, list):
                return enrich_search_items(value)
        return result
    return result


def command_symbol_fields(client: TradingViewClient, args: argparse.Namespace, group: str) -> Any:
    options = SymbolFieldsOptions(no_404=not args.allow_404, label_product=args.label_product)
    method = {
        "quote": client.get_symbol_quote,
        "details": client.get_symbol_details,
        "performance": client.get_symbol_performance,
        "technicals": client.get_symbol_technicals,
    }[group]
    return method(args.symbol, get_fields(args, group), options)


def command_scan(client: TradingViewClient, args: argparse.Namespace) -> Any:
    tickers = split_csv(args.symbols)
    columns = get_fields(args, "quote") or QUOTE_FIELDS
    sort = read_json_arg(args.sort)
    range_values = None
    if args.range:
        range_values = [int(item) for item in split_csv(args.range)]
        if len(range_values) != 2:
            raise ValueError("--range must contain exactly two comma-separated integers")

    options = ScanSymbolsOptions(
        range=range_values,
        label_product=args.label_product,
        sort=sort,
        ignore_unknown_fields=True if args.ignore_unknown_fields else None,
        lang=args.lang,
    )
    response = client.scan_symbols(args.market, tickers, columns, options)
    return client.map_scan_rows(response, columns) if args.map_rows else response


def command_forex_quotes(client: TradingViewClient, args: argparse.Namespace) -> Any:
    tickers = split_csv(args.symbols)
    columns = get_fields(args, "quote") or QUOTE_FIELDS
    options = ScanSymbolsOptions(label_product=args.label_product, lang=args.lang)
    response = client.get_forex_quotes(tickers, columns, options)
    return client.map_scan_rows(response, columns) if args.map_rows else response


def command_forex_related(client: TradingViewClient, args: argparse.Namespace) -> Any:
    columns = get_fields(args, "related") or RELATED_SYMBOL_COLUMNS
    options = ForexRelatedOptions(lang=args.lang, label_product=args.label_product)
    response = client.scan_forex_related_symbols(
        args.currency_id,
        args.exclude_name,
        split_csv(args.counter_currencies) or None,
        args.exchange,
        columns,
        args.limit,
        options,
    )
    return client.map_scan_rows(response, columns) if args.map_rows else response


def command_field_groups(_: TradingViewClient | None, __: argparse.Namespace) -> Any:
    return FIELD_GROUPS


def add_global_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--proxy", help="代理地址。未传入时读取 TRADINGVIEW_PROXY。")
    parser.add_argument("--timeout", type=int, help="请求超时时间，单位秒。")
    parser.add_argument("--connect-timeout", type=int, help="连接超时时间，单位秒。")
    parser.add_argument("--compact", action="store_true", help="输出单行紧凑 JSON。")


def add_output_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--compact",
        action="store_true",
        default=argparse.SUPPRESS,
        help="输出单行紧凑 JSON。",
    )


def add_fields_options(parser: argparse.ArgumentParser, allow_group: bool = True) -> None:
    parser.add_argument("--fields", help="逗号分隔的 TradingView scanner 字段。")
    if allow_group:
        parser.add_argument("--field-group", choices=sorted(FIELD_GROUPS), help="使用内置字段组。")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="OpenClaw TradingView skill 使用的 TradingView scanner CLI。")
    add_global_options(parser)
    subparsers = parser.add_subparsers(dest="command", required=True)

    search = subparsers.add_parser("search", help="搜索 TradingView 标的并返回 full_name 候选。")
    search.add_argument("text")
    search.add_argument("--type", default="undefined", help="TradingView search_type，例如 crypto、stock、forex。")
    search.add_argument("--exchange", default="")
    search.add_argument("--lang", default="zh")
    search.add_argument("--sort-by-country", default="CN")
    search.add_argument("--domain", default="production")
    search.add_argument("--raw", action="store_true", help="输出 TradingView 原始返回，不抽取 symbols。")
    add_output_options(search)
    search.set_defaults(handler=command_search, needs_client=True)

    for name in ("quote", "details", "performance", "technicals"):
        item = subparsers.add_parser(name, help=f"查询单个 TradingView 标的的 {name} 字段。")
        item.add_argument("symbol")
        add_fields_options(item, allow_group=False)
        item.add_argument("--label-product", help="覆盖 TradingView label-product。")
        item.add_argument("--allow-404", action="store_true", help="设置 no_404=false。")
        add_output_options(item)
        item.set_defaults(
            handler=lambda client, args, group=name: command_symbol_fields(client, args, group),
            needs_client=True,
        )

    scan = subparsers.add_parser("scan", help="在指定 TradingView market 中批量扫描逗号分隔的标的。")
    scan.add_argument("market")
    scan.add_argument("symbols", help="逗号分隔的 full_name 标的，例如 NASDAQ:AAPL,NASDAQ:MSFT。")
    add_fields_options(scan)
    scan.add_argument("--label-product")
    scan.add_argument("--range", help="两个逗号分隔的整数，例如 0,50。")
    scan.add_argument("--sort", help="TradingView sort JSON 字符串，或 JSON 文件路径。")
    scan.add_argument("--ignore-unknown-fields", action="store_true")
    scan.add_argument("--lang")
    scan.add_argument("--map-rows", action="store_true", help="按字段名映射返回行。")
    add_output_options(scan)
    scan.set_defaults(handler=command_scan, needs_client=True)

    forex_quotes = subparsers.add_parser("forex-quotes", help="查询逗号分隔外汇标的的报价。")
    forex_quotes.add_argument("symbols", help="逗号分隔的标的，例如 OANDA:EURUSD,OANDA:GBPUSD。")
    add_fields_options(forex_quotes)
    forex_quotes.add_argument("--label-product")
    forex_quotes.add_argument("--lang")
    forex_quotes.add_argument("--map-rows", action="store_true")
    add_output_options(forex_quotes)
    forex_quotes.set_defaults(handler=command_forex_quotes, needs_client=True)

    forex_related = subparsers.add_parser("forex-related", help="发现相关外汇标的。")
    forex_related.add_argument("currency_id", help="TradingView 使用的基础/计价货币 ID，例如 EUR。")
    forex_related.add_argument("exclude_name", help="需要排除的标的名，例如 EURUSD。")
    forex_related.add_argument("--counter-currencies", default="USD,EUR,JPY,GBP,CHF,CNY")
    forex_related.add_argument("--exchange", default="FX_IDC")
    forex_related.add_argument("--limit", type=int, default=11)
    forex_related.add_argument("--lang", default="zh")
    forex_related.add_argument("--label-product", default="related-symbols")
    add_fields_options(forex_related)
    forex_related.add_argument("--map-rows", action="store_true")
    add_output_options(forex_related)
    forex_related.set_defaults(handler=command_forex_related, needs_client=True)

    field_groups = subparsers.add_parser("field-groups", help="输出内置 scanner 字段组。")
    add_output_options(field_groups)
    field_groups.set_defaults(handler=command_field_groups, needs_client=False)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        client = build_client(args) if args.needs_client else None
        result = args.handler(client, args)
        output_json(result, args.compact)
        return 0
    except (TradingViewError, ValueError, json.JSONDecodeError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
