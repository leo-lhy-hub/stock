const stocks = [
  {
    symbol: "AAPL",
    name: "Apple Inc.",
    market: "US",
    exchange: "NASDAQ",
    currency: "$",
    price: 214.32,
    change: 1.82,
    volume: 68240000,
    marketCap: "3.29T",
    financials: { eps: "6.43", netProfit: "100.39B", revenue: "385.71B", roe: "156.0%" },
    news: [
      ["新品周期推动硬件需求回暖", "供应链数据暗示下季度出货预期上调。"],
      ["服务收入保持双位数增长", "订阅、支付和云服务继续拉动毛利率。"],
      ["董事会批准新的回购计划", "资本回报维持稳定节奏。"],
    ],
  },
  {
    symbol: "MSFT",
    name: "Microsoft Corp.",
    market: "US",
    exchange: "NASDAQ",
    currency: "$",
    price: 437.91,
    change: 0.94,
    volume: 24710000,
    marketCap: "3.25T",
    financials: { eps: "11.80", netProfit: "88.14B", revenue: "236.58B", roe: "37.1%" },
    news: [
      ["云业务订单保持稳健", "Azure 企业客户扩张继续支撑收入。"],
      ["AI 基础设施投入提升", "资本开支加速但长期需求仍强。"],
      ["生产力软件续约率改善", "商业订阅价格弹性良好。"],
    ],
  },
  {
    symbol: "NVDA",
    name: "NVIDIA Corp.",
    market: "US",
    exchange: "NASDAQ",
    currency: "$",
    price: 128.04,
    change: 3.16,
    volume: 198630000,
    marketCap: "3.15T",
    financials: { eps: "2.95", netProfit: "53.01B", revenue: "96.31B", roe: "93.4%" },
    news: [
      ["数据中心芯片需求延续高景气", "云厂商采购节奏仍是市场焦点。"],
      ["新一代 GPU 产能逐步释放", "分析师关注毛利率变化。"],
      ["边缘 AI 应用落地加速", "汽车和机器人业务提供增量想象。"],
    ],
  },
  {
    symbol: "600519",
    name: "贵州茅台",
    market: "CN",
    exchange: "上交所",
    aliases: ["600519.SH", "贵州茅台", "茅台", "Kweichow Moutai"],
    currency: "¥",
    price: 1672.48,
    change: -0.72,
    volume: 2260000,
    marketCap: "2.10T",
    financials: { eps: "59.49", netProfit: "747.34亿", revenue: "1505.60亿", roe: "34.2%" },
    news: [
      ["渠道库存保持温和", "批价走势成为短期观察重点。"],
      ["直营占比继续提升", "产品结构改善支撑盈利质量。"],
      ["年度分红预案公布", "现金流表现稳定。"],
    ],
  },
  {
    symbol: "300750",
    name: "宁德时代",
    market: "CN",
    exchange: "深交所",
    aliases: ["300750.SZ", "宁德时代", "CATL"],
    currency: "¥",
    price: 214.85,
    change: 2.24,
    volume: 31800000,
    marketCap: "9450亿",
    financials: { eps: "10.03", netProfit: "441.21亿", revenue: "4009.17亿", roe: "24.8%" },
    news: [
      ["动力电池装机份额回升", "海外客户订单恢复增长。"],
      ["储能业务毛利率改善", "大项目交付进入确认阶段。"],
      ["新材料降本效果显现", "单位成本继续下行。"],
    ],
  },
  {
    symbol: "0700",
    name: "腾讯控股",
    market: "HK",
    exchange: "港交所",
    aliases: ["0700.HK", "700.HK", "腾讯", "腾讯控股", "Tencent"],
    currency: "HK$",
    price: 386.2,
    change: 1.28,
    volume: 21940000,
    marketCap: "3.58T",
    financials: { eps: "17.66", netProfit: "1576.88亿", revenue: "6090.15亿", roe: "17.4%" },
    news: [
      ["游戏流水环比改善", "重点产品更新提升用户活跃。"],
      ["广告业务受益视频号生态", "商业化效率持续提高。"],
      ["云和企业服务稳步修复", "高质量收入占比提升。"],
    ],
  },
  {
    symbol: "000001",
    name: "平安银行",
    market: "CN",
    exchange: "深交所",
    aliases: ["000001.SZ", "平安银行", "Ping An Bank"],
    currency: "¥",
    price: 11.42,
    change: 0.53,
    volume: 84200000,
    marketCap: "2216亿",
    financials: { eps: "2.35", netProfit: "464.55亿", revenue: "1646.99亿", roe: "10.8%" },
    news: [
      ["息差压力边际缓和", "零售资产质量成为银行板块观察重点。"],
      ["分红率保持稳定", "资本充足率维持在合理区间。"],
      ["财富管理业务修复", "中间收入降幅有所收窄。"],
    ],
  },
  {
    symbol: "000858",
    name: "五粮液",
    market: "CN",
    exchange: "深交所",
    aliases: ["000858.SZ", "五粮液", "Wuliangye"],
    currency: "¥",
    price: 138.76,
    change: -0.34,
    volume: 15400000,
    marketCap: "5386亿",
    financials: { eps: "7.79", netProfit: "302.11亿", revenue: "832.72亿", roe: "24.5%" },
    news: [
      ["高端白酒需求平稳", "渠道价格和动销节奏仍需跟踪。"],
      ["产品结构持续优化", "核心单品贡献主要利润。"],
      ["费用投放更加克制", "经营现金流保持健康。"],
    ],
  },
  {
    symbol: "601318",
    name: "中国平安",
    market: "CN",
    exchange: "上交所",
    aliases: ["601318.SH", "中国平安", "Ping An Insurance"],
    currency: "¥",
    price: 44.18,
    change: 1.08,
    volume: 51600000,
    marketCap: "8050亿",
    financials: { eps: "5.12", netProfit: "856.65亿", revenue: "9137.89亿", roe: "11.6%" },
    news: [
      ["寿险新业务价值改善", "代理人产能提升带动质量修复。"],
      ["投资端随市场回暖", "权益资产弹性成为短期变量。"],
      ["医疗养老生态扩展", "综合金融客户黏性继续增强。"],
    ],
  },
  {
    symbol: "0005",
    name: "汇丰控股",
    market: "HK",
    exchange: "港交所",
    aliases: ["0005.HK", "5.HK", "汇丰", "汇丰控股", "HSBC"],
    currency: "HK$",
    price: 68.95,
    change: 0.66,
    volume: 28700000,
    marketCap: "1.24T",
    financials: { eps: "1.15", netProfit: "303.48亿", revenue: "661.00亿", roe: "14.6%" },
    news: [
      ["利率环境支撑净息收入", "管理层继续强调资本回报。"],
      ["亚洲业务贡献稳定", "香港市场贷款需求逐步恢复。"],
      ["回购计划持续执行", "股东回报预期较强。"],
    ],
  },
  {
    symbol: "9988",
    name: "阿里巴巴-W",
    market: "HK",
    exchange: "港交所",
    aliases: ["9988.HK", "阿里", "阿里巴巴", "Alibaba", "BABA"],
    currency: "HK$",
    price: 82.35,
    change: 2.03,
    volume: 75600000,
    marketCap: "1.58T",
    financials: { eps: "7.84", netProfit: "713.32亿", revenue: "9411.68亿", roe: "8.9%" },
    news: [
      ["电商主站投入加大", "用户增长和货币化效率同步观察。"],
      ["云业务恢复增长", "AI 相关需求带来新订单。"],
      ["国际业务维持高增", "跨境平台继续扩大规模。"],
    ],
  },
  {
    symbol: "3690",
    name: "美团-W",
    market: "HK",
    exchange: "港交所",
    aliases: ["3690.HK", "美团", "Meituan"],
    currency: "HK$",
    price: 126.8,
    change: -1.11,
    volume: 41200000,
    marketCap: "7820亿",
    financials: { eps: "3.18", netProfit: "193.12亿", revenue: "2767.45亿", roe: "13.2%" },
    news: [
      ["本地生活竞争仍激烈", "补贴效率和订单增长是主要焦点。"],
      ["到店酒旅需求恢复", "高频消费场景保持韧性。"],
      ["即时零售品类扩张", "履约效率继续改善。"],
    ],
  },
];

