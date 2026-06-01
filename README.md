# StockT 股票数据分析平台

StockT 是一个面向个人和小团队使用的股票数据获取、指标分析、策略回测与可视化平台。项目优先采用轻量架构，先支持 SQLite 本地存储和 Web 前端展示，后续可扩展到 PostgreSQL、Redis、实时 WebSocket 和更多数据源。

## 核心模块

### 1. 股票数据源

支持官方 API 和网页抓取两类数据来源。

- 官方 API：Yahoo Finance、Tushare、Alpha Vantage、Finnhub
- 网页抓取：新闻、公告、个股页面
- 数据类型：
  - 实时行情：价格、涨跌幅、成交量
  - 历史 K 线：日线、周线、月线，后续可扩展分钟线
  - 财务数据：EPS、净利润、营收、ROE 等
  - 新闻、公告、研报：可选扩展

### 2. 数据获取模块

负责从 API、网页或实时通道拉取原始数据，并将数据清洗为统一格式。

- 定时抓取 API 数据
- WebSocket 实时行情接入
- 网页抓取与解析：BeautifulSoup / Selenium
- 数据清洗：
  - 去掉空值和异常值
  - 转换日期格式
  - 统一价格、成交量、金额单位
  - 标准化股票代码和交易市场

### 3. 数据处理与分析模块

负责基于历史行情和财务数据计算指标、执行策略和生成告警。

- 技术指标：
  - 均线 MA
  - MACD
  - RSI
  - 布林带
- 自定义选股策略：
  - 多指标组合筛选
  - 财务条件筛选
  - 成交量、趋势、突破类规则
- 策略回测：
  - 使用历史数据验证选股策略
  - 输出收益率、最大回撤、胜率、交易次数等结果
- 告警逻辑：
  - 价格突破
  - 涨跌幅突破
  - 成交量异常
  - 指标金叉、死叉或区间突破

### 4. 数据库与缓存

用于存储历史行情、财务数据、策略配置、指标结果和告警记录。

- 默认数据库：SQLite
- 可扩展数据库：MySQL / PostgreSQL
- 可选缓存：Redis
- 主要数据表：
  - `stocks`：股票基础信息
  - `quotes`：实时行情快照
  - `daily_bars`：历史 K 线
  - `financials`：财务数据
  - `indicators`：指标计算结果
  - `strategies`：选股策略配置
  - `backtests`：回测结果
  - `alerts`：告警规则和触发记录

### 5. 可视化与前端展示

Web 前端用于展示行情、K 线、指标、策略结果和回测表现。

- 前端框架：React 或 Vue
- 图表库：
  - ECharts
  - Chart.js
  - TradingView Lightweight Charts
- 展示内容：
  - K 线图
  - 成交量图
  - 技术指标图
  - 自定义选股结果列表
  - 回测收益曲线
- 交互功能：
  - 策略参数调整
  - 个股筛选
  - 历史数据滚动查看
  - 指标开关和参数编辑

## 推荐技术栈

- 后端：Python + FastAPI
- 定时任务：APScheduler
- 抓取解析：requests、BeautifulSoup、Selenium
- 数据处理：pandas、numpy
- 技术指标：pandas-ta 或自研指标函数
- 数据库：SQLite 起步，SQLAlchemy 作为 ORM
- 前端：React + TypeScript + Vite
- 图表：TradingView Lightweight Charts + ECharts

## 初始开发路线

1. 搭建 FastAPI 后端和 SQLite 数据库。
2. 接入一个稳定数据源，优先实现历史 K 线拉取。
3. 建立股票、行情、K 线三类基础数据表。
4. 实现 MA、MACD、RSI、布林带指标计算。
5. 提供 REST API 给前端读取行情和指标数据。
6. 搭建 React 前端，先实现个股搜索、K 线图和指标展示。
7. 增加自定义选股策略与回测模块。
8. 增加告警规则和定时任务。

