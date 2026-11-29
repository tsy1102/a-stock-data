# market_sources::plate_rotation_top 采集输出容器裁决（2026-11-29）

## 裁决

将精确身份 市场源(market_sources)::plate_rotation_top 标为 disproved / collector_output_container。这只表示它不是独立的上游业务叶字段，不表示项目输出有误。

CAPTURE_UNIT_CATALOG 把 plate_rotation_top 与 plate_rotation_matrix 一并登记为 market_sources.plate_rotation_matrix 的输出路径。collect_market_sources() 只调用一次 get_plate_rotation_matrix(source="kaipan", days=20, top_n=30)，随后对前 10 个板块取 cells[0]，组装 rank、code、name、value、color。现有采集测试覆盖该投影、错误传播及不发起第二次请求的行为。

完整成功元数据筛选后，保留边界内共有 8 个合格批次；矩阵各含 10 个板块、200 个单元格，日期轴为 20 个值。采集器派生的 80 条 top 记录在 8/8 批次与公式重算精确相等。逐批目录日、请求目标日、矩阵单元日期、采集时间及 raw/meta SHA-256 见[结构审计清单](../research/20261129_r47_plate_rotation_top_container_audit.csv)。所有批次的 source_as_of_date 均为空，因此这里只使用它们判断结构和派生关系，不把采集目录日或请求日当作数据日，也不作为行情碰撞样本。

| 目录 | 矩阵采集时间 | 请求目标日 | 矩阵最新单元日期 | 板块数 | 单元数 | top 投影数 | raw SHA-256 | meta SHA-256 |
|:---|:---|:---|:---:|---:|---:|---:|:---|:---|
| 20261116 | 2026-11-16T21:27:37+08:00 | 20261116 | 2026-11-16 | 10 | 200 | 10 | 9aea7ab90ee8bd806b2f02a4f41e692f593e92b8950f5fdd1c5928a4ad83bd4a | 720411ce4f47dcdb0a317ba1b9f8ae8ab0c3e919131962625fd7ab6ede2fe788 |
| 20261117 | 2026-11-17T15:38:07+08:00 | 20261117 | 2026-11-16 | 10 | 200 | 10 | e24107af74640a2731dca87c7a4c40b5638e5b63fc3123f2141b4e7d50e302f5 | 0660a582d15965fe342d562bdd09fe5f8010c023546caafb075d57969ae4e037 |
| 20261118 | 2026-11-18T16:57:28+08:00 | 20261118 | 2026-11-18 | 10 | 200 | 10 | b3f11928136622b4dc3aef81735216f02eba899ace37c709ddec81d688e09f93 | 445a8339654ea7b01d83a28e159663c2656622a24a3305176be657e3c167f9b0 |
| 20261119 | 2026-11-19T15:29:12+08:00 | 20261119 | 2026-11-18 | 10 | 200 | 10 | db0c148f4107b7ea56fb07de5cf5bb1abd94cdb640132cf4cf2822cf473fe402 | c33dd40b7f340d0009987b4889f421c6bef8cf543f91b5caff0ce3501f07fe7f |
| 20261124 | 2026-11-24T20:13:52+08:00 | 20261124 | 2026-11-24 | 10 | 200 | 10 | 000a44ab566013f770a9a2987f63cb797cb3eb1367ff32d6ee1447ecfee1ca7f | 01b70b731c686be722703dd6e198502c34178069436307e5ce26b637af02eaf4 |
| 20261125 | 2026-11-25T22:35:14+08:00 | 20261125 | 2026-11-25 | 10 | 200 | 10 | 9da27aed9fa57df511b69dc4b98de9be37f75193bf3c2447d282bf547a480991 | bf663406c0b458a59e3674fd22a390dac02a7127c184037e30562b5c2bdb323a |
| 20261126 | 2026-11-26T16:42:38+08:00 | 20261126 | 2026-11-26 | 10 | 200 | 10 | 3cb20d1981a4fde97a55be4043aaab8716d966eb6e1731661c975c443c1bbd64 | 3c0cb251534bc38efe501965f39cb6107c477c6ac6b09a46e10ffea51d093425 |
| 20261127 | 2026-11-27T16:50:53+08:00 | 20261127 | 2026-11-27 | 10 | 200 | 10 | e46aa0b81cc6337c2c5e56cde8efe884eaa84d47387909ff5404cb7387b1ba13 | 007a0565d03babca480133902a5fe076dacf35e2f68a69b30ce89d5fe80ff216 |

## 叶字段和来源边界

本裁决只退出根列表身份 plate_rotation_top。列表内 rank/code/name/value/color 的来源路径及语义按各自精确身份独立处理；不批量删除或解释任何叶字段，不建立跨源映射，不改变来源路由、采集频率、缓存或限流。

market_sources::value 仍待破解。探索性比对仅纳入 8 个状态合格批次，按同一采集目录将 KPL strength 与矩阵 cells 的最新日期切片配对，共有 65 个板块代码交集，54 个值精确相等、11 个不等。KPL strength 和矩阵单元都没有 source_as_of_date，且矩阵最新单元日期并非每批都等于请求目标日，因此这不是严格同日碰撞或跨源等价证据；其余 15 个未通过单位状态筛选的批次不纳入统计。逐批和逐行探索数据保留在[批次清单](../research/20261129_r47_kpl_strength_batch_manifest.csv)与[对照表](../research/20261129_r47_kpl_strength_matrix_crosswalk.csv)，只作研究线索。

开盘啦官网将“板块强度”描述为其多维度综合指标，但公开文章没有给出本项目接口 get_plate_rotation_matrix 的返回字段契约，因此不能用该泛化说明把 market_sources::value 直接定案为 KPL 强度。参见[开盘啦官方文章](https://www.kaipanla.com/article/38493)。

## 可复核实现

- scripts/capture_catalog.py 登记该矩阵采集单元的两个输出路径。
- scripts/capture_field_probe.py::collect_market_sources 生成 plate_rotation_top 投影。
- scripts/audit_field_completeness.py 递归提取容器中的叶路径。
- tests/test_capture_field_probe.py 覆盖成功投影、错误传播和避免额外请求。
- 当前代码/测试哈希：
- scripts/capture_field_probe.py: 3458775b6ce5352b8d679b080289dfa79e04dc0e7c6232d5887bf243cbe1b819
- scripts/capture_catalog.py: 3ad6b79035c4e393cc6aacdc1f6acc4f4a295b7ee112e17009deb08c9f1ea6a3
- tests/test_capture_field_probe.py: 3a9455184073512a50483ae49c83d3007e2eb452b38bb3f78062f93eed24bdb7
- scripts/audit_field_completeness.py: 13450694ea8e0f6800fbc3b80861f2debccec07b88e82bbb95b360a61123db16

不改写原始归档；原始矩阵、容器成员和所有其他字段状态保持独立。
