# 开盘啦请求参数与历史非字段复核

固定版本 [KPL 接口资料](https://github.com/LowellLee/kpl/blob/f6338a0aa0c0743c0a4f696f75bec452ccbff647/KPL%E6%8E%A5%E5%8F%A3.md)的请求 URL 列明 `PidType`、`Money`、`Tur`、`Vol`、`PlateID` 和 `apiv`。它们分别控制请求分组、筛选、分页或协议版本。具体出现的接口见[角色清单](../research/20261218_interface_attribution/kpl_request_roles.json)。

历史 §12.17.1 的 `FAIL` 出现在“实测 FAIL（参数需进一步探索）”的请求说明中。上述七个旧身份退出字段破解；接口参数仍按请求契约传递。相同大小写的其他来源响应字段不受影响。