let selectedSymbol = "AAPL";
let selectedMarket = "all";
let selectedGroup = "all";
let selectedTargetGroup = "watch";
let selectedRange = 60;
let selectedTheme = "ai";
let enabledIndicators = new Set(["ma", "boll", "macd", "rsi"]);
let searchTimer = null;
let searchRequestId = 0;
let zhituSearchTimer = null;
let backtestRequestId = 0;
let currentBacktestResult = null;
let alertSymbol = "";
const API_BASE = window.STOCKT_CONFIG?.API_BASE || "http://127.0.0.1:8000";
const stockNameDirectory = [
  ["600000", "浦发银行", "CN", "上交所", ["600000.SH", "浦发", "Shanghai Pudong Development Bank"]],
  ["600009", "上海机场", "CN", "上交所", ["600009.SH", "上海机场"]],
  ["600028", "中国石化", "CN", "上交所", ["600028.SH", "中石化", "Sinopec"]],
  ["600030", "中信证券", "CN", "上交所", ["600030.SH", "中信证券", "CITIC Securities"]],
  ["600036", "招商银行", "CN", "上交所", ["600036.SH", "招行", "招商银行", "CMB"]],
  ["600276", "恒瑞医药", "CN", "上交所", ["600276.SH", "恒瑞"]],
  ["600309", "万华化学", "CN", "上交所", ["600309.SH", "万华"]],
  ["600436", "片仔癀", "CN", "上交所", ["600436.SH", "片仔癀"]],
  ["600519", "贵州茅台", "CN", "上交所", ["600519.SH", "茅台", "贵州茅台"]],
  ["600887", "伊利股份", "CN", "上交所", ["600887.SH", "伊利"]],
  ["601166", "兴业银行", "CN", "上交所", ["601166.SH", "兴业银行"]],
  ["601318", "中国平安", "CN", "上交所", ["601318.SH", "中国平安", "平安"]],
  ["601398", "工商银行", "CN", "上交所", ["601398.SH", "工行", "ICBC"]],
  ["601857", "中国石油", "CN", "上交所", ["601857.SH", "中石油", "PetroChina"]],
  ["601899", "紫金矿业", "CN", "上交所", ["601899.SH", "紫金"]],
  ["000001", "平安银行", "CN", "深交所", ["000001.SZ", "平安银行"]],
  ["000002", "万科A", "CN", "深交所", ["000002.SZ", "万科", "万科A"]],
  ["000333", "美的集团", "CN", "深交所", ["000333.SZ", "美的"]],
  ["000538", "云南白药", "CN", "深交所", ["000538.SZ", "云南白药"]],
  ["000651", "格力电器", "CN", "深交所", ["000651.SZ", "格力"]],
  ["000858", "五粮液", "CN", "深交所", ["000858.SZ", "五粮液"]],
  ["002415", "海康威视", "CN", "深交所", ["002415.SZ", "海康"]],
  ["002594", "比亚迪", "CN", "深交所", ["002594.SZ", "比亚迪", "BYD"]],
  ["002714", "牧原股份", "CN", "深交所", ["002714.SZ", "牧原"]],
  ["300059", "东方财富", "CN", "深交所", ["300059.SZ", "东方财富"]],
  ["300124", "汇川技术", "CN", "深交所", ["300124.SZ", "汇川"]],
  ["300274", "阳光电源", "CN", "深交所", ["300274.SZ", "阳光电源"]],
  ["300750", "宁德时代", "CN", "深交所", ["300750.SZ", "宁德时代", "CATL"]],
  ["0005", "汇丰控股", "HK", "港交所", ["0005.HK", "5.HK", "汇丰", "HSBC"]],
  ["0388", "香港交易所", "HK", "港交所", ["0388.HK", "388.HK", "港交所", "HKEX"]],
  ["0700", "腾讯控股", "HK", "港交所", ["0700.HK", "700.HK", "腾讯", "Tencent"]],
  ["0939", "建设银行", "HK", "港交所", ["0939.HK", "939.HK", "建行", "CCB"]],
  ["0941", "中国移动", "HK", "港交所", ["0941.HK", "941.HK", "中国移动"]],
  ["1299", "友邦保险", "HK", "港交所", ["1299.HK", "友邦", "AIA"]],
  ["1810", "小米集团-W", "HK", "港交所", ["1810.HK", "小米", "Xiaomi"]],
  ["2269", "药明生物", "HK", "港交所", ["2269.HK", "药明生物"]],
  ["2318", "中国平安", "HK", "港交所", ["2318.HK", "中国平安H", "平安H"]],
  ["3690", "美团-W", "HK", "港交所", ["3690.HK", "美团", "Meituan"]],
  ["9618", "京东集团-SW", "HK", "港交所", ["9618.HK", "京东", "JD"]],
  ["9988", "阿里巴巴-W", "HK", "港交所", ["9988.HK", "阿里", "阿里巴巴", "Alibaba"]],
  ["9999", "网易-S", "HK", "港交所", ["9999.HK", "网易", "NetEase"]],
];
const groups = [
  { id: "watch", name: "自选", symbols: ["AAPL", "600519"] },
  { id: "growth", name: "成长", symbols: ["NVDA", "300750"] },
  { id: "observe", name: "观察", symbols: ["MSFT", "0700"] },
];

const el = {
  stockList: document.querySelector("#stockList"),
  stockSearch: document.querySelector("#stockSearch"),
  searchStatus: document.querySelector("#searchStatus"),
  groupTabs: document.querySelector("#groupTabs"),
  groupHint: document.querySelector("#groupHint"),
  groupForm: document.querySelector("#groupForm"),
  groupNameInput: document.querySelector("#groupNameInput"),
  targetGroupSelect: document.querySelector("#targetGroupSelect"),
  marketLabel: document.querySelector("#marketLabel"),
  stockTitle: document.querySelector("#stockTitle"),
  lastPrice: document.querySelector("#lastPrice"),
  changeValue: document.querySelector("#changeValue"),
  volumeValue: document.querySelector("#volumeValue"),
  marketCapValue: document.querySelector("#marketCapValue"),
  priceChart: document.querySelector("#priceChart"),
  volumeChart: document.querySelector("#volumeChart"),
  chartSource: document.querySelector("#chartSource"),
  indicatorGrid: document.querySelector("#indicatorGrid"),
  financialGrid: document.querySelector("#financialGrid"),
  signalText: document.querySelector("#signalText"),
  newsList: document.querySelector("#newsList"),
  minChange: document.querySelector("#minChange"),
  minChangeValue: document.querySelector("#minChangeValue"),
  maxRsi: document.querySelector("#maxRsi"),
  maxRsiValue: document.querySelector("#maxRsiValue"),
  strategyResults: document.querySelector("#strategyResults"),
  strategyStatus: document.querySelector("#strategyStatus"),
  aiScore: document.querySelector("#aiScore"),
  buyRating: document.querySelector("#buyRating"),
  sellRating: document.querySelector("#sellRating"),
  ratingConfidence: document.querySelector("#ratingConfidence"),
  tradeSignal: document.querySelector("#tradeSignal"),
  aiSummary: document.querySelector("#aiSummary"),
  aiInsights: document.querySelector("#aiInsights"),
  analysisSource: document.querySelector("#analysisSource"),
  alertPrice: document.querySelector("#alertPrice"),
  alertChange: document.querySelector("#alertChange"),
  alertVolume: document.querySelector("#alertVolume"),
  alertStatus: document.querySelector("#alertStatus"),
  alertList: document.querySelector("#alertList"),
  anomalyStatus: document.querySelector("#anomalyStatus"),
  anomalyList: document.querySelector("#anomalyList"),
  themeTabs: document.querySelector("#themeTabs"),
  hotStatus: document.querySelector("#hotStatus"),
  hotResults: document.querySelector("#hotResults"),
  zhituStatus: document.querySelector("#zhituStatus"),
  zhituStatusMessage: document.querySelector("#zhituStatusMessage"),
  zhituConfigured: document.querySelector("#zhituConfigured"),
  zhituReachable: document.querySelector("#zhituReachable"),
  zhituCheckedAt: document.querySelector("#zhituCheckedAt"),
  zhituStockSearch: document.querySelector("#zhituStockSearch"),
  zhituStockRefresh: document.querySelector("#zhituStockRefresh"),
  zhituStockStatus: document.querySelector("#zhituStockStatus"),
  zhituStockResults: document.querySelector("#zhituStockResults"),
  backtestForm: document.querySelector("#backtestForm"),
  backtestStatus: document.querySelector("#backtestStatus"),
  backtestSymbol: document.querySelector("#backtestSymbol"),
  backtestMarket: document.querySelector("#backtestMarket"),
  backtestStart: document.querySelector("#backtestStart"),
  backtestEnd: document.querySelector("#backtestEnd"),
  backtestCash: document.querySelector("#backtestCash"),
  backtestShort: document.querySelector("#backtestShort"),
  backtestLong: document.querySelector("#backtestLong"),
  backtestBenchmark: document.querySelector("#backtestBenchmark"),
  backtestCommission: document.querySelector("#backtestCommission"),
  backtestSlippage: document.querySelector("#backtestSlippage"),
  backtestStrategy: document.querySelector("#backtestStrategy"),
  backtestSummary: document.querySelector("#backtestSummary"),
  backtestEquityChart: document.querySelector("#backtestEquityChart"),
  backtestDrawdownChart: document.querySelector("#backtestDrawdownChart"),
  backtestTrades: document.querySelector("#backtestTrades"),
  backtestPositions: document.querySelector("#backtestPositions"),
};

