# 系统架构

## 总体流程

```mermaid
flowchart LR
    Sources["数据源<br/>API / Web / WebSocket"] --> Ingestion["数据获取模块"]
    Ingestion --> Cleaning["数据清洗与标准化"]
    Cleaning --> Storage["数据库 / 缓存"]
    Storage --> Analysis["指标计算 / 策略 / 回测"]
    Analysis --> Storage
    Storage --> API["后端 API"]
    API --> Web["Web 前端"]
    Analysis --> Alert["告警模块"]
```

## 后端分层

- `api`：REST API、请求参数校验、响应序列化
- `datasources`：不同股票数据源适配器
- `ingestion`：定时抓取、增量同步、网页解析
- `models`：数据库模型
- `services`：业务服务，组合数据源、指标和存储逻辑
- `analysis`：技术指标、策略筛选、回测
- `alerts`：告警规则和通知通道

## 数据源适配器设计

每个数据源实现统一接口，便于替换和组合。

```python
class MarketDataProvider:
    def get_quote(self, symbol: str) -> dict:
        ...

    def get_history(self, symbol: str, start: str, end: str, interval: str) -> list[dict]:
        ...

    def get_financials(self, symbol: str) -> dict:
        ...
```

## 数据标准化建议

- 股票代码统一为 `market:symbol`，例如 `US:AAPL`、`CN:600519`
- 时间统一存储为 UTC 或交易所本地日期
- 金额统一为原始币种，并额外保存币种字段
- 成交量统一为股数，成交额统一为货币金额

## 前端页面建议

- 行情总览：市场指数、关注列表、异动股票
- 个股详情：K 线、成交量、指标、财务摘要、新闻
- 策略中心：策略列表、参数编辑、选股结果
- 回测页面：收益曲线、交易明细、指标统计
- 告警中心：告警规则、触发记录、通知状态

