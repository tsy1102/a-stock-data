# 17.9 证据文件存储与复核清单

本清单记录当前树的保留决策。不会改写 Git 历史，也不把文件交给外部托管。字段语义仍以注册表和对应裁决为准。以下大小为字节，SHA-256 对应磁盘原始字节（对于 gzip，是压缩文件的字节，而非解压后的文本）。

| 留存路径（相对 `docs/field_verification/`） | 字节数 | SHA-256 |
|---|---:|---|
| [20261106/20261106_collision_report_first_pass.json](field_verification/20261106/20261106_collision_report_first_pass.json) | 43,284,281 | `e486f28f08d92e1c7be7f49788f0b6b6c68a61084383c2139998677082ef204f` |
| [20261106/20261106_collision_report_pre_review.json](field_verification/20261106/20261106_collision_report_pre_review.json) | 43,317,187 | `b9e997fafea31dcf85c11368bb0399e0a68462ba97b74ef83206db9aadfeb414` |
| [20261204/reference_repository_capture.jsonl.gz](field_verification/20261204/reference_repository_capture.jsonl.gz) | 33,090,638 | `3f66c13623136a35f1cfabc44ad1696a99f13387d62dbdfc4ef9ed8501d9d763` |

**11 月 6 日两份报告：保留原路径、原字节。** 两者在 `0b50c070` 引入，不是重复导出：首轮窗口止于 11 月 5 日，另一份止于 11 月 6 日，候选集也不同。[二次审阅](field_verification/adjudications/20261106_historical_second_pass.md)与 [KPL 裁决](field_verification/adjudications/20261106_kpl_raw_columns_semantics.md)引用了原路径和指纹。当前哈希不能倒推或替代审阅台账里已找不到的历史字节。只保留其中一个、用近似重算结果替换、或对入库文件直接重新压缩，都会破坏至少一条复核链。

**12 月 4 日参考包：保留原件和[摘要](field_verification/20261204/reference_repository_capture_summary.json)。** 原包在 `9aad1271` 引入。[采样器](../scripts/reference_repository_capture.py)使用固定文件名，续采判断还会检查已有包和摘要。此包解压至末尾通过 gzip 校验，3,254 条 JSONL 记录均能解析。摘要记有 257 个接口、18 条 efinance 路线，总状态是 `partial`；统计数不是逐项响应，`crosswalk_sha256` 是交叉表摘要而非载荷哈希。[碰撞侧](../scripts/collision_auxiliary_evidence.py)只汇总参考采样完整度，不能由摘要反向重建载荷。

**新参考包：默认留在本机。** 新生成且尚未跟踪的 `docs/field_verification/**/reference_repository_capture.jsonl.gz` 不随普通 Git 添加；摘要仍可入库。日后如需在可分享裁决中引用尚未跟踪的包，应先检查权限、保留期，记录来源、原路径、字节数、SHA-256，并在明确批准后单独纳入。不要发布读者无法取得的本机文件作为唯一证据。此规则不解除已有载荷的跟踪。

### 本地复核（仓库根目录，PowerShell 7）

```powershell
$base = 'docs/field_verification'
@('20261106/20261106_collision_report_first_pass.json',
  '20261106/20261106_collision_report_pre_review.json',
  '20261204/reference_repository_capture.jsonl.gz') | ForEach-Object {
    $f = Get-Item -LiteralPath (Join-Path $base $_)
    [pscustomobject]@{Path=$_; Bytes=$f.Length; SHA256=(Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash}
}
```

将三行逐一与上表比对。若以后必须改变存储方式，先在隔离目录离线还原到原相对路径，逐字节比对三个哈希，并验证所有引用及续采读取行为。未验证前不移动证据，不改历史快照。删掉工作树中的大文件也不会缩小历史 Git 对象。

### 17.10 本机恢复材料

- `.tmp/capture_artifact_backup/20261206-reference_repository_capture.jsonl.partial` 是未完成的参考采集，尚无对应的完整压缩包。保留供恢复，不作为完整采集或正式碰撞证据。
- `scratch/_tdxstat_full.json` 和 `scratch/_kline_raw_em.json` 未发现生产代码引用；它们是本机研究原始材料，未证明可完整重采，暂不删除。
- 旧工作树移除前已逐文件比较；不同的本机忽略文件及哈希保存在 `.tmp/audit1710_preserved_worktree/`。该目录仅供本机恢复，不是当前采集输入。删除前需复核清单及引用。

### 同批引入的小文件

下列三项均由 `e868de51` 引入，但处理方式不同：

- `sync.ffs_db` 是本机同步工具状态，不是业务证据。本轮解除 Git 跟踪，保留工作树文件；不会删除本机同步状态，也不改早期提交。
- `docs/field_verification/_reg_tmp_test.json` 和 `field_registry.json.bak_round3` **保留跟踪**。[2026-10-15 审计](PROJECT_AUDIT_20261015.md)记载旧注册表含现行注册表未覆盖的身份组合，测试名文件也含独有历史登记；当时的计数不是今天注册表的缺失数。后者工作树可为 CRLF、Git 对象为 LF；做历史字节复核时须注明比较哪一层。两者都不是现行注册表。只有在逐项证明独有登记、顺序与来源证据已在独立、可恢复的历史档案中保存，并经引用清查和离线还原验证后，才重新评估取消跟踪。