function seededRandom(seed) {
  let value = seed % 2147483647;
  return () => {
    value = (value * 16807) % 2147483647;
    return (value - 1) / 2147483646;
  };
}

function buildBars(stock, count = 140) {
  const seed = stock.symbol.split("").reduce((sum, char) => sum + char.charCodeAt(0), 0);
  const random = seededRandom(seed);
  const bars = [];
  let close = stock.price * (0.82 + random() * 0.22);
  for (let index = 0; index < count; index += 1) {
    const drift = stock.change / 100 / 7;
    const move = (random() - 0.47) * 0.035 + drift;
    const open = close;
    close = Math.max(stock.price * 0.45, open * (1 + move));
    const high = Math.max(open, close) * (1 + random() * 0.018);
    const low = Math.min(open, close) * (1 - random() * 0.018);
    const volume = stock.volume * (0.58 + random() * 0.95);
    bars.push({ open, high, low, close, volume });
  }
  const scale = stock.price / bars[bars.length - 1].close;
  return bars.map((bar, index) => ({
    date: new Date(Date.now() - (count - index) * 86400000),
    open: bar.open * scale,
    high: bar.high * scale,
    low: bar.low * scale,
    close: bar.close * scale,
    volume: bar.volume,
  }));
}

function sma(values, period) {
  return values.map((_, index) => {
    if (index < period - 1) return null;
    const slice = values.slice(index - period + 1, index + 1);
    return slice.reduce((sum, value) => sum + value, 0) / period;
  });
}

function ema(values, period) {
  const factor = 2 / (period + 1);
  let previous = values[0];
  return values.map((value, index) => {
    previous = index === 0 ? value : value * factor + previous * (1 - factor);
    return previous;
  });
}

function rsi(values, period = 14) {
  return values.map((_, index) => {
    if (index < period) return null;
    let gains = 0;
    let losses = 0;
    for (let cursor = index - period + 1; cursor <= index; cursor += 1) {
      const delta = values[cursor] - values[cursor - 1];
      if (delta >= 0) gains += delta;
      else losses -= delta;
    }
    if (losses === 0) return 100;
    const rs = gains / losses;
    return 100 - 100 / (1 + rs);
  });
}

function boll(values, period = 20) {
  const mid = sma(values, period);
  return values.map((_, index) => {
    if (index < period - 1) return { mid: null, upper: null, lower: null };
    const slice = values.slice(index - period + 1, index + 1);
    const average = mid[index];
    const variance = slice.reduce((sum, value) => sum + (value - average) ** 2, 0) / period;
    const deviation = Math.sqrt(variance);
    return { mid: average, upper: average + deviation * 2, lower: average - deviation * 2 };
  });
}

function macd(values) {
  const fast = ema(values, 12);
  const slow = ema(values, 26);
  const dif = values.map((_, index) => fast[index] - slow[index]);
  const dea = ema(dif, 9);
  const histogram = dif.map((value, index) => value - dea[index]);
  return { dif, dea, histogram };
}

function hasAlignedServerIndicators(indicators, barCount) {
  if (!indicators || !barCount) return false;
  const series = [
    indicators.ma?.ma5,
    indicators.ma?.ma20,
    indicators.macd?.dif,
    indicators.macd?.dea,
    indicators.macd?.histogram,
    indicators.rsi?.rsi14,
    indicators.boll?.mid,
    indicators.boll?.upper,
    indicators.boll?.lower,
  ];
  return series.every((item) => Array.isArray(item) && item.length === barCount);
}

function chartIndicators(stock, bars, closes) {
  if (hasAlignedServerIndicators(stock.indicators, bars.length)) {
    const start = Math.max(0, bars.length - closes.length);
    const ma5 = stock.indicators.ma.ma5.slice(start);
    const ma20 = stock.indicators.ma.ma20.slice(start);
    const macdValues = {
      dif: stock.indicators.macd.dif.slice(start),
      dea: stock.indicators.macd.dea.slice(start),
      histogram: stock.indicators.macd.histogram.slice(start),
    };
    const rsiValues = stock.indicators.rsi.rsi14.slice(start);
    const bollMid = stock.indicators.boll.mid.slice(start);
    const bollUpper = stock.indicators.boll.upper.slice(start);
    const bollLower = stock.indicators.boll.lower.slice(start);
    const bollValues = bollMid.map((mid, index) => ({
      mid,
      upper: bollUpper[index],
      lower: bollLower[index],
    }));
    return { ma5, ma20, bollValues, macdValues, rsiValues };
  }

  return {
    ma5: sma(closes, 5),
    ma20: sma(closes, 20),
    bollValues: boll(closes, 20),
    macdValues: macd(closes),
    rsiValues: rsi(closes),
  };
}

function formatNumber(value) {
  if (value >= 1e8) return `${(value / 1e8).toFixed(2)}亿`;
  if (value >= 1e6) return `${(value / 1e6).toFixed(2)}M`;
  if (value >= 1e4) return `${(value / 1e4).toFixed(2)}万`;
  return Math.round(value).toLocaleString();
}

function average(values) {
  return values.reduce((sum, value) => sum + value, 0) / values.length;
}

