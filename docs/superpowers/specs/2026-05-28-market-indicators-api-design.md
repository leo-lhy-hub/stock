# 行情指标 REST API 设计

## 目标

为 StockT 的个股详情提供服务端计算的 MA、MACD、RSI 和布林带序列，使前端可以基于真实日 K 数据读取并绘制技术指标，而不是对真实行情在浏览器端重复计算。

## 当前背景

- 后端 `backend/server.py` 已提供 `GET /api/stocks/detail`，返回当前行情、最近最多 140 根真实日 K、资金流和研究评级。
- 后端评级已计算 `ma5`、`ma20`、`rsi14` 与 `macdHistogram` 的末值，但没有提供完整序列，也没有计算布林带。
- 前端 `frontend/app.js` 会对图表所用 K 线自行计算全部指标；这会导致真实行情与评级使用两处指标实现。

## 方案选择

采用扩展现有 `GET /api/stocks/detail` 的方案，而不是新增独立指标接口。

理由：

- 页面在选择股票时已经请求详情，行情和派生指标来自同一批日 K，单请求即可渲染。
- 当前数据量最多 140 根日 K，随详情返回指标序列的响应开销很小。
- 保留既有搜索和评级契约，仅增加 `indicators` 字段，对现有调用方兼容。

## 后端职责

后端新增可独立测试的技术指标序列计算逻辑，输入为按交易日升序排列的 `bars`，以 `close` 为指标基准，输出长度与 `bars` 完全一致的指标数组。

### MA

- 计算 `MA5` 与 `MA20`，使用窗口内收盘价的简单移动平均。
- 在窗口未满前返回 `null`。

### MACD

- 使用 `EMA12`、`EMA26` 和信号线 `DEA9`。
- `DIF = EMA12 - EMA26`。
- `DEA = EMA(DIF, 9)`。
- `histogram = DIF - DEA`，与现有前端和评级逻辑保持一致，不额外乘以 2。
- EMA 从首个收盘价开始递推，因此序列从第一根日 K 起有数值。

### RSI

- 提供 `RSI14`，采用现有前端行为：每个有效点以最近 14 个价格变动计算简单平均涨跌。
- 前 14 根日 K 返回 `null`。
- 无下跌时返回 `100`；无上涨且存在下跌时返回 `0`。

### 布林带

- 提供 `BOLL20`，中轨为 `MA20`。
- 标准差使用窗口总体方差，即除以窗口大小 `20`。
- 上轨和下轨分别为 `mid + 2 * deviation` 与 `mid - 2 * deviation`。
- 前 19 根日 K 的三个轨道均返回 `null`。

所有数值响应统一舍入到小数点后 4 位，`null` 不变，以降低 JSON 噪声并保持画图精度。

## API 契约

现有请求保持不变：

```text
GET /api/stocks/detail?symbol=600519&market=CN&secid=1.600519
```

响应在既有字段基础上新增 `indicators`：

```json
{
  "stock": {},
  "bars": [
    {
      "date": "2026-05-21",
      "open": 100.0,
      "close": 100.0,
      "high": 102.0,
      "low": 99.0,
      "volume": 123400
    },
    {"date": "2026-05-22", "open": 100.0, "close": 101.0, "high": 102.0, "low": 99.5, "volume": 125000},
    {"date": "2026-05-25", "open": 101.0, "close": 102.0, "high": 103.0, "low": 100.5, "volume": 126000},
    {"date": "2026-05-26", "open": 102.0, "close": 103.0, "high": 104.0, "low": 101.5, "volume": 127000},
    {"date": "2026-05-27", "open": 103.0, "close": 104.0, "high": 105.0, "low": 102.5, "volume": 128000}
  ],
  "indicators": {
    "ma": {
      "ma5": [null, null, null, null, 102.0],
      "ma20": [null, null, null, null, null]
    },
    "macd": {
      "dif": [0.0, 0.0798, 0.2211, 0.4091, 0.6315],
      "dea": [0.0, 0.016, 0.057, 0.1274, 0.2282],
      "histogram": [0.0, 0.0638, 0.1641, 0.2817, 0.4033]
    },
    "rsi": {
      "rsi14": [null, null, null, null, null]
    },
    "boll": {
      "mid": [null, null, null, null, null],
      "upper": [null, null, null, null, null],
      "lower": [null, null, null, null, null]
    }
  },
  "capitalFlow": {},
  "analysis": {},
  "source": "东方财富实时行情与资金字段 / 腾讯日线"
}
```

约束：

- `indicators` 中每个数组长度必须等于 `bars.length`。
- 没有日 K 时，所有指标数组为空数组；接口仍返回结构完整的 `indicators` 对象。
- `analysis.indicators` 保留为研究评级的最新摘要字段，以免破坏现有评级 UI 和可选 AI 解读输入。

## 前端数据流

- `loadStockDetail` 将接口返回的 `bars` 与 `indicators` 一同存入当前股票对象。
- 当存在真实 `bars` 且存在对齐的服务端 `indicators` 时，图表和指标卡片将服务端序列转换为当前渲染函数期望的结构后使用。
- 本地 `sma`、`macd`、`rsi`、`boll` 继续服务于内置演示走势以及接口失败时的占位展示，不再作为真实日 K 的主指标来源。
- 页面已有的指标开关、K 线与评级展示方式保持不变。

## 错误处理与兼容

- 参数校验与外部数据源错误状态沿用现有接口行为。
- 指标计算只依赖成功取得的规范化 K 线，不引入新的外部请求。
- 若后端升级后前端接收到缺失或长度不匹配的 `indicators`，前端回退到本地计算，避免图表空白；该回退只用于兼容或故障恢复。

## 测试与验证

后端添加标准库测试，避免给当前零依赖服务引入新的运行依赖：

- 固定收盘价样本验证 MA5、MA20、MACD、RSI14 与 BOLL20 的关键值。
- 验证不足窗口产生 `null`，空 bars 产生空数组。
- 用替换外部行情调用的测试验证 `market_detail` 返回与 `bars` 对齐的 `indicators`。

前端验证：

- 检查详情加载会保存 `payload.indicators`，并在真实 bars 存在时优先使用服务端指标。
- 启动 API 并请求真实或桩化详情响应，确认 JSON 包含行情和完整指标字段。

## 非目标

- 本次不增加新的独立 `/api/stocks/indicators` 路由。
- 本次不引入数据库、FastAPI 迁移、用户可调指标参数或新的数据源。
- 本次不改变研究评级算法含义，也不将指标视作投资建议。
