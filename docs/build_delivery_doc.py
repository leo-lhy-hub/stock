from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUTPUT = Path(r"F:\Ai\stock\StockT_真实数据与AI智能评级实施说明.docx")
BLUE = "2E74B5"
DARK_BLUE = "1F4D78"
INK = "17202A"
MUTED = "637083"
TABLE_FILL = "F2F4F7"
CALLOUT_FILL = "F4F6F9"
WIDTH_DXA = 9360
TABLE_INDENT_DXA = 120


def set_font(run, size=None, color=None, bold=None):
    run.font.name = "Calibri"
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Calibri")
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Calibri")
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    if size:
        run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    if bold is not None:
        run.bold = bold


def shade(cell, fill):
    props = cell._tc.get_or_add_tcPr()
    shd = props.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    if shd.getparent() is None:
        props.append(shd)


def set_cell_width(cell, width):
    props = cell._tc.get_or_add_tcPr()
    tcw = props.find(qn("w:tcW"))
    if tcw is None:
        tcw = OxmlElement("w:tcW")
    tcw.set(qn("w:type"), "dxa")
    tcw.set(qn("w:w"), str(width))
    if tcw.getparent() is None:
        props.append(tcw)


def set_cell_margins(cell):
    props = cell._tc.get_or_add_tcPr()
    margins = props.find(qn("w:tcMar"))
    if margins is None:
        margins = OxmlElement("w:tcMar")
    for side, width in (("top", 80), ("bottom", 80), ("start", 120), ("end", 120)):
        node = margins.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
        node.set(qn("w:type"), "dxa")
        node.set(qn("w:w"), str(width))
        if node.getparent() is None:
            margins.append(node)
    if margins.getparent() is None:
        props.append(margins)


def configure_table(table, widths):
    table.autofit = False
    props = table._tbl.tblPr
    tblw = props.find(qn("w:tblW"))
    if tblw is None:
        tblw = OxmlElement("w:tblW")
    tblw.set(qn("w:type"), "dxa")
    tblw.set(qn("w:w"), str(WIDTH_DXA))
    if tblw.getparent() is None:
        props.append(tblw)
    indent = props.find(qn("w:tblInd"))
    if indent is None:
        indent = OxmlElement("w:tblInd")
    indent.set(qn("w:type"), "dxa")
    indent.set(qn("w:w"), str(TABLE_INDENT_DXA))
    if indent.getparent() is None:
        props.append(indent)
    layout = props.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    if layout.getparent() is None:
        props.append(layout)
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for row_index, row in enumerate(table.rows):
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        if row_index == 0:
            row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
        for index, cell in enumerate(row.cells):
            set_cell_width(cell, widths[index])
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if row_index == 0:
                shade(cell, TABLE_FILL)
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(2)
                paragraph.paragraph_format.line_spacing = 1.10
                for run in paragraph.runs:
                    set_font(run, size=10, bold=row_index == 0)


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for cell, value in zip(table.rows[0].cells, headers):
        cell.text = value
    for values in rows:
        cells = table.add_row().cells
        for cell, value in zip(cells, values):
            cell.text = value
    configure_table(table, widths)
    doc.add_paragraph()
    return table


def configure_document(doc):
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10
    for name, size, before, after, color in (
        ("Heading 1", 16, 16, 8, BLUE),
        ("Heading 2", 13, 12, 6, BLUE),
        ("Heading 3", 12, 8, 4, DARK_BLUE),
    ):
        style = styles[name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.line_spacing = 1.10

    header = section.header.paragraphs[0]
    header.text = "StockT  |  实施说明"
    header.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_font(header.runs[0], size=9, color=MUTED)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = footer.add_run("内部交付文档  |  2026-05-26  |  第 ")
    set_font(run, size=9, color=MUTED)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)
    suffix = footer.add_run(" 页")
    set_font(suffix, size=9, color=MUTED)