function pct(value) {
  return `${value >= 0 ? "+" : ""}${value.toFixed(2)}%`;
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function formatMoney(value) {
  const number = Number(value);
  if (!Number.isFinite(number)) return "--";
  return number.toLocaleString("zh-CN", { maximumFractionDigits: 2 });
}

function formatRatio(value, signed = false) {
  const number = Number(value);
  if (!Number.isFinite(number)) return "--";
  const prefix = signed && number > 0 ? "+" : "";
  return `${prefix}${(number * 100).toFixed(2)}%`;
}

function currentStock() {
  return stocks.find((stock) => stock.symbol === selectedSymbol) || stocks[0];
}

function localMatch(stock, query) {
  const aliases = stock.aliases ? stock.aliases.join(" ") : "";
  const text = `${stock.symbol} ${stock.name} ${stock.market} ${stock.exchange} ${aliases}`.toLowerCase();
  return text.includes(query);
}

function marketDefaults(market) {
  const defaults = {
    CN: { currency: "¥", exchange: "A股" },
    HK: { currency: "HK$", exchange: "港交所" },
    US: { currency: "$", exchange: "美股" },
  };
  return defaults[market] || defaults.US;
}

function stockFromDirectoryEntry(entry, source = "本地股票目录") {
  const [symbol, name, market, exchange, aliases] = entry;
  const meta = marketDefaults(market);
  return {
    symbol,
    name,
    market,
    exchange: exchange || meta.exchange,
    aliases,
    currency: meta.currency,
    price: 10,
    change: 0,
    volume: 0,
    marketCap: "N/A",
    financials: { eps: "N/A", netProfit: "N/A", revenue: "N/A", roe: "N/A" },
    news: [
      [source, "该股票来自本地搜索目录；启动 API 后可补全实时行情和财务数据。"],
      ["可加入分组", "点击右侧加号即可加入当前选择的分组。"],
      ["后续数据源", "建议接入 Tushare / AkShare / 港交所证券列表作为完整基础库。"],
    ],
    source,
  };
}

function inferAStockExchange(code) {
  if (/^(600|601|603|605|688|689)/.test(code)) return "上交所";
  if (/^(000|001|002|003|300|301)/.test(code)) return "深交所";
  return "A股";
}

function syntheticStockFromCode(query) {
  const raw = query.trim().toUpperCase().replace(/\s+/g, "");
  let cnCode = "";
  let hkCode = "";

  if (/^\d{6}$/.test(raw)) cnCode = raw;
  if (/^\d{6}\.(SH|SS|SZ)$/.test(raw)) cnCode = raw.slice(0, 6);
  if (/^\d{1,5}$/.test(raw) && raw.length <= 5) hkCode = raw.padStart(4, "0");
  if (/^\d{1,5}\.HK$/.test(raw)) hkCode = raw.split(".")[0].padStart(4, "0");

  if (cnCode) {
    const exchange = inferAStockExchange(cnCode);
    const suffix = exchange === "上交所" ? "SH" : exchange === "深交所" ? "SZ" : "CN";
    return stockFromDirectoryEntry(
      [cnCode, `A股 ${cnCode}`, "CN", exchange, [`${cnCode}.${suffix}`, cnCode]],
      "代码搜索结果"
    );
  }

  if (hkCode) {
    return stockFromDirectoryEntry(
      [hkCode, `港股 ${hkCode}`, "HK", "港交所", [`${hkCode}.HK`, `${Number(hkCode)}.HK`, hkCode]],
      "代码搜索结果"
    );
  }

  return null;
}

function offlineSearchResults(query) {
  const normalized = query.trim().toLowerCase();
  if (!normalized) return [];

  const directoryMatches = stockNameDirectory
    .map((entry) => stockFromDirectoryEntry(entry))
    .filter((stock) => {
      if (selectedMarket !== "all" && stock.market !== selectedMarket) return false;
      return localMatch(stock, normalized);
    });

  const synthetic = syntheticStockFromCode(query);
  const candidates = synthetic ? [...directoryMatches, synthetic] : directoryMatches;
  const seen = new Set();
  return candidates.filter((stock) => {
    if (selectedMarket !== "all" && stock.market !== selectedMarket) return false;
    if (seen.has(stock.symbol)) return false;
    seen.add(stock.symbol);
    return true;
  });
}

function normalizeApiStock(stock) {
  const market = stock.market || "US";
  const meta = marketDefaults(market);
  const price = Number(stock.price || 0);
  return {
    symbol: stock.symbol,
    secid: stock.secid || "",
    name: stock.name || stock.symbol,
    market,
    exchange: stock.exchange || meta.exchange,
    aliases: stock.aliases || [],
    currency: stock.currency || meta.currency,
    price: price > 0 ? price : 10,
    change: Number(stock.change || 0),
    volume: Number(stock.volume || 0),
    marketCap: stock.marketCap || "N/A",
    financials: stock.financials || { eps: "N/A", netProfit: "N/A", revenue: "N/A", roe: "N/A" },
    news: stock.news || [["API 搜索结果", "该股票来自后端搜索接口。"]],
    source: stock.source || "API",
  };
}

function mergeApiStocks(results) {
  results.map(normalizeApiStock).forEach((stock) => {
    const index = stocks.findIndex((item) => item.symbol === stock.symbol);
    if (index >= 0) {
      stocks[index] = { ...stocks[index], ...stock };
    } else {
      stocks.push(stock);
    }
  });
}

function setSearchStatus(text, state = "") {
  el.searchStatus.textContent = text;
  el.searchStatus.className = state;
}

function formatCheckedAt(value) {
  if (!value) return "--";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString("zh-CN", { hour12: false });
}

function renderZhituStockRows(items) {
  if (!items.length) {
    el.zhituStockResults.innerHTML = '<div class="source-result-row"><strong>暂无结果</strong><span>换个关键词试试</span><small></small><small></small></div>';
    return;
  }
  el.zhituStockResults.innerHTML = items
    .map(
      (stock) => `
        <div class="source-result-row">
          <strong>${stock.symbol}</strong>
          <span>${stock.name}</span>
          <small>${stock.exchange}</small>
          <small>${stock.source}</small>
        </div>
      `
    )
    .join("");
}

function renderZhituUnavailable(message) {
  el.zhituStockStatus.textContent = message;
  el.zhituStockResults.innerHTML = '<div class="source-result-row"><strong>不可用</strong><span>后端配置完成后再刷新</span><small></small><small></small></div>';
}

async function loadZhituStatus() {
  el.zhituStatus.textContent = "检查中";
  el.zhituStatusMessage.textContent = "正在连接后端代理";
  try {
    const response = await fetch(`${API_BASE}/api/data-sources/zhitu/status`);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const payload = await response.json();
    el.zhituStatus.textContent = payload.reachable ? "可用" : "不可用";
    el.zhituStatus.className = payload.reachable ? "severity-low" : "severity-mid";
    el.zhituStatusMessage.textContent = payload.message;
    el.zhituConfigured.textContent = payload.configured ? "已配置" : "未配置";
    el.zhituReachable.textContent = payload.reachable ? "已连通" : "未连通";
    el.zhituCheckedAt.textContent = formatCheckedAt(payload.checkedAt);
    if (payload.configured) {
      await loadZhituStocks();
    } else {
      renderZhituUnavailable("未配置 ZHITU_TOKEN，暂不请求智兔数服");
    }
  } catch (error) {
    el.zhituStatus.textContent = "异常";
    el.zhituStatus.className = "severity-high";
    el.zhituStatusMessage.textContent = "后端代理不可用";
    el.zhituConfigured.textContent = "--";
    el.zhituReachable.textContent = "--";
    el.zhituCheckedAt.textContent = "--";
    renderZhituUnavailable("智兔状态检查失败，请确认本地 API 已启动");
  }
}

async function loadZhituStocks() {
  const query = el.zhituStockSearch.value.trim();
  el.zhituStockStatus.textContent = "正在加载沪深 A 股列表...";
  try {
    const response = await fetch(
      `${API_BASE}/api/data-sources/zhitu/hs/stocks?q=${encodeURIComponent(query)}&limit=50`
    );
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.detail || `HTTP ${response.status}`);
    renderZhituStockRows(payload.results || []);
    el.zhituStockStatus.textContent = payload.results?.length
      ? `显示 ${payload.results.length} / ${payload.total} 只 A 股${payload.truncated ? "，可继续搜索缩小范围" : ""}`
      : "智兔已连通，但当前关键词没有匹配结果";
  } catch (error) {
    renderZhituUnavailable(error.message || "智兔股票列表加载失败");
  }
}

function scheduleZhituStockSearch() {
  window.clearTimeout(zhituSearchTimer);
  zhituSearchTimer = window.setTimeout(loadZhituStocks, 320);
}

function backtestPayload() {
  return {
    symbol: el.backtestSymbol.value.trim(),
    market: el.backtestMarket.value,
    startDate: el.backtestStart.value,
    endDate: el.backtestEnd.value,
    strategyType: el.backtestStrategy.value,
    shortWindow: Number(el.backtestShort.value),
    longWindow: Number(el.backtestLong.value),
    initialCash: Number(el.backtestCash.value),
    commissionRate: Number(el.backtestCommission.value),
    slippageRate: Number(el.backtestSlippage.value),
    benchmarkSymbol: el.backtestBenchmark.value.trim() || null,
  };
}

function setBacktestStatus(message, state = "") {
  el.backtestStatus.textContent = message;
  el.backtestStatus.className = state;
}

function renderBacktestSummary(summary) {
  const items = summary
    ? [
        ["期末资产", formatMoney(summary.finalAsset)],
        ["总收益", formatRatio(summary.totalReturn, true)],
        ["年化收益", formatRatio(summary.annualReturn, true)],
        ["基准收益", formatRatio(summary.benchmarkReturn, true)],
        ["最大回撤", formatRatio(summary.maxDrawdown)],
        ["夏普", Number(summary.sharpe || 0).toFixed(2)],
        ["胜率", formatRatio(summary.winRate)],
        ["交易次数", summary.totalTrades],
        ["亏损交易", summary.losingTrades],
        ["初始资金", formatMoney(summary.initialCash)],
      ]
    : [
        ["期末资产", "--"],
        ["总收益", "--"],
        ["年化收益", "--"],
        ["基准收益", "--"],
        ["最大回撤", "--"],
        ["夏普", "--"],
        ["胜率", "--"],
        ["交易次数", "--"],
        ["亏损交易", "--"],
        ["初始资金", "--"],
      ];
  el.backtestSummary.innerHTML = items
    .map(([label, value]) => `<div class="metric"><span>${label}</span><strong>${value}</strong></div>`)
    .join("");
}

function renderBacktestTrades(trades = []) {
  if (!trades.length) {
    el.backtestTrades.innerHTML = '<tr><td colspan="5">本区间暂无交易信号</td></tr>';
    return;
  }
  el.backtestTrades.innerHTML = trades
    .map(
      (trade) => `
        <tr>
          <td>${escapeHtml(trade.tradeDate)}</td>
          <td>${trade.direction === "BUY" ? "买入" : "卖出"}</td>
          <td>${formatMoney(trade.price)}</td>
          <td>${formatMoney(trade.quantity)}</td>
          <td>${formatMoney(trade.cash)}</td>
        </tr>
      `
    )
    .join("");
}

function renderBacktestPositions(positions = []) {
  if (!positions.length) {
    el.backtestPositions.innerHTML = '<tr><td colspan="5">暂无每日资产数据</td></tr>';
    return;
  }
  el.backtestPositions.innerHTML = positions
    .map(
      (position) => `
        <tr>
          <td>${escapeHtml(position.date)}</td>
          <td>${formatMoney(position.cash)}</td>
          <td>${formatMoney(position.position)}</td>
          <td>${formatMoney(position.close)}</td>
          <td>${formatMoney(position.totalAsset)}</td>
        </tr>
      `
    )
    .join("");
}

