# TDX `unknown_2` 来源契约核验

## 结论

`TDX(双命名源)::unknown_2` 是固定 Easy-TDX `get_security_quotes()` 解码输出中的字段：指数行情分支表示集合竞价成交金额除以 100；个股行情分支表示约为 0 的舍入残差。此定义只适用于该精确来源路径，不是通达信官方原生协议字段释义，也不建立跨源映射。

项目现存样本只覆盖个股分支。2026-11-24 盘后批次的 20 条个股记录中，19 条取值为 `0`，`920118` 太湖远大为 `-2`。这符合上游“舍入残差约等于 0”的描述；由于上游未给残差单位，注册表单位留空。指数分支来自固定上游契约，本项目此批没有指数记录，故不将它描述为本地实测。

## 来源路径与版本

- 固定 Easy-TDX revision：`1.20.8`，commit `41e56376fafa3abae0f6538f271eafd6af26d27f`；项目 wheel SHA-256：`8bec61e2d8fa55801e8c22dad2a6f8c3ef91e9ce97ef5c395ebe299bcd40163f`。
- 上游 [README 字段表](https://github.com/yanwei99521/easy-tdx/blob/41e56376fafa3abae0f6538f271eafd6af26d27f/README.md)列明 `unknown_2` 的指数/个股分支。
- 上游 [SecurityQuote 模型](https://github.com/yanwei99521/easy-tdx/blob/41e56376fafa3abae0f6538f271eafd6af26d27f/src/easy_tdx/models/quote.py)保留 `unknown_2` 为整数原始槽位；[解码器](https://github.com/yanwei99521/easy-tdx/blob/41e56376fafa3abae0f6538f271eafd6af26d27f/src/easy_tdx/commands/security_quotes.py)将该槽位写入模型，并以 `IndexOpenAmount(指数)/舍入残差(个股)` 注释其用途。
- 项目保存路径为 `raw_tdx.json:stocks.*.quote_raw.unknown_2`。2026-11-24 的历史 `meta.json` 没有 adapter ID；Easy-TDX 归属由旧行结构中 fallback 专属列及当前适配器实现推断。该归属不是显式运行记录。
- 2026-11-26 当前 ELTDX 主 adapter 未输出这组旧路径；本裁决描述历史 Easy-TDX 输出契约，不声称该字段仍由当前主 adapter 采集。

## 可复核样本

历史逐股数据、日期锚、adapter 归属推断和输入哈希见[字段语义审计 JSON](20261126_tdx_fallback_quote_semantics.json)；20 条逐股值见[样本 CSV](20261126_tdx_fallback_quote_semantics_samples.csv)。样本数据日为 2026-11-24，采集为盘后批次。`unknown_2` 分布为 `0: 19`、`-2: 1`，唯一非零记录是北交所 `920118`。

## 定案边界

- 确认的是固定 Easy-TDX 客户端解码输出对精确 TDX 路径的解释。
- 未观察项目中的指数记录，因此没有用样本验证指数分支。
- 个股残差只确认“约为 0”，不赋予货币、手数或其他单位。
- 不将该释义移植到 `ZHB-tdxstat::stat.unknown_2` 或其他来源的同名字段。
- registry 以来源契约登记该精确路径；不创建 `mappings`。
