# API 接入说明

## 1. 启动本地 API

在项目根目录运行：

```powershell
.\start_api.ps1
```

启动后，默认地址是：

```text
http://127.0.0.1:8000
```

## 2. 前端如何配置 API 地址

修改：

```text
frontend/config.js
```

默认配置：

```js
window.STOCKT_CONFIG = {
  API_BASE: "http://127.0.0.1:8000",
};
```

如果以后后端部署到服务器，例如：

```text
http://192.168.1.20:8000
```

就改成：

```js
window.STOCKT_CONFIG = {
  API_BASE: "http://192.168.1.20:8000",
};
```

## 3. 当前搜索接口

前端会请求：

```text
GET /api/stocks/search?q=关键词&market=市场
```

完整示例：

```text
http://127.0.0.1:8000/api/stocks/search?q=600519.SH&market=all
http://127.0.0.1:8000/api/stocks/search?q=0700.HK&market=HK
http://127.0.0.1:8000/api/stocks/search?q=宁德时代&market=CN
```

`market` 可选值：

- `all`：全部市场
- `CN`：A 股
- `HK`：港股
- `US`：美股

## 4. 返回数据格式

接口返回：

```json
{
  "results": [
    {
      "symbol": "600519",
      "name": "贵州茅台",
      "market": "CN",
      "exchange": "上交所",
      "currency": "¥",
      "price": 1672.48,
      "change": -0.72,
      "volume": 2260000,
      "marketCap": "2.10T",
      "financials": {
        "eps": "59.49",
        "netProfit": "747.34亿",
        "revenue": "1505.60亿",
        "roe": "34.2%"
      },
      "news": []
    }
  ],
  "source": "Yahoo Finance"
}
```

前端会把 `results` 合并到股票列表里，之后可以查看图表、加入分组。

## 5. 个股详情与 AI 智能评级数据

当用户选择股票后，前端调用：

```text
GET /api/stocks/detail?symbol=600519&market=CN&secid=1.600519
GET /api/stocks/detail?symbol=00700&market=HK&secid=116.00700
GET /api/stocks/detail?symbol=AAPL&market=US&secid=105.AAPL
```

接口返回：

- 当前价格、涨跌幅、成交量、市值
- 可获得的最近 140 个交易日 K 线
- `indicators`：与 K 线数组按下标一一对齐的 MA、MACD、RSI 和布林带序列
- 主力净流入、主力净占比、超大单和大单资金字段
- `analysis`：评分、买入评级、卖出评级、置信度、依据摘要与风险声明

当前数据来源：

- A 股、港股、美股搜索、即时行情和资金字段：东方财富公开行情接口
- 可取得的日线：腾讯行情接口

服务端先用真实数据计算可解释的量化评级，综合资金流、均线、MACD、RSI 与成交量生成买入/卖出研究评级。日线不足时不会把演示图当作真实依据，置信度将相应下降。所有评级仅用于研究辅助，不构成投资建议。

`indicators` 示例结构：

```json
{
  "ma": {
    "ma5": [null, null, null, null, 102.0],
    "ma20": [null, null, null, null, null]
  },
  "macd": {
    "dif": [0.0, 0.0798],
    "dea": [0.0, 0.016],
    "histogram": [0.0, 0.0638]
  },
  "rsi": {
    "rsi14": [null, null]
  },
  "boll": {
    "mid": [null, null],
    "upper": [null, null],
    "lower": [null, null]
  }
}
```

所有指标数组长度均等于 `bars.length`。MA 和布林带在窗口不足时返回 `null`；MACD 从首根 K 线开始返回 EMA 递推值；布林带使用 20 日中轨和 2 倍总体标准差。`analysis.indicators` 仍保留为评级摘要的末值字段。

### 可选 OpenAI 解读

启动 API 前设置 `OPENAI_API_KEY` 后，后端会调用 OpenAI Responses API 对已经计算完成的评级补充一段风险摘要；模型不会修改分数或新增行情事实。模型可通过 `OPENAI_MODEL` 配置，默认值为 `gpt-5.4-mini`。

## 6. 接入其他数据源的位置

当前后端入口：

```text
backend/server.py
```

主要函数：

- `search_stocks(query, market)`：股票搜索
- `market_detail(symbol, market, secid)`：获取真实详情、日线和评级
- `build_analysis(stock, bars, flow)`：生成买入/卖出量化评级
- `calculate_indicators(bars)`：计算与日 K 对齐的 MA、MACD、RSI 和布林带序列
- `augment_with_openai(analysis, stock)`：可选的大模型风险解读

如果要换成 Tushare、AkShare、Finnhub 或 Alpha Vantage，优先替换详情与搜索的数据源实现，保持接口返回格式不变，前端就不用大改。