function drawBacktestLineChart(canvas, series, options = {}) {
  const { ctx, width, height } = setCanvasSize(canvas);
  const padding = { top: 18, right: 54, bottom: 24, left: 10 };
  const allValues = series.flatMap((item) => item.values.filter((value) => Number.isFinite(value)));
  ctx.clearRect(0, 0, width, height);
  drawGrid(ctx, width, height, padding);

  if (!allValues.length) {
    ctx.fillStyle = "#637083";
    ctx.font = "13px Segoe UI, Arial";
    ctx.fillText("暂无可绘制数据", padding.left, padding.top + 18);
    return;
  }

  const min = Math.min(...allValues);
  const max = Math.max(...allValues);
  const range = max - min || 1;
  const maxLength = Math.max(...series.map((item) => item.values.length));
  const xFor = (index) => padding.left + ((width - padding.left - padding.right) * index) / Math.max(1, maxLength - 1);
  const yFor = (value) => padding.top + ((max - value) / range) * (height - padding.top - padding.bottom);

  series.forEach((item) => drawLine(ctx, item.values, item.color, xFor, yFor));
  ctx.fillStyle = "#637083";
  ctx.font = "12px Segoe UI, Arial";
  ctx.fillText(options.valueFormatter ? options.valueFormatter(max) : formatMoney(max), width - 48, padding.top + 4);
  ctx.fillText(options.valueFormatter ? options.valueFormatter(min) : formatMoney(min), width - 48, height - padding.bottom);

  series.forEach((item, index) => {
    ctx.fillStyle = item.color;
    ctx.fillText(item.label, padding.left + index * 88, height - 7);
  });
}

function drawBacktestResult(payload) {
  const equity = payload?.equityCurve || [];
  const drawdowns = payload?.drawdownCurve || [];
  drawBacktestLineChart(el.backtestEquityChart, [
    { label: "策略资产", color: "#2563eb", values: equity.map((item) => Number(item.totalAsset)) },
    { label: "基准资产", color: "#b7791f", values: equity.map((item) => (item.benchmarkAsset == null ? null : Number(item.benchmarkAsset))) },
  ]);
  drawBacktestLineChart(
    el.backtestDrawdownChart,
    [{ label: "回撤", color: "#c9453a", values: drawdowns.map((item) => Number(item.drawdown)) }],
    { valueFormatter: (value) => formatRatio(value) }
  );
}

function renderBacktestResult(payload) {
  currentBacktestResult = payload;
  renderBacktestSummary(payload.summary);
  renderBacktestTrades(payload.trades || []);
  renderBacktestPositions(payload.positions || []);
  drawBacktestResult(payload);
}

function renderBacktestError(message) {
  currentBacktestResult = null;
  renderBacktestSummary(null);
  el.backtestTrades.innerHTML = `<tr><td colspan="5">${escapeHtml(message)}</td></tr>`;
  el.backtestPositions.innerHTML = '<tr><td colspan="5">回测失败后暂无每日资产数据</td></tr>';
  drawBacktestResult(null);
}

