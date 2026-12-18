# 开盘红板块排行探针隔离

检查保留的 Levistock `kph_sector_ranking` 客户端样本，20261015、20261028、20261106、20261119、20261202 各 50 行。250 行中 `amount` 与 `stock_count` 全部相等，120 行两者均为负数。成分股数量不能为负，成交额也不能为负。客户端把原数组列命名为这些字段的契约因此不可用于语义验证。

固定版本 [Levistock 源码](https://github.com/fleetinglife/levistock/blob/808d8187a6dd2a781dc51efeb1581f35d68e66c7/levistock/sector/sector_ranking_kph.py)将列位置直接转换成字段名。[AxData 同一路线解析器](https://github.com/electkismet/AxData/blob/f8ce3cee989717d79c7ad8f73b42f93c6dbd87e8/libs/axdata_core/axdata_core/adapters/kph/request.py#L283)使用相同的列位置。历史文件只保存转换后的结果，无法据此确定原始列的正确含义。保留原文件供追溯，停止该候选探针和项目内 AxData 排行字段请求，并排除其历史探针结果的字段证据资格。成分股接口仍可通过单独依赖请求获取格式合格的板块 ID，保存时只保留 ID。其他开盘红接口不受影响。

恢复前需取得合法授权的原始响应及对应列定义，验证多个板块与日期的数量、单位和字段位置，并添加回归样本。不得用开盘啦数据推定开盘红列含义。
