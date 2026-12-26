# 🔱 Give Me Five Domain — 摩域索引

> "Through the repetition and refinement of characters, we chant the Cyber Dharma and select the utmost concise domains."

免费、公益的**域名可注册性检索工具**。输入 1-5 位前缀，一次查看它在所有后缀下的注册状态、注册价格和跳转链接。

覆盖 **93 个后缀**的域名判定空间——按 1-5 位前缀、36 字符组合计算，**共判定 57.8 亿个域名组合**的注册状态（zone 差集 + RDAP 实时核验 + 脚本扫描）。

## 功能

打开 [index.html](./index.html)（或 GitHub Pages）：

- 输入 1-5 位前缀（如 `apple`）→ 列出所有 ≤3 位后缀的注册状态
- **默认全部显示可注册**，命中已注册库则标红
- 每行显示：域名 | 状态 | Cloudflare 注册价 | 数据来源 | 注册跳转
- 支持 93 个后缀

## 三级查询架构

1. **权威 zone 库（58 个后缀）**：ICANN CZDS 及各注册局公开 zone，本地 gzip 存储、浏览器原生解压，秒查。
2. **RDAP 实时核验（27 个后缀）**：浏览器直连注册局 RDAP，实时判定 200=已注册 / 404=可注册。端点表来自原项目 `TLD.csv`（105 个后缀的 RDAP API + 中文名 + 价格），实测筛选有 CORS 的可用。
3. **脚本扫描（8 个后缀）**：无 zone 也无 RDAP 的后缀，脚本扫已注册数据入库后本地查。

数据优先级：zone 库 > RDAP 实时 > 脚本扫描。

## 数据来源与时效

- zone 数据：ICANN CZDS，截至 2026-12-26
- RDAP 端点：原项目 TLD.csv + IANA bootstrap
- CF 价格：cfdomainpricing.com，430 个 TLD，2026-12-25
- ⚠️ 状态仅供参考，**最终以注册商实时查询为准**。已注册但未配 NS 的域名可能误判。

## 限制

- 前缀 1-5 位、后缀 ≤3 位
- 价格是 Cloudflare 注册局的**标准价**，非每个域名单独定价；分成代理合作后陆续接入各注册商链接

## 更新脚本

`scripts/` 包含：`icann_auth.py` 认证、`download_zones_v2.py` 下载 zone、`build_registered_db.py` 建库、`gzip_reg_data.py` 压缩、`prep_site5.py` 生成页面数据、`TLD.csv` RDAP 端点表。ICANN 凭据加密存储，不入库。

## 数据接入接口

后续新增后缀或更新数据，无需改前端代码，用 `scripts/data_api.py`：

```
python3 data_api.py validate          # 校验所有数据完整性
python3 data_api.py add <tld> <file>  # 接入新后缀(gz/json自动处理)
python3 data_api.py list              # 列出所有后缀数据状态
```

数据契约：
- `data/reg/<tld>.json.gz` = gzip 压缩的 JSON 字符串数组（域名主体，如 `["apple","google"]`）
- `data/tld_meta.json` = 后缀元数据（source: zone/rdap/script，reg_mode: whitelist/黑名单）
- zone 后缀默认黑名单模式（命中=已注册）；白名单模式（命中=可注册）在 meta 里标 `reg_mode: whitelist`

## 许可

MIT — 免费使用，欢迎 star ⭐ 和贡献。

献给 Cloudflare、ICANN、GitHub 等网络菩萨，以及所有开放 zone 数据的注册局。