async function runBacktest(event) {
  event.preventDefault();
  const payload = backtestPayload();
  const requestId = (backtestRequestId += 1);
  setBacktestStatus("回测中", "severity-mid");
  el.backtestTrades.innerHTML = '<tr><td colspan="5">正在计算交易记录...</td></tr>';
  el.backtestPositions.innerHTML = '<tr><td colspan="5">正在计算每日资产...</td></tr>';

  try {
    const response = await fetch(`${API_BASE}/api/backtest/run`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const result = await response.json();
    if (requestId !== backtestRequestId) return;
    if (!response.ok) throw new Error(result.detail || `HTTP ${response.status}`);
    renderBacktestResult(result);
    setBacktestStatus(`${result.name || result.symbol} 回测完成`, "severity-low");
  } catch (error) {
    if (requestId !== backtestRequestId) return;
    renderBacktestError(error.message || "回测请求失败");
    setBacktestStatus("回测失败", "severity-high");
  }
}

function filteredStocks() {
  const query = el.stockSearch.value.trim().toLowerCase();
  const hasQuery = query.length > 0;
  return stocks.filter((stock) => {
    const inMarket = selectedMarket === "all" || stock.market === selectedMarket;
    const group = groups.find((item) => item.id === selectedGroup);
    const inGroup = hasQuery || selectedGroup === "all" || group?.symbols.includes(stock.symbol);
    return inMarket && inGroup && localMatch(stock, query);
  });
}

async function searchStocksFromApi() {
  const query = el.stockSearch.value.trim();
  const requestId = (searchRequestId += 1);

  if (!query) {
    setSearchStatus("未输入时显示本地关注池；输入后优先搜索 API");
    renderStockList();
    return;
  }

  const offlineResults = offlineSearchResults(query);
  mergeApiStocks(offlineResults);
  const localCount = stocks.filter((stock) => localMatch(stock, query.toLowerCase())).length;
  setSearchStatus(
    offlineResults.length
      ? `已找到 ${offlineResults.length} 个本地候选，正在尝试 API 补全...`
      : "正在搜索 API...",
    "searching"
  );
  renderGroups();
  renderStockList();

  try {
    const market = selectedMarket === "all" ? "all" : selectedMarket;
    const response = await fetch(
      `${API_BASE}/api/stocks/search?q=${encodeURIComponent(query)}&market=${encodeURIComponent(market)}`
    );
    if (requestId !== searchRequestId) return;
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const payload = await response.json();
    mergeApiStocks(payload.results || []);
    const count = payload.results?.length || 0;
    setSearchStatus(
      count
        ? `API 返回 ${count} 只股票，可加入分组`
        : `API 未返回结果，已使用本地候选 ${Math.max(localCount, offlineResults.length)} 只`,
      count || offlineResults.length ? "success" : "warning"
    );
  } catch (error) {
    if (requestId !== searchRequestId) return;
    setSearchStatus(
      offlineResults.length || localCount
        ? `API 未连接，已使用本地候选 ${Math.max(localCount, offlineResults.length)} 只`
        : "API 未连接，且本地目录无匹配结果",
      offlineResults.length || localCount ? "success" : "warning"
    );
  }
  renderGroups();
  renderStockList();
}

function scheduleStockSearch() {
  window.clearTimeout(searchTimer);
  searchTimer = window.setTimeout(searchStocksFromApi, 320);
}

async function loadStockDetail(stock, force = false) {
  if (!stock || stock.detailLoading || (stock.detailLoaded && !force)) return;
  stock.detailLoading = true;
  stock.detailError = "";
  if (stock.symbol === selectedSymbol) {
    renderDecisionTools(stock);
  }

  try {
    const response = await fetch(
      `${API_BASE}/api/stocks/detail?symbol=${encodeURIComponent(stock.symbol)}&market=${encodeURIComponent(stock.market)}&secid=${encodeURIComponent(stock.secid || "")}`
    );
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const payload = await response.json();
    const detailedStock = normalizeApiStock(payload.stock);
    const index = stocks.findIndex((item) => item.symbol === stock.symbol && item.market === stock.market);
    const merged = {
      ...(index >= 0 ? stocks[index] : stock),
      ...detailedStock,
      bars: payload.bars?.length >= 26 ? payload.bars : [],
      indicators: payload.indicators || null,
      rawBarCount: payload.bars?.length || 0,
      capitalFlow: payload.capitalFlow || null,
      analysis: payload.analysis || null,
      detailLoaded: true,
      detailLoading: false,
      detailError: "",
      detailSource: payload.source || detailedStock.source,
    };
    if (index >= 0) stocks[index] = merged;
    else stocks.push(merged);
  } catch (error) {
    stock.detailLoading = false;
    stock.detailError = "真实行情加载失败，请确认本地 API 已启动或数据源可访问。";
  }

  if (stock.symbol === selectedSymbol) {
    alertSymbol = "";
    renderDashboard();
  } else {
    renderStockList();
  }
}

function groupForSelection() {
  return groups.find((group) => group.id === selectedGroup);
}

function targetGroup() {
  return groups.find((group) => group.id === selectedTargetGroup) || groups[0];
}

function renderGroups() {
  const allCount = stocks.length;
  el.groupTabs.innerHTML = [
    `<button class="${selectedGroup === "all" ? "active" : ""}" data-group="all">全部 ${allCount}</button>`,
    ...groups.map(
      (group) =>
        `<button class="${group.id === selectedGroup ? "active" : ""}" data-group="${group.id}">${group.name} ${group.symbols.length}</button>`
    ),
  ].join("");

  el.targetGroupSelect.innerHTML = groups
    .map((group) => `<option value="${group.id}">${group.name}</option>`)
    .join("");

  if (!groups.some((group) => group.id === selectedTargetGroup)) {
    selectedTargetGroup = groups[0].id;
  }
  el.targetGroupSelect.value = selectedTargetGroup;

  const current = groupForSelection();
  el.groupHint.textContent = current ? `当前：${current.name}` : "当前：全部股票";
}

function renderStockList() {
  const rows = filteredStocks();
  el.stockList.innerHTML = rows.length
    ? rows
        .map((stock) => {
      const direction = stock.change >= 0 ? "up" : "down";
      const target = targetGroup();
      const added = target.symbols.includes(stock.symbol);
      return `
        <div class="stock-row ${stock.symbol === selectedSymbol ? "active" : ""}" data-symbol="${stock.symbol}" role="button" tabindex="0">
          <span class="stock-name">
            <strong>${stock.symbol}</strong>
            <span class="stock-meta">${stock.name} · ${stock.market}${stock.detailLoaded ? " · 行情已加载" : ""}</span>
          </span>
          <span class="stock-actions">
            <span class="stock-price">
              <strong>${stock.currency}${stock.price.toFixed(2)}</strong>
              <span class="${direction}">${stock.change >= 0 ? "+" : ""}${stock.change.toFixed(2)}%</span>
            </span>
            <button class="add-stock-button ${added ? "added" : ""}" data-add-symbol="${stock.symbol}" aria-label="加入${target.name}" title="加入${target.name}">
              ${added ? "✓" : "＋"}
            </button>
          </span>
        </div>
      `;
    })
        .join("")
    : '<div class="stock-row empty-row"><span class="stock-name"><strong>暂无股票</strong><span class="stock-meta">换个市场、分组或搜索关键词</span></span></div>';
}

function setCanvasSize(canvas) {
  const rect = canvas.getBoundingClientRect();
  const ratio = window.devicePixelRatio || 1;
  canvas.width = Math.max(320, Math.floor(rect.width * ratio));
  canvas.height = Math.floor(Number(canvas.getAttribute("height")) * ratio);
  const ctx = canvas.getContext("2d");
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  return { ctx, width: rect.width, height: Number(canvas.getAttribute("height")) };
}

function drawGrid(ctx, width, height, padding) {
  ctx.strokeStyle = "#e7ebf0";
  ctx.lineWidth = 1;
  ctx.font = "12px Segoe UI, Arial";
  ctx.fillStyle = "#7a8699";
  for (let i = 0; i <= 4; i += 1) {
    const y = padding.top + ((height - padding.top - padding.bottom) * i) / 4;
    ctx.beginPath();
    ctx.moveTo(padding.left, y);
    ctx.lineTo(width - padding.right, y);
    ctx.stroke();
  }
}

function drawLine(ctx, points, color, xFor, yFor) {
  ctx.strokeStyle = color;
  ctx.lineWidth = 1.7;
  ctx.beginPath();
  let started = false;
  points.forEach((value, index) => {
    if (value === null || Number.isNaN(value)) return;
    const x = xFor(index);
    const y = yFor(value);
    if (!started) {
      ctx.moveTo(x, y);
      started = true;
    } else {
      ctx.lineTo(x, y);
    }
  });
  ctx.stroke();
}

function renderCharts(stock, bars) {
  const visibleBars = bars.slice(-selectedRange);
  const closes = visibleBars.map((bar) => bar.close);
  const { ma5, ma20, bollValues, macdValues, rsiValues } = chartIndicators(stock, bars, closes);

  drawPriceChart(visibleBars, { ma5, ma20, bollValues, macdValues, rsiValues });
  drawVolumeChart(visibleBars);
  renderIndicators(stock, closes, { ma5, ma20, macdValues, rsiValues, bollValues });
}

function drawPriceChart(bars, indicators) {
  const { ctx, width, height } = setCanvasSize(el.priceChart);
  const padding = { top: 18, right: 54, bottom: 86, left: 10 };
  const chartHeight = height - padding.top - padding.bottom;
  const macdTop = height - 70;
  const values = bars.flatMap((bar) => [bar.high, bar.low]);
  indicators.bollValues.forEach((item) => {
    if (item.upper) values.push(item.upper, item.lower);
  });
  const min = Math.min(...values);
  const max = Math.max(...values);
  const xStep = (width - padding.left - padding.right) / bars.length;
  const xFor = (index) => padding.left + index * xStep + xStep / 2;
  const yFor = (value) => padding.top + ((max - value) / (max - min)) * chartHeight;

  ctx.clearRect(0, 0, width, height);
  drawGrid(ctx, width, height - 82, padding);

  bars.forEach((bar, index) => {
    const x = xFor(index);
    const up = bar.close >= bar.open;
    ctx.strokeStyle = up ? "#0c8b5f" : "#c9453a";
    ctx.fillStyle = up ? "#0c8b5f" : "#c9453a";
    ctx.beginPath();
    ctx.moveTo(x, yFor(bar.high));
    ctx.lineTo(x, yFor(bar.low));
    ctx.stroke();
    const candleHeight = Math.max(2, Math.abs(yFor(bar.open) - yFor(bar.close)));
    ctx.fillRect(x - Math.max(2, xStep * 0.3), Math.min(yFor(bar.open), yFor(bar.close)), Math.max(4, xStep * 0.6), candleHeight);
  });

  if (enabledIndicators.has("ma")) {
    drawLine(ctx, indicators.ma5, "#2563eb", xFor, yFor);
    drawLine(ctx, indicators.ma20, "#b7791f", xFor, yFor);
  }
  if (enabledIndicators.has("boll")) {
    drawLine(ctx, indicators.bollValues.map((item) => item.upper), "#7c3aed", xFor, yFor);
    drawLine(ctx, indicators.bollValues.map((item) => item.lower), "#7c3aed", xFor, yFor);
  }

  ctx.fillStyle = "#637083";
  ctx.font = "12px Segoe UI, Arial";
  ctx.fillText(max.toFixed(2), width - 48, padding.top + 4);
  ctx.fillText(min.toFixed(2), width - 48, padding.top + chartHeight);

  if (enabledIndicators.has("macd")) {
    const hist = indicators.macdValues.histogram;
    const macdMax = Math.max(...hist.map(Math.abs)) || 1;
    const center = macdTop + 32;
    ctx.fillStyle = "#637083";
    ctx.fillText("MACD", padding.left, macdTop - 4);
    hist.forEach((value, index) => {
      const barHeight = (Math.abs(value) / macdMax) * 28;
      ctx.fillStyle = value >= 0 ? "rgba(12,139,95,.65)" : "rgba(201,69,58,.65)";
      ctx.fillRect(xFor(index) - xStep * 0.25, value >= 0 ? center - barHeight : center, Math.max(2, xStep * 0.5), barHeight);
    });
  }

  if (enabledIndicators.has("rsi")) {
    const latestRsi = indicators.rsiValues.at(-1);
    ctx.fillStyle = latestRsi > 70 ? "#c9453a" : latestRsi < 30 ? "#0c8b5f" : "#637083";
    ctx.fillText(`RSI ${latestRsi ? latestRsi.toFixed(1) : "--"}`, width - 106, macdTop - 4);
  }
}

function drawVolumeChart(bars) {
  const { ctx, width, height } = setCanvasSize(el.volumeChart);
  const padding = { top: 12, right: 54, bottom: 20, left: 10 };
  const maxVolume = Math.max(...bars.map((bar) => bar.volume));
  const xStep = (width - padding.left - padding.right) / bars.length;

  ctx.clearRect(0, 0, width, height);
  drawGrid(ctx, width, height, padding);
  bars.forEach((bar, index) => {
    const barHeight = ((height - padding.top - padding.bottom) * bar.volume) / maxVolume;
    const x = padding.left + index * xStep + xStep * 0.18;
    const y = height - padding.bottom - barHeight;
    ctx.fillStyle = bar.close >= bar.open ? "rgba(12,139,95,.62)" : "rgba(201,69,58,.62)";
    ctx.fillRect(x, y, Math.max(2, xStep * 0.64), barHeight);
  });
  ctx.fillStyle = "#637083";
  ctx.font = "12px Segoe UI, Arial";
  ctx.fillText("成交量", padding.left, 16);
  ctx.fillText(formatNumber(maxVolume), width - 54, 16);
}

function renderIndicators(stock, closes, indicators) {
  const lastClose = closes.at(-1);
  const lastMa5 = indicators.ma5.at(-1);
  const lastMa20 = indicators.ma20.at(-1);
  const lastRsi = indicators.rsiValues.at(-1);
  const lastMacd = indicators.macdValues.histogram.at(-1);
  const lastBoll = indicators.bollValues.at(-1);
  const signal = lastMa5 > lastMa20 && lastMacd > 0 ? "多头趋势" : lastRsi > 72 ? "短线过热" : "震荡观察";
  el.signalText.textContent = signal;
  el.indicatorGrid.innerHTML = [
    ["MA5", lastMa5.toFixed(2)],
    ["MA20", lastMa20.toFixed(2)],
    ["MACD 柱", lastMacd.toFixed(3)],
    ["RSI14", lastRsi.toFixed(1)],
    ["Boll 上轨", lastBoll.upper.toFixed(2)],
    ["Boll 下轨", lastBoll.lower.toFixed(2)],
  ]
    .map(([label, value]) => `<div class="metric"><span>${label}</span><strong>${value}</strong></div>`)
    .join("");
  el.financialGrid.innerHTML = Object.entries({
    EPS: stock.financials.eps,
    净利润: stock.financials.netProfit,
    营收: stock.financials.revenue,
    ROE: stock.financials.roe,
    收盘价: `${stock.currency}${lastClose.toFixed(2)}`,
    成交额: `${stock.currency}${formatNumber(stock.volume * stock.price)}`,
  })
    .map(([label, value]) => `<div class="metric"><span>${label}</span><strong>${value}</strong></div>`)
    .join("");
}

function renderNews(stock) {
  const today = new Date();
  el.newsList.innerHTML = stock.news
    .map(([title, summary], index) => {
      const date = new Date(today.getTime() - index * 86400000);
      return `
        <article class="news-item">
          <time>${date.toLocaleDateString("zh-CN")}</time>
          <a href="#" aria-label="${title}">${title}</a>
          <p>${summary}</p>
        </article>
      `;
    })
    .join("");
}

function stockSnapshot(stock) {
  const bars = stock.bars?.length ? stock.bars : buildBars(stock);
  const visibleBars = bars.slice(-60);
  const closes = visibleBars.map((bar) => bar.close);
  const volumes = visibleBars.map((bar) => bar.volume);
  const ma5 = sma(closes, 5).at(-1);
  const ma20 = sma(closes, 20).at(-1);
  const rsiValue = rsi(closes).at(-1);
  const macdHist = macd(closes).histogram.at(-1);
  const latest = visibleBars.at(-1);
  const previous = visibleBars.at(-2);
  const avgVolume = average(volumes.slice(-20));
  const volumeRatio = avgVolume ? latest.volume / avgVolume : 1;
  const oneDayChange = previous ? ((latest.close - previous.close) / previous.close) * 100 : stock.change;
  const twentyDayHigh = Math.max(...visibleBars.slice(-20).map((bar) => bar.high));
  const twentyDayLow = Math.min(...visibleBars.slice(-20).map((bar) => bar.low));
  return { stock, bars: visibleBars, closes, latest, ma5, ma20, rsiValue, macdHist, avgVolume, volumeRatio, oneDayChange, twentyDayHigh, twentyDayLow };
}

function renderAiAnalysis(stock) {
  if (stock.detailLoading) {
    el.aiScore.textContent = "加载中";
    el.buyRating.textContent = "--";
    el.sellRating.textContent = "--";
    el.ratingConfidence.textContent = "--";
    el.tradeSignal.className = "trade-signal hold";
    el.tradeSignal.textContent = "研究评级：正在获取实时行情";
    el.aiSummary.textContent = "正在加载真实行情、日 K 线与资金字段，完成后将生成买入和卖出评级。";
    el.aiInsights.innerHTML = "";
    el.analysisSource.textContent = "数据请求中...";
    return;
  }

  if (!stock.detailLoaded || !stock.analysis) {
    el.aiScore.textContent = "待分析";
    el.buyRating.textContent = "--";
    el.sellRating.textContent = "--";
    el.ratingConfidence.textContent = "--";
    el.tradeSignal.className = "trade-signal hold";
    el.tradeSignal.textContent = "研究评级：等待真实行情";
    el.aiSummary.textContent = stock.detailError || "点击股票后将加载真实行情，并由后端生成可解释的买入与卖出研究评级。";
    el.aiInsights.innerHTML = '<div class="insight-item"><strong>未形成评级</strong><p>没有真实数据时，系统不会使用演示 K 线给出交易判断。</p></div>';
    el.analysisSource.textContent = "基于公开行情生成，仅供研究参考，不构成投资建议。";
    return;
  }

  const analysis = stock.analysis;
  const levelClass = { positive: "severity-low", neutral: "severity-mid", risk: "severity-high" };
  el.aiScore.textContent = `评分 ${analysis.score}`;
  el.buyRating.textContent = analysis.buyRating;
  el.sellRating.textContent = analysis.sellRating;
  el.ratingConfidence.textContent = analysis.confidence;
  el.tradeSignal.className = `trade-signal ${analysis.actionClass || "hold"}`;
  el.tradeSignal.textContent = `研究评级：${analysis.action}`;
  el.aiSummary.textContent = analysis.summary;
  el.aiInsights.innerHTML = (analysis.insights || [])
    .map(({ title, body, level }) => `<div class="insight-item"><strong class="${levelClass[level] || "severity-mid"}">${title}</strong><p>${body}</p></div>`)
    .join("");
  el.analysisSource.textContent = `模式：${analysis.mode}；来源：${stock.detailSource || stock.source || "行情 API"}。${analysis.disclaimer}`;
}

function renderAlerts(stock) {
  if (alertSymbol !== stock.symbol) {
    alertSymbol = stock.symbol;
    el.alertPrice.value = stock.price.toFixed(2);
  }
  if (!el.alertPrice.value || Number(el.alertPrice.value) === 0) {
    el.alertPrice.value = stock.price.toFixed(2);
  }
  const snap = stockSnapshot(stock);
  const targetPrice = Number(el.alertPrice.value);
  const changeLimit = Number(el.alertChange.value || 3);
  const volumeLimit = Number(el.alertVolume.value || 1.6);
  const alerts = [];

  if (targetPrice > 0 && stock.price >= targetPrice) {
    alerts.push(["目标价触发", `${stock.currency}${stock.price.toFixed(2)} 已达到 ${stock.currency}${targetPrice.toFixed(2)}。`, "severity-high"]);
  }
  if (Math.abs(stock.change) >= changeLimit) {
    alerts.push(["涨跌幅触发", `当前涨跌幅 ${pct(stock.change)}，超过 ${changeLimit}% 阈值。`, stock.change >= 0 ? "severity-low" : "severity-high"]);
  }
  if (stock.bars?.length && snap.volumeRatio >= volumeLimit) {
    alerts.push(["成交量触发", `当前量能约为 20 日均量 ${snap.volumeRatio.toFixed(1)} 倍。`, "severity-mid"]);
  }

  el.alertStatus.textContent = alerts.length ? `${alerts.length} 条触发` : "未触发";
  el.alertList.innerHTML = alerts.length
    ? alerts.map(([title, body, level]) => `<div class="insight-item"><strong class="${level}">${title}</strong><p>${body}</p></div>`).join("")
    : '<div class="insight-item"><strong>暂无告警</strong><p>可调整目标价、涨跌幅或放量倍数。</p></div>';
}

function renderAnomalies(stock) {
  if (!stock.bars?.length) {
    el.anomalyStatus.textContent = "待真实日线";
    el.anomalyList.innerHTML = '<div class="insight-item"><strong>样本不足</strong><p>尚未取得足够真实日线，暂不生成量价异常提示。</p></div>';
    return;
  }
  const snap = stockSnapshot(stock);
  const anomalies = [];

  if (Math.abs(snap.oneDayChange) > 4) {
    anomalies.push(["价格异动", `模拟日涨跌 ${pct(snap.oneDayChange)}，超过常规波动区间。`, "severity-high"]);
  }
  if (snap.volumeRatio > 2) {
    anomalies.push(["成交量异常", `成交量达到 20 日均量 ${snap.volumeRatio.toFixed(1)} 倍，可能有事件驱动。`, "severity-high"]);
  } else if (snap.volumeRatio > 1.5) {
    anomalies.push(["温和放量", `成交量达到 20 日均量 ${snap.volumeRatio.toFixed(1)} 倍，关注延续性。`, "severity-mid"]);
  }
  if (snap.rsiValue > 78 || snap.rsiValue < 25) {
    anomalies.push(["RSI 极值", `RSI 为 ${snap.rsiValue.toFixed(1)}，可能出现短线反转或加速。`, "severity-mid"]);
  }
  if (snap.latest.close >= snap.twentyDayHigh * 0.995) {
    anomalies.push(["接近 20 日新高", "价格接近近期高位，突破有效性取决于量能。", "severity-low"]);
  }
  if (snap.latest.close <= snap.twentyDayLow * 1.005) {
    anomalies.push(["接近 20 日新低", "价格接近近期低位，需观察止跌信号。", "severity-high"]);
  }

  el.anomalyStatus.textContent = anomalies.length ? `${anomalies.length} 项异常` : "未发现";
  el.anomalyList.innerHTML = anomalies.length
    ? anomalies.map(([title, body, level]) => `<div class="insight-item"><strong class="${level}">${title}</strong><p>${body}</p></div>`).join("")
    : '<div class="insight-item"><strong>波动正常</strong><p>量价、RSI 和近期区间均未触发异常规则。</p></div>';
}

function themeMatch(stock, theme) {
  const text = `${stock.symbol} ${stock.name} ${(stock.aliases || []).join(" ")}`.toLowerCase();
  const themes = {
    ai: ["nvda", "微软", "microsoft", "腾讯", "阿里", "网易", "ai", "云", "算力"],
    ev: ["宁德", "catl", "比亚迪", "阳光电源", "新能源", "电池", "ev"],
    finance: ["银行", "证券", "保险", "平安", "汇丰", "交易所", "金融"],
    consumer: ["茅台", "五粮液", "伊利", "美团", "消费", "白酒"],
  };
  return themes[theme].some((keyword) => text.includes(keyword));
}

function renderHotPicks() {
  const candidates = stocks
    .filter((stock) => themeMatch(stock, selectedTheme))
    .map((stock) => {
      const snap = stockSnapshot(stock);
      const score = stock.change * 2 + (snap.ma5 > snap.ma20 ? 12 : 0) + (snap.macdHist > 0 ? 8 : 0) + Math.min(12, snap.volumeRatio * 4) - (snap.rsiValue > 75 ? 10 : 0);
      return { stock, snap, score };
    })
    .sort((a, b) => b.score - a.score)
    .slice(0, 5);

  const themeNames = { ai: "AI 算力", ev: "新能源", finance: "金融", consumer: "消费" };
  el.hotStatus.textContent = themeNames[selectedTheme];
  el.hotResults.innerHTML = candidates.length
    ? candidates
        .map(({ stock, snap }) => `
          <div class="result-row">
            <span>${stock.symbol} · ${stock.name}</span>
            <strong class="${stock.change >= 0 ? "up" : "down"}">${pct(stock.change)} / 量 ${snap.volumeRatio.toFixed(1)}x</strong>
          </div>
        `)
        .join("")
    : '<div class="result-row"><span>暂无主题候选</span><strong>可先搜索加入股票</strong></div>';
}

function renderDecisionTools(stock) {
  renderAiAnalysis(stock);
  renderAlerts(stock);
  renderAnomalies(stock);
  renderHotPicks();
}

function renderQuote(stock) {
  const direction = stock.change >= 0 ? "up" : "down";
  el.marketLabel.textContent = `${stock.market} · ${stock.exchange} · ${stock.symbol}`;
  el.stockTitle.textContent = stock.name;
  el.lastPrice.textContent = `${stock.currency}${stock.price.toFixed(2)}`;
  el.changeValue.textContent = `${stock.change >= 0 ? "+" : ""}${stock.change.toFixed(2)}%`;
  el.changeValue.className = direction;
  el.volumeValue.textContent = formatNumber(stock.volume);
  el.marketCapValue.textContent = stock.marketCap;
}

function renderDashboard() {
  const stock = currentStock();
  const bars = stock.bars?.length ? stock.bars : buildBars(stock);
  el.chartSource.textContent = stock.bars?.length
    ? `真实日线 · ${stock.detailSource || stock.source || "行情 API"}`
    : stock.detailLoaded
      ? `历史样本不足（${stock.rawBarCount || 0} 条），图表为演示走势`
      : "加载真实日线前为演示走势";
  renderGroups();
  renderStockList();
  renderQuote(stock);
  renderCharts(stock, bars);
  renderNews(stock);
  renderStrategy();
  renderDecisionTools(stock);
}

function renderStrategy() {
  const minChange = Number(el.minChange.value);
  const maxRsi = Number(el.maxRsi.value);
  el.minChangeValue.textContent = `${minChange}%`;
  el.maxRsiValue.textContent = maxRsi;

  const results = stocks
    .map((stock) => {
      const closes = buildBars(stock).slice(-60).map((bar) => bar.close);
      return { stock, rsiValue: rsi(closes).at(-1), ma5: sma(closes, 5).at(-1), ma20: sma(closes, 20).at(-1) };
    })
    .filter(({ stock, rsiValue, ma5, ma20 }) => stock.change >= minChange && rsiValue <= maxRsi && ma5 >= ma20)
    .slice(0, 4);

  el.strategyStatus.textContent = `${results.length} 只匹配`;
  el.strategyResults.innerHTML = results.length
    ? results
        .map(({ stock, rsiValue }) => `
          <div class="result-row">
            <span>${stock.symbol} · ${stock.name}</span>
            <strong class="${stock.change >= 0 ? "up" : "down"}">${stock.change.toFixed(2)}% / RSI ${rsiValue.toFixed(0)}</strong>
          </div>
        `)
        .join("")
    : '<div class="result-row"><span>暂无匹配结果</span><strong>调整参数</strong></div>';
}

document.querySelectorAll(".filter-tabs button").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelector(".filter-tabs button.active").classList.remove("active");
    button.classList.add("active");
    selectedMarket = button.dataset.market;
    if (el.stockSearch.value.trim()) {
      scheduleStockSearch();
    } else {
      renderStockList();
    }
  });
});

