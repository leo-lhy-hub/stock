from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.client import RemoteDisconnected
import json
import os
import re
import time
from urllib.error import URLError, HTTPError
from urllib.parse import parse_qs, quote, urlencode, urlparse
from urllib.request import Request, urlopen


HOST = "127.0.0.1"
PORT = 8000
YAHOO_SEARCH_URL = "https://query2.finance.yahoo.com/v1/finance/search"
YAHOO_QUOTE_URL = "https://query1.finance.yahoo.com/v7/finance/quote"
EASTMONEY_SEARCH_URL = "https://searchapi.eastmoney.com/api/suggest/get"
EASTMONEY_QUOTE_URL = "https://push2.eastmoney.com/api/qt/stock/get"
EASTMONEY_LIST_URL = "https://push2.eastmoney.com/api/qt/ulist.np/get"
EASTMONEY_FLOW_URL = "https://push2.eastmoney.com/api/qt/stock/fflow/kline/get"
EASTMONEY_TOKEN = "D43BF722C8E33BE494D8F147B588E160"
TENCENT_KLINE_URL = "https://web.ifzq.gtimg.cn/appstock/app/fqkline/get"
OPENAI_RESPONSES_URL = "https://api.openai.com/v1/responses"
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-5.4-mini")


MARKET_META = {
    "CN": {"currency": "¥", "exchange": "A股"},
    "HK": {"currency": "HK$", "exchange": "港交所"},
    "US": {"currency": "$", "exchange": "美股"},
}
EASTMONEY_MARKETS = {
    "AStock": "CN",
    "HK": "HK",
    "UsStock": "US",
}


