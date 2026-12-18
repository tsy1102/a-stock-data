# 参考仓库市盈率标签核查

AxData 固定版本的 [东财适配器](https://github.com/electkismet/AxData/blob/f8ce3cee989717d79c7ad8f73b42f93c6dbd87e8/libs/axdata_core/axdata_core/adapters/eastmoney/request.py#L721-L745) 将 Ulist 或 Clist 的 `f9` 输出为 `pe_ttm`。项目注册表将 Ulist `f9` 定义为动态市盈率，`f115` 为 TTM。东财[指标说明](https://emweb.eastmoney.com/f10_v2/OperationsRequired.aspx)区分动态、静态和 TTM 的计算方法。

2026-12-04 的参考响应与项目同日 Ulist 样本有 13 条可配对记录，13/13 的 `pe_ttm` 等于 `f9`，13/13 不等于 `f115`。项目保留期内 Ulist 与 Push2 的 140 条日期合格非零记录中，`f9` 与 `f162`、`f115` 与 `f164` 分别在 0.011 容差内 140/140 相符，另外四组交叉比较均不相符。另有 60 条因 Ulist 来源日期不符被排除。该容差仅用于处理展示精度。

腾讯参考快照的 `pe_dynamic` 同样存在标签冲突。项目注册表的腾讯 `[39]` 为 TTM、`[52]` 为动态；参考路线已记录其取值来自 `[39]`。两条参考路线继续保存原始输出，并标记语义冲突。碰撞比较中的数值相等不能作为标签同义的证据。未据此更改东财或腾讯原始字段定义。