el.groupTabs.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-group]");
  if (!button) return;
  selectedGroup = button.dataset.group;
  renderDashboard();
});

el.groupForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const name = el.groupNameInput.value.trim();
  if (!name) return;
  const id = `group-${Date.now().toString(36)}`;
  groups.push({ id, name, symbols: [] });
  selectedGroup = id;
  selectedTargetGroup = id;
  el.groupNameInput.value = "";
  renderDashboard();
});

el.targetGroupSelect.addEventListener("change", () => {
  selectedTargetGroup = el.targetGroupSelect.value;
  renderStockList();
});

document.querySelectorAll(".range-tabs button").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelector(".range-tabs button.active").classList.remove("active");
    button.classList.add("active");
    selectedRange = Number(button.dataset.range);
    renderDashboard();
  });
});

document.querySelectorAll(".indicator-switches input").forEach((checkbox) => {
  checkbox.addEventListener("change", () => {
    enabledIndicators = new Set(
      [...document.querySelectorAll(".indicator-switches input:checked")].map((item) => item.value)
    );
    renderDashboard();
  });
});

el.themeTabs.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-theme]");
  if (!button) return;
  const active = el.themeTabs.querySelector("button.active");
  if (active) active.classList.remove("active");
  button.classList.add("active");
  selectedTheme = button.dataset.theme;
  renderHotPicks();
});