def json_request(url, payload=None, headers=None):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload else None
    request = Request(
        url,
        data=body,
        headers={
            "User-Agent": "Mozilla/5.0 StockT/0.1",
            "Accept": "application/json",
            "Content-Type": "application/json",
            **(headers or {}),
        },
    )
    last_error = None
    for attempt in range(3):
        try:
            with urlopen(request, timeout=15) as response:
                return json.loads(response.read().decode("utf-8"))
        except (URLError, HTTPError, TimeoutError, ValueError, RemoteDisconnected, ConnectionError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(0.35 * (attempt + 1))
    raise last_error


def yahoo_get(url):
    return json_request(url)


def eastmoney_get(url, params):
    query = urlencode(params)
    return yahoo_get(f"{url}?{query}")


def cn_exchange(secid, security_name=""):
    if "沪" in security_name or secid.startswith("1."):
        return "上交所"
    if "京" in security_name:
        return "北交所"
    return "深交所"


def cn_secid(symbol):
    code = re.sub(r"\D", "", symbol)[:6]
    market = "1" if code.startswith(("600", "601", "603", "605", "688", "689")) else "0"
    return f"{market}.{code}"


def market_secid(symbol, market, secid=""):
    if secid:
        return secid
    if market == "CN":
        return cn_secid(symbol)
    if market == "HK":
        clean_symbol = re.sub(r"\D", "", symbol).zfill(5)
        return f"116.{clean_symbol}"
    return f"105.{symbol.upper()}"


def market_exchange(market, secid="", security_name=""):
    if market == "CN":
        return cn_exchange(secid, security_name)
    return MARKET_META[market]["exchange"]


def money_text(value):
    amount = safe_float(value)
    if abs(amount) >= 100000000:
        return f"{amount / 100000000:.2f}亿"
    if abs(amount) >= 10000:
        return f"{amount / 10000:.2f}万"
    return f"{amount:.0f}"


def safe_float(value, default=0):
    try:
        return float(value) if value not in (None, "", "-") else default
    except (TypeError, ValueError):
        return default


def eastmoney_search(query, market="all"):
    data = eastmoney_get(
        EASTMONEY_SEARCH_URL,
        {"input": query, "type": "14", "token": EASTMONEY_TOKEN, "count": "20"},
    )
    entries = data.get("QuotationCodeTable", {}).get("Data") or []
    candidates = [
        entry
        for entry in entries
        if entry.get("Classify") in EASTMONEY_MARKETS
        and (market == "all" or EASTMONEY_MARKETS[entry["Classify"]] == market)
    ]
    if not candidates:
        return []

    secids = [entry.get("QuoteID") or cn_secid(entry["Code"]) for entry in candidates[:20]]
    quote_data = eastmoney_get(
        EASTMONEY_LIST_URL,
        {
            "fltt": "2",
            "invt": "2",
            "fields": "f2,f3,f5,f6,f12,f14,f20",
            "secids": ",".join(secids),
        },
    )
    quotes = {item.get("f12"): item for item in (quote_data.get("data", {}).get("diff") or [])}
    results = []
    for entry in candidates[:20]:
        code = entry["Code"]
        secid = entry.get("QuoteID") or cn_secid(code)
        item_market = EASTMONEY_MARKETS[entry["Classify"]]
        quote_item = quotes.get(code, {})
        results.append(
            {
                "symbol": code,
                "secid": secid,
                "name": entry.get("Name") or quote_item.get("f14") or code,
                "market": item_market,
                "exchange": market_exchange(item_market, secid, entry.get("SecurityTypeName", "")),
                "currency": MARKET_META[item_market]["currency"],
                "price": round(safe_float(quote_item.get("f2")), 2),
                "change": round(safe_float(quote_item.get("f3")), 2),
                "volume": int(safe_float(quote_item.get("f5")) * (100 if item_market == "CN" else 1)),
                "marketCap": money_text(quote_item.get("f20")) if safe_float(quote_item.get("f20")) else "N/A",
                "financials": {"eps": "N/A", "netProfit": "N/A", "revenue": "N/A", "roe": "N/A"},
                "source": "东方财富",
            }
        )
    return results


def tencent_history(symbol, market):
    prefixes = {"CN": "sh" if cn_secid(symbol).startswith("1.") else "sz", "HK": "hk", "US": "us"}
    clean_symbol = re.sub(r"\D", "", symbol).zfill(5) if market == "HK" else symbol
    tencent_symbol = f"{prefixes[market]}{clean_symbol}"
    payload = yahoo_get(f"{TENCENT_KLINE_URL}?param={tencent_symbol},day,,,140,qfq")
    kline_data = payload.get("data", {}).get(tencent_symbol, {})
    bars = []
    for parts in (kline_data.get("qfqday") or kline_data.get("day") or []):
        if len(parts) < 6:
            continue
        bars.append(
            {
                "date": parts[0],
                "open": float(parts[1]),
                "close": float(parts[2]),
                "high": float(parts[3]),
                "low": float(parts[4]),
                "volume": float(parts[5]) * (100 if market == "CN" else 1),
            }
        )
    return bars[-140:]


def average(values):
    return sum(values) / len(values) if values else 0


def ema(values, period):
    factor = 2 / (period + 1)
    current = values[0]
    result = []
    for value in values:
        current = value * factor + current * (1 - factor) if result else value
        result.append(current)
    return result


def rsi(values, period=14):
    if len(values) <= period:
        return None
    changes = [values[index] - values[index - 1] for index in range(len(values) - period, len(values))]
    gains = sum(max(change, 0) for change in changes)
    losses = sum(max(-change, 0) for change in changes)
    return 100 if losses == 0 else 100 - 100 / (1 + gains / losses)


def round_indicator(value, digits=4):
    return None if value is None else round(value, digits)


def sma_series(values, period):
    result = []
    for index in range(len(values)):
        if index < period - 1:
            result.append(None)
            continue
        result.append(average(values[index - period + 1 : index + 1]))
    return result


def rsi_series(values, period=14):
    result = []
    for index in range(len(values)):
        if index < period:
            result.append(None)
            continue
        changes = [values[cursor] - values[cursor - 1] for cursor in range(index - period + 1, index + 1)]
        gains = sum(max(change, 0) for change in changes)
        losses = sum(max(-change, 0) for change in changes)
        if losses == 0:
            result.append(100)
        elif gains == 0:
            result.append(0)
        else:
            result.append(100 - 100 / (1 + gains / losses))
    return result


def boll_series(values, period=20, width=2):
    mid = sma_series(values, period)
    upper = []
    lower = []
    for index, middle in enumerate(mid):
        if middle is None:
            upper.append(None)
            lower.append(None)
            continue
        window = values[index - period + 1 : index + 1]
        variance = sum((value - middle) ** 2 for value in window) / period
        deviation = variance ** 0.5
        upper.append(middle + width * deviation)
        lower.append(middle - width * deviation)
    return {"mid": mid, "upper": upper, "lower": lower}


def calculate_indicators(bars):
    closes = [safe_float(bar.get("close")) for bar in bars]
    ma5 = sma_series(closes, 5)
    ma20 = sma_series(closes, 20)
    if closes:
        ema12 = ema(closes, 12)
        ema26 = ema(closes, 26)
        dif = [fast - slow for fast, slow in zip(ema12, ema26)]
        dea = ema(dif, 9)
        histogram = [dif_value - dea_value for dif_value, dea_value in zip(dif, dea)]
    else:
        dif = []
        dea = []
        histogram = []
    boll = boll_series(closes, 20)
    return {
        "ma": {
            "ma5": [round_indicator(value) for value in ma5],
            "ma20": [round_indicator(value) for value in ma20],
        },
        "macd": {
            "dif": [round_indicator(value) for value in dif],
            "dea": [round_indicator(value) for value in dea],
            "histogram": [round_indicator(value) for value in histogram],
        },
        "rsi": {"rsi14": [round_indicator(value) for value in rsi_series(closes, 14)]},
        "boll": {
            "mid": [round_indicator(value) for value in boll["mid"]],
            "upper": [round_indicator(value) for value in boll["upper"]],
            "lower": [round_indicator(value) for value in boll["lower"]],
        },
    }


def build_analysis(stock, bars, flow):
    score = 50
    insights = []
    main_ratio = safe_float(flow.get("mainRatio"))
    main_net = safe_float(flow.get("mainNet"))
    closes = [bar["close"] for bar in bars]
    volumes = [bar["volume"] for bar in bars]
    indicators = {"ma5": None, "ma20": None, "rsi14": None, "macdHistogram": None, "volumeRatio": None}

    if main_ratio >= 3:
        score += 18
        insights.append({"title": "资金流", "body": f"主力净流入 {money_text(main_net)}，占比 {main_ratio:.2f}%。", "level": "positive"})
    elif main_ratio <= -3:
        score -= 18
        insights.append({"title": "资金流", "body": f"主力净流出 {money_text(abs(main_net))}，占比 {main_ratio:.2f}%。", "level": "risk"})
    else:
        insights.append({"title": "资金流", "body": f"主力净流占比 {main_ratio:.2f}%，方向尚不明显。", "level": "neutral"})

    if len(closes) >= 26:
        ma5 = average(closes[-5:])
        ma20 = average(closes[-20:])
        dif = [fast - slow for fast, slow in zip(ema(closes, 12), ema(closes, 26))]
        macd_hist = dif[-1] - ema(dif, 9)[-1]
        rsi_value = rsi(closes)
        recent_avg_volume = average(volumes[-20:])
        volume_ratio = volumes[-1] / recent_avg_volume if recent_avg_volume else 1
        indicators = {
            "ma5": round(ma5, 3),
            "ma20": round(ma20, 3),
            "rsi14": round(rsi_value, 2) if rsi_value is not None else None,
            "macdHistogram": round(macd_hist, 4),
            "volumeRatio": round(volume_ratio, 2),
        }
        if ma5 > ma20:
            score += 14
            insights.append({"title": "趋势", "body": "MA5 位于 MA20 上方，短线结构偏强。", "level": "positive"})
        else:
            score -= 8
            insights.append({"title": "趋势", "body": "MA5 位于 MA20 下方，趋势仍需确认。", "level": "neutral"})
        if macd_hist > 0:
            score += 10
            insights.append({"title": "动能", "body": "MACD 动能柱为正，当前动能有支撑。", "level": "positive"})
        else:
            score -= 8
            insights.append({"title": "动能", "body": "MACD 动能柱为负，短线承压。", "level": "risk"})
        if rsi_value is not None and rsi_value > 72:
            score -= 12
            insights.append({"title": "风险", "body": f"RSI14 为 {rsi_value:.1f}，短线可能偏热。", "level": "risk"})
        elif rsi_value is not None and rsi_value < 35:
            score += 6
            insights.append({"title": "位置", "body": f"RSI14 为 {rsi_value:.1f}，处于偏低区域。", "level": "neutral"})
        else:
            score += 6
        if volume_ratio > 1.6 and stock["change"] > 0:
            score += 10
            insights.append({"title": "量能", "body": f"成交量达到 20 日均量 {volume_ratio:.1f} 倍。", "level": "positive"})
    else:
        insights.append({"title": "历史样本", "body": "当前真实日线样本不足，评级主要参考实时行情与资金流。", "level": "neutral"})

    score = max(0, min(100, round(score)))
    if score >= 75:
        action, action_class, buy_grade, sell_grade = "积极关注", "buy", "A", "D"
    elif score >= 62:
        action, action_class, buy_grade, sell_grade = "偏多观察", "buy", "B", "C"
    elif score >= 42:
        action, action_class, buy_grade, sell_grade = "中性观望", "hold", "C", "C"
    elif score >= 28:
        action, action_class, buy_grade, sell_grade = "偏空防守", "sell", "D", "B"
    else:
        action, action_class, buy_grade, sell_grade = "风险回避", "sell", "D", "A"
    confidence = "高" if len(closes) >= 60 else "中" if main_net or len(closes) >= 20 else "低"
    return {
        "score": score,
        "action": action,
        "actionClass": action_class,
        "buyRating": buy_grade,
        "sellRating": sell_grade,
        "confidence": confidence,
        "mode": "量化评级",
        "summary": f"{stock['name']} 的研究评级为“{action}”，买入评级 {buy_grade}，卖出评级 {sell_grade}，置信度{confidence}。",
        "insights": insights[:5],
        "indicators": indicators,
        "disclaimer": "评级基于公开行情与资金字段生成，仅供研究辅助，不构成投资建议。",
    }


def augment_with_openai(analysis, stock):
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        return analysis
    prompt = {
        "stock": {key: stock.get(key) for key in ("symbol", "name", "market", "price", "change")},
        "rating": {key: analysis[key] for key in ("score", "action", "buyRating", "sellRating", "confidence")},
        "indicators": analysis["indicators"],
        "insights": analysis["insights"],
    }
    try:
        response = json_request(
            OPENAI_RESPONSES_URL,
            {
                "model": OPENAI_MODEL,
                "instructions": "你是证券研究辅助解读器。只解释给定量化评级及风险，禁止承诺收益或新增事实。输出一段不超过120字的中文摘要，并明确仅供研究参考。",
                "input": json.dumps(prompt, ensure_ascii=False),
                "max_output_tokens": 220,
            },
            {"Authorization": f"Bearer {api_key}"},
        )
        text = response.get("output_text", "")
        if not text:
            texts = [
                item.get("text", "")
                for output in response.get("output", [])
                for item in output.get("content", [])
                if item.get("type") in ("output_text", "text")
            ]
            text = "".join(texts)
        if text.strip():
            analysis["summary"] = text.strip()
            analysis["mode"] = f"OpenAI {OPENAI_MODEL} + 量化评级"
    except (URLError, HTTPError, TimeoutError, ValueError, RemoteDisconnected, ConnectionError):
        analysis["mode"] = "量化评级（AI 解读暂不可用）"
    return analysis


def market_detail(symbol, market, secid=""):
    secid = market_secid(symbol, market, secid)
    quote_rows = eastmoney_get(
        EASTMONEY_LIST_URL,
        {
            "fltt": "2",
            "invt": "2",
            "secid": secid,
            "secids": secid,
            "fields": "f2,f3,f5,f6,f12,f14,f20,f62,f184,f66,f69,f72,f75,f78,f81,f84,f87",
        },
    ).get("data", {}).get("diff") or []
    if not quote_rows:
        raise ValueError("未找到该股票行情")
    quote_data = quote_rows[0]
    bars = tencent_history(symbol, market)[-140:]
    flow = {
        "mainNet": safe_float(quote_data.get("f62")),
        "mainRatio": safe_float(quote_data.get("f184")),
        "superNet": safe_float(quote_data.get("f66")),
        "superRatio": safe_float(quote_data.get("f69")),
        "largeNet": safe_float(quote_data.get("f72")),
        "largeRatio": safe_float(quote_data.get("f75")),
        "mediumNet": safe_float(quote_data.get("f78")),
        "retailNet": safe_float(quote_data.get("f84")),
    }
    stock = {
            "symbol": quote_data.get("f12") or symbol,
            "secid": secid,
            "name": quote_data.get("f14") or symbol,
            "market": market,
            "exchange": market_exchange(market, secid),
            "currency": MARKET_META[market]["currency"],
            "price": round(safe_float(quote_data.get("f2")), 2),
            "change": round(safe_float(quote_data.get("f3")), 2),
            "volume": int(safe_float(quote_data.get("f5")) * (100 if market == "CN" else 1)),
            "marketCap": money_text(quote_data.get("f20")) if safe_float(quote_data.get("f20")) else "N/A",
            "financials": {"eps": "N/A", "netProfit": "N/A", "revenue": "N/A", "roe": "N/A"},
            "source": "东方财富",
    }
    indicators = calculate_indicators(bars)
    analysis = augment_with_openai(build_analysis(stock, bars, flow), stock)
    return {
        "stock": stock,
        "bars": bars,
        "indicators": indicators,
        "capitalFlow": flow,
        "analysis": analysis,
        "source": "东方财富实时行情与资金字段 / 腾讯日线",
    }


def infer_market(symbol, exchange=""):
    text = f"{symbol} {exchange}".upper()
    if symbol.endswith((".SS", ".SZ")) or "SHANGHAI" in text or "SHENZHEN" in text:
        return "CN"
    if symbol.endswith(".HK") or "HONG KONG" in text:
        return "HK"
    return "US"


def direct_symbols(query):
    raw = query.strip().upper()
    compact = raw.replace(" ", "")
    symbols = []

    if re.fullmatch(r"\d{6}", compact):
        if compact.startswith(("600", "601", "603", "605", "688", "689")):
            symbols.append(f"{compact}.SS")
        elif compact.startswith(("000", "001", "002", "003", "300", "301")):
            symbols.append(f"{compact}.SZ")
        symbols.append(compact)

    if re.fullmatch(r"\d{4,5}", compact):
        symbols.append(f"{compact.zfill(4)}.HK")

    if compact.endswith((".SH", ".SS")) and re.fullmatch(r"\d{6}\.(SH|SS)", compact):
        symbols.append(compact.replace(".SH", ".SS"))

    if compact.endswith(".SZ") and re.fullmatch(r"\d{6}\.SZ", compact):
        symbols.append(compact)

    if compact.endswith(".HK") and re.fullmatch(r"\d{1,5}\.HK", compact):
        code = compact.split(".")[0].zfill(4)
        symbols.append(f"{code}.HK")

    return list(dict.fromkeys(symbols))


def normalize_quote(item):
    symbol = item.get("symbol", "")
    market = infer_market(symbol, item.get("exchange") or item.get("exchDisp") or "")
    meta = MARKET_META[market]
    price = item.get("regularMarketPrice") or item.get("price") or 0
    change = item.get("regularMarketChangePercent") or 0
    volume = item.get("regularMarketVolume") or 0
    name = item.get("longName") or item.get("shortName") or item.get("name") or symbol
    exchange = item.get("fullExchangeName") or item.get("exchDisp") or meta["exchange"]
    market_cap = item.get("marketCap")

    return {
        "symbol": symbol,
        "name": name,
        "market": market,
        "exchange": exchange,
        "currency": item.get("currency") or meta["currency"],
        "price": round(float(price or 0), 2),
        "change": round(float(change or 0), 2),
        "volume": int(volume or 0),
        "marketCap": market_cap or "N/A",
        "financials": {
            "eps": "N/A",
            "netProfit": "N/A",
            "revenue": "N/A",
            "roe": "N/A",
        },
        "news": [
            ["API 搜索结果", "该股票来自后端搜索接口，行情和财务字段可继续接入正式数据源。"],
            ["下一步可接 K 线接口", "建议用后端统一封装历史行情、财务和公告数据。"],
            ["可加入自定义分组", "点击右侧加号即可加入当前选择的分组。"],
        ],
        "source": "Yahoo Finance",
    }


def synthetic_quote(symbol):
    market = infer_market(symbol)
    meta = MARKET_META[market]
    display_symbol = symbol
    if market == "CN" and symbol.endswith((".SS", ".SZ")):
        display_symbol = symbol[:6]
    if market == "HK" and symbol.endswith(".HK"):
        display_symbol = symbol.split(".")[0].zfill(4)

    return {
        "symbol": display_symbol,
        "name": f"{meta['exchange']} {display_symbol}",
        "market": market,
        "exchange": meta["exchange"],
        "currency": meta["currency"],
        "price": 10,
        "change": 0,
        "volume": 0,
        "marketCap": "N/A",
        "financials": {
            "eps": "N/A",
            "netProfit": "N/A",
            "revenue": "N/A",
            "roe": "N/A",
        },
        "news": [
            ["代码搜索结果", "外部行情源暂不可用，先返回代码候选。"],
            ["可加入自定义分组", "启动稳定数据源后可补全实时行情和财务数据。"],
        ],
        "source": "Local fallback",
    }


def quote_symbols(symbols):
    if not symbols:
        return []
    url = f"{YAHOO_QUOTE_URL}?symbols={quote(','.join(symbols))}"
    try:
        data = yahoo_get(url)
        results = [normalize_quote(item) for item in data.get("quoteResponse", {}).get("result", [])]
    except (URLError, HTTPError, TimeoutError, ValueError, RemoteDisconnected, ConnectionError):
        results = []

    if results:
        return results
    return [synthetic_quote(symbol) for symbol in symbols]


def search_stocks(query, market):
    try:
        market_results = eastmoney_search(query, market)
        if market_results:
            return market_results
    except (URLError, HTTPError, TimeoutError, ValueError, RemoteDisconnected, ConnectionError):
        if market == "CN":
            return []

    symbols = direct_symbols(query)
    results = quote_symbols(symbols)

    search_items = []
    try:
        search_url = f"{YAHOO_SEARCH_URL}?q={quote(query)}&quotesCount=20&newsCount=0"
        data = yahoo_get(search_url)
        search_items = data.get("quotes", [])
    except (URLError, HTTPError, TimeoutError, ValueError, RemoteDisconnected, ConnectionError):
        search_items = []
    search_symbols = []
    for item in search_items:
        symbol = item.get("symbol", "")
        if not symbol:
            continue
        item_market = infer_market(symbol, item.get("exchange") or item.get("exchDisp") or "")
        if market != "all" and item_market != market:
            continue
        if item.get("quoteType") not in (None, "EQUITY"):
            continue
        search_symbols.append(symbol)

    known = {item["symbol"] for item in results}
    more_symbols = [symbol for symbol in search_symbols if symbol not in known]
    results.extend(quote_symbols(more_symbols[:12]))

    if market != "all":
        results = [item for item in results if item["market"] == market]

    deduped = []
    seen = set()
    for item in results:
        if item["symbol"] in seen:
            continue
        seen.add(item["symbol"])
        deduped.append(item)
    return deduped


class StockTHandler(BaseHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        if parsed.path == "/api/stocks/search":
            query = params.get("q", [""])[0].strip()
            market = params.get("market", ["all"])[0]
            if not query:
                self.send_json({"results": [], "source": "empty"})
                return

            try:
                results = search_stocks(query, market)
                source = results[0].get("source", "Yahoo Finance") if results else "empty"
                self.send_json({"results": results, "source": source})
            except (URLError, HTTPError, TimeoutError, ValueError, RemoteDisconnected, ConnectionError) as exc:
                self.send_json({"results": [], "error": f"{type(exc).__name__}: {exc}"}, status=502)
            return

        if parsed.path == "/api/stocks/detail":
            symbol = params.get("symbol", [""])[0].strip()
            market = params.get("market", ["CN"])[0]
            secid = params.get("secid", [""])[0].strip()
            if not symbol:
                self.send_json({"error": "symbol_required"}, status=400)
                return
            if market not in MARKET_META:
                self.send_json({"error": "market_invalid"}, status=400)
                return
            try:
                self.send_json(market_detail(symbol, market, secid))
            except (URLError, HTTPError, TimeoutError, ValueError, RemoteDisconnected, ConnectionError) as exc:
                self.send_json({"error": f"{type(exc).__name__}: {exc}"}, status=502)
            return

        self.send_json({"error": "not_found"}, status=404)

    def send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), StockTHandler)
    print(f"StockT API running at http://{HOST}:{PORT}")
    server.serve_forever()
