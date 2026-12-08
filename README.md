# aisub · AI 订阅跨区比价器

同一份官方订阅，在不同地区的 App Store 价格最多能差 **60%**。

aisub 把各地区价格拉到一张表里，按人民币排好序，直接告诉你哪里最便宜。

```
$ python aisub.py list claude-pro --top 5
Claude Pro（Anthropic，monthly）— 按人民币升序
#   地区        代码  本地价          折合 CNY   对比美区
1   巴基斯坦    PK    Rs 4,900       CN¥118.31     -11%
2   埃及        EG    EGP 999.99     CN¥123.77      -7%
3   日本        JP    ¥3,000         CN¥124.57      -7%
4   印尼        ID    Rp 349,000     CN¥126.54      -5%
5   土耳其      TR    ₺999.99        CN¥130.88      -2%
```

## 为什么需要它

跨区订阅已经是中文 AI 社区的常规操作，但价格信息散落在各种网站、帖子和截图里：

- 同一个 Claude Pro，巴基斯坦 CN¥118，哥伦比亚 CN¥189，**一年差 ¥852**
- 官方从不公布地区价目表
- 汇率每天在变，昨天的"最便宜"今天可能就不是了

aisub 把这些整理成一个**可版本化管理**的本地数据文件 + 一个零依赖的 CLI。

## 特性

- **零依赖**：纯 Python 标准库，`python aisub.py` 直接跑
- **本地数据**：不联网、不爬虫、不上传任何信息
- **可排序 / 可对比**：按人民币升序、与任意基准地区对比差额和百分比
- **可扩展**：往 `data/prices.json` 里加一个 service 就多比一个产品
- **JSON 输出**：`--json` 方便接到自己的脚本或定时任务里

## 快速开始

```bash
git clone <this-repo>
cd aisub

# 列出支持的服务
python aisub.py services

# 看 Claude Pro 全部地区
python aisub.py list claude-pro

# 只看前 10 名
python aisub.py list claude-pro --top 10

# 最低价地区 + 前 5 名
python aisub.py best claude-pro

# 以美区为基准，看每个地区贵多少 / 便宜多少
python aisub.py vs claude-pro --base US

# 查内置汇率
python aisub.py rate USD
```

需要 Python 3.8+，Windows / macOS / Linux 均可。

## 数据说明

`data/prices.json` 的结构：

```json
{
  "meta": { "updated": "2026-12-07", "source": "https://biwu.ai/en/prices/claude-pro" },
  "rates": { "USD": 6.67, "EUR": 7.22 },
  "services": {
    "claude-pro": {
      "name": "Claude Pro",
      "vendor": "Anthropic",
      "period": "monthly",
      "regions": [
        { "code": "PK", "name": "Pakistan", "name_zh": "巴基斯坦",
          "local": "Rs 4,900", "currency": "PKR", "amount": 4900, "cny": 118.31 }
      ]
    }
  }
}
```

### 怎么更新

1. 打开 [biwu.ai/en/prices](https://biwu.ai/en/prices)（按订阅分类的价格聚合站，带最后核对日期）
2. 核对目标服务的最新地区价
3. 改 `data/prices.json` 里对应条目 + `meta.updated`
4. `python aisub.py list <service>` 确认输出正常
5. 提 PR

> 数据快照日期写在 `meta.updated` 里，命令行输出会带上。**价格有时效性，下单前请以 App Store 实际显示为准。**

## 重要声明

- 本项目**只做公开价格的整理与换算**，不提供购买、代付、改区、共享账号等任何服务
- 不存储、不传输任何账号、支付或身份信息
- 折合人民币为**指示性价格**，不含税、银行卡手续费、礼品卡溢价和地区限制带来的成本
- 跨区订阅本身可能违反平台服务条款，请自行评估风险；本项目不对因此产生的后果负责
- 价格数据整理自公开价格聚合站，如有偏差欢迎提 Issue 修正

## Roadmap

- [ ] 补充 Google AI Pro / Ultra / ChatGPT Plus / SuperGrok 数据
- [ ] `--update-rates` 从公开汇率 API 拉取并写回 `rates`
- [ ] 年付档（annual）支持
- [ ] 输出 Markdown 表格，方便贴到文档/帖子

## License

MIT