el.stockList.addEventListener("click", (event) => {
  const addButton = event.target.closest(".add-stock-button");
  if (addButton) {
    const group = targetGroup();
    const symbol = addButton.dataset.addSymbol;
    const selectedStock = stocks.find((item) => item.symbol === symbol);
    if (!group.symbols.includes(symbol)) {
      group.symbols.push(symbol);
      if (group.id === "watch" && selectedStock) {
        selectedSymbol = symbol;
        renderDashboard();
        loadStockDetail(selectedStock);
        return;
      }
    } else {
      group.symbols = group.symbols.filter((item) => item !== symbol);
    }
    renderGroups();
    renderStockList();
    return;
  }
  const row = event.target.closest(".stock-row");
  if (!row || !row.dataset.symbol) return;
  selectedSymbol = row.dataset.symbol;
  renderDashboard();
  loadStockDetail(currentStock());
});

el.stockList.addEventListener("keydown", (event) => {
  if (event.key !== "Enter" && event.key !== " ") return;
  const row = event.target.closest(".stock-row");
  if (!row || !row.dataset.symbol) return;
  event.preventDefault();
  selectedSymbol = row.dataset.symbol;
  renderDashboard();
  loadStockDetail(currentStock());
});

el.stockSearch.addEventListener("input", scheduleStockSearch);
el.zhituStockSearch.addEventListener("input", scheduleZhituStockSearch);
el.zhituStockRefresh.addEventListener("click", loadZhituStatus);
el.backtestForm.addEventListener("submit", runBacktest);
el.minChange.addEventListener("input", renderStrategy);
el.maxRsi.addEventListener("input", renderStrategy);
el.alertPrice.addEventListener("input", () => renderAlerts(currentStock()));
el.alertChange.addEventListener("input", () => renderAlerts(currentStock()));
el.alertVolume.addEventListener("input", () => renderAlerts(currentStock()));
document.querySelector("#runStrategy").addEventListener("click", renderStrategy);
document.querySelector("#refreshButton").addEventListener("click", () => {
  loadStockDetail(currentStock(), true);
});

window.addEventListener("resize", () => {
  renderDashboard();
  drawBacktestResult(currentBacktestResult);
});
renderBacktestSummary(null);
drawBacktestResult(null);
renderDashboard();
loadStockDetail(currentStock());
loadZhituStatus();
