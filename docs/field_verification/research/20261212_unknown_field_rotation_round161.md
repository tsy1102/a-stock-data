# 未知字段轮转第 161 轮：修正研究型字段的暂缓身份

日期：2026-12-12。基线版本：17.9.31；本轮版本：17.9.32。

## 发现

六条 KPL W8 审阅记录已在先前轮次标记为 `deferred`，但使用的是运行时风格 ID（`kpl_w8.field`）。主字典中的对应完整身份是 `开盘啦(kpl_w8)::field`。来源谱系明确将 W8 记为 KPL 研究型路径，`runtime_aliases=[]`、`anchor_eligible=false`；不能为了让审阅记录匹配而新增运行时别名。将 registry 完整身份直接交给 `filter_targets()` 时，旧 ID 不会命中，临时的全量字典盘点 helper 因而把这些字段误计为未暂缓；这不表示 `collide.py` 曾把非生产 W8 路由当成运行时目标。

先前 R159、R160 报告中的 active/deferred 统计也使用了 `unknown_fields.md` 全量解析结果。该清单包含研究型和无运行时路径身份，不等于碰撞器实际生成的运行时目标集合。现已从这两轮记录移除该组误导性数字；权威未知字段总数仍为 **311**。

## 修正

- 将六条审阅 ID 改为对应主字典身份：`big_order_net_3m`、`inst_increase_q1`、`lead_count`、`popularity_rank_chg`、`popularity_value`、`speed`。保留原有状态、理由、证据与重开条件，并将本报告加入证据引用。
- 不改变来源谱系、采集路由、碰撞范围或主字典释义。W8 仍是 KPL 研究接口，不被引入生产运行时或跨源配对。
- R159、R160 的字段结论与总未知数不变；只删除未经运行时目标集合验证的 active/deferred 计数。
- 未运行采集、健康检查或补采；没有新数据样本，本轮不作字段语义定案。

## 后续计数口径

每轮报告未知字段总量时，以当前生成的 `docs/unknown_fields.md` 为全字典未验证身份总数。若需报告 active/deferred，应从本轮真实 `collide.py` 输出的运行时目标集合统计，并单独列出研究型身份；不得把全量字典行直接当成碰撞器目标。

## 下一轮线索

为寻找新的可破解目标，另查了财联社官方市场产品页与“热股榜”页面。官方资料分别介绍资金热力图/热股关注度，但没有将 `get_sector_heat[].is_new` 或 `get_sector_heat[].rank_change` 对应到该接口的路径、刷新时点、统计范围或正负方向。热股榜属于股票榜单页面，不能替代板块热度接口的字段定义；两条 CLS 路径继续保持现状，下一轮需寻找接口专属契约或可逐值绑定的同源页面。

- [财联社官方 APP 功能说明](https://m.cls.cn/detail/1318048)
- [财联社官方热股榜页面](https://api3.cls.cn/quote/toplist?app=cailianpress&os=android&sv=850)

## 回归结果

- `.\scripts\run_offline_checks.ps1`：完整离线维护验收通过。语法 336 个文件、mypy 305 个文件、Black 317 个文件通过；AxData、数据访问、字段同步、规范契约、Registry parity 闸门均通过，HARD FAIL 0、WARN 0。
- 离线测试：**1973 passed，1 skipped，52 deselected，12 subtests passed**，用时 700.45 秒；新增回归测试确认六个 W8 完整字典身份均被当前证据记录暂缓。
- 验收后仅补录本节结果和刷新证据哈希；没有代码、注册表语义或来源路由变更。