def add_title_block(doc):
    title = doc.add_paragraph()
    title.paragraph_format.space_after = Pt(4)
    title.paragraph_format.line_spacing = 1.10
    run = title.add_run("StockT 真实数据与 AI 智能评级实施说明")
    set_font(run, size=24, color=INK, bold=True)
    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    run = subtitle.add_run("实时行情接入、可解释买卖评级与可选大模型解读")
    set_font(run, size=13, color=MUTED)
    add_table(
        doc,
        ["项目", "内容"],
        [
            ["交付日期", "2026 年 5 月 26 日"],
            ["项目目录", r"C:\Users\LHY\Documents\stockt"],
            ["交付文档", str(OUTPUT)],
            ["状态", "代码已修改；真实 API 响应已验证；OpenAI 解读为可选配置"],
        ],
        [2100, 7260],
    )


def add_callout(doc, text):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    table.cell(0, 0).text = text
    configure_table(table, [WIDTH_DXA])
    shade(table.cell(0, 0), CALLOUT_FILL)
    for run in table.cell(0, 0).paragraphs[0].runs:
        set_font(run, size=10, color=DARK_BLUE, bold=True)
    doc.add_paragraph()


def build_doc():
    doc = Document()
    configure_document(doc)
    add_title_block(doc)

    doc.add_heading("1. 交付概述", level=1)
    doc.add_paragraph(
        "本次改造将 StockT 从以本地演示数据为主的页面原型，扩展为可获取公开实时行情并由后端统一产生研究评级的工作台。"
        "个股详情页面现在展示买入评级、卖出评级、置信度、解释依据和数据来源。"
    )
    add_callout(
        doc,
        "重要提示：买入/卖出等级是基于公开行情字段与技术指标的研究辅助评级，不是投资建议，"
        "不承诺收益，也不能替代适当性评估、风险控制或人工决策。"
    )

    doc.add_heading("2. 已实现功能", level=1)
    add_table(
        doc,
        ["能力", "实现内容", "用户可见结果"],
        [
            ["真实即时行情", "东方财富搜索及行情字段，覆盖 CN / HK / US", "价格、涨跌幅、成交量、市值来源可追溯"],
            ["真实日线", "腾讯日线接口，可获得时返回最多 140 条", "A 股、港股图表展示真实日线；样本不足会标注"],
            ["资金字段", "读取主力净流入及比例等公开字段", "评级依据中展示资金偏流入或偏流出"],
            ["服务端评级", "资金、MA、MACD、RSI、成交量的可解释评分", "买入评级 A-D、卖出评级 A-D、置信度"],
            ["可选 AI 解读", "配置密钥后调用 OpenAI Responses API", "模型补充风险摘要，但不更改评级分数"],
        ],
        [1750, 4100, 3510],
    )

    doc.add_heading("3. 数据链路与评级逻辑", level=1)
    doc.add_heading("3.1 请求流程", level=2)
    doc.add_paragraph(
        "前端选择股票后，请求 `/api/stocks/detail`。后端根据市场和 `secid` 获取即时行情与资金字段，"
        "再请求可获得的日线，计算评级后一次性返回给前端。页面不会在缺少真实分析响应时给出买卖判断。"
    )
    doc.add_heading("3.2 评分口径", level=2)
    add_table(
        doc,
        ["因素", "正向信号", "风险信号"],
        [
            ["资金流", "主力净流占比 >= 3%", "主力净流占比 <= -3%"],
            ["趋势", "MA5 > MA20", "MA5 <= MA20"],
            ["动能", "MACD 动能柱为正", "MACD 动能柱为负"],
            ["位置", "RSI 位于相对健康区或偏低区", "RSI > 72 提示过热"],
            ["量能", "上涨且放量超过 20 日均量 1.6 倍", "日线样本不足时不使用此项"],
        ],
        [1500, 3900, 3960],
    )
    doc.add_paragraph(
        "评分区间映射：75-100 为“积极关注”；62-74 为“偏多观察”；42-61 为“中性观望”；"
        "28-41 为“偏空防守”；0-27 为“风险回避”。真实日线不足时仍可参考即时行情和资金字段，"
        "但页面会降低置信度并明确提示。"
    )

    doc.add_heading("4. API 与运行配置", level=1)
    doc.add_heading("4.1 启动方式", level=2)
    doc.add_paragraph(r"在项目根目录运行：.\start_api.ps1")
    doc.add_heading("4.2 主要接口", level=2)
    add_table(
        doc,
        ["用途", "请求示例"],
        [
            ["搜索", "GET /api/stocks/search?q=AAPL&market=US"],
            ["A 股详情", "GET /api/stocks/detail?symbol=600519&market=CN&secid=1.600519"],
            ["港股详情", "GET /api/stocks/detail?symbol=00700&market=HK&secid=116.00700"],
            ["美股详情", "GET /api/stocks/detail?symbol=AAPL&market=US&secid=105.AAPL"],
        ],
        [1850, 7510],
    )
    doc.add_heading("4.3 可选 OpenAI 解读配置", level=2)
    doc.add_paragraph(
        "未设置密钥时，系统正常返回量化评级。需要大模型生成简短风险解释时，在启动脚本之前配置："
    )
    add_callout(
        doc,
        '$env:OPENAI_API_KEY = "your_api_key"\n'
        '$env:OPENAI_MODEL = "gpt-5.4-mini"   # 可选，项目默认值\n'
        ".\\start_api.ps1"
    )
    doc.add_paragraph(
        "大模型接收的是行情摘要、已计算评级和指标依据；提示词约束其只做解释，不新增事实、不承诺收益、不修改评分。"
    )

    doc.add_heading("5. 验证结果", level=1)
    doc.add_paragraph("下表是 2026 年 5 月 26 日接口冒烟验证期间的即时快照；市场数据会随后续交易变化。")
    add_table(
        doc,
        ["标的", "市场", "即时价", "真实日线数", "评分 / 买入 / 卖出", "置信度"],
        [
            ["贵州茅台 600519", "CN", "¥1273.38", "140", "22 / D / A", "高"],
            ["腾讯控股 00700", "HK", "HK$439.00", "140", "58 / C / C", "高"],
            ["苹果 AAPL", "US", "$310.02", "2", "32 / D / B", "中"],
        ],
        [2150, 800, 1250, 1250, 2500, 1410],
    )
    doc.add_paragraph(
        "已完成检查：Python 后端语法校验、前端 JavaScript 语法校验、三市场详情接口真实网络调用。"
        "页面浏览器自动化验收被用户目录中的无效 `C:\\Users\\LHY\\package.json` 阻挡，未擅自改动该外部配置。"
    )

    doc.add_heading("6. 已知限制与后续建议", level=1)
    doc.add_paragraph(
        "美股在当前可访问日线渠道返回的历史样本可能不足，因此系统显示真实即时行情与较低置信度评级，"
        "图表会注明演示走势。若需强化美股趋势评级，可接入具有稳定历史行情授权的数据源。"
    )
    doc.add_paragraph(
        "当前资金字段和评级用于研究辅助；生产部署前应增加数据授权审查、接口缓存与限频、"
        "异常重试监控、评级回测以及用户风险提示确认流程。"
    )

    doc.add_heading("7. 主要修改文件", level=1)
    add_table(
        doc,
        ["文件", "用途"],
        [
            [r"backend\server.py", "真实行情、跨市场详情、量化评级和可选 OpenAI 解读"],
            [r"frontend\index.html / styles.css / app.js", "评级卡展示、真实日线标识和真实刷新行为"],
            [r"backend\README.md / frontend\README.md", "运行方式及功能说明更新"],
            [r"docs\api-integration.md", "接口、评级字段和 AI 配置说明更新"],
        ],
        [3650, 5710],
    )

    doc.add_heading("8. 数据及接口来源", level=1)
    doc.add_paragraph("东方财富公开行情接口：股票搜索、即时行情与资金字段。")
    doc.add_paragraph("腾讯行情接口：可取得的日 K 数据。")
    doc.add_paragraph("OpenAI Responses API：配置密钥后用于生成受约束的评级风险解读文本。")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build_doc()
