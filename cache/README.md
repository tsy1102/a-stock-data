# cache/ 运行时数据

本目录存放本机缓存及可复用行情数据，默认由 .gitignore 排除；本说明文件纳入版本控制。历史 ZHB 压缩包和本地行情文件未必能从网络无损重建，清理前先确认是否仍需离线回溯。

| 内容 | 用途 | 维护位置 |
|:---|:---|:---|
| stock_cache.db | SQLite 统一缓存 | core/stock_cache.py |
| kline/ | K 线和筹码分布 | stock_common/sc_kline_cache.py |
| zhb/ | ZHB 原始压缩包和同步状态 | core/zhb_client.py |
| zhb_parsed/ | ZHB 解析快照 | ZHB 解析模块 |
| em_industry_*.json | 行业与成分映射缓存 | stock_common/sc_datasource/_industry.py |

临时文件、测试数据库和跨进程锁写入仓库根 .tmp/，不属于持久缓存备份。

## 清理

- 使用 scripts/clean_cache.py 前先查看 --help 并确认作用范围。
- 按目标文件或子目录清理；不要整体删除 cache/。
- 不要手工编辑 .db、.pkl、.zip 或 .bin 文件。
- cache/ 下唯一长期跟踪的说明是本文件。