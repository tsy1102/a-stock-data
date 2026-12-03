# core 核心模块

core/ 提供报告和公共业务层使用的统一数据入口、缓存、TDX/ZHB 客户端及运行配置。

| 模块 | 职责 |
|:---|:---|
| data_provider.py | Canonical 数据合约、来源路由和 fallback |
| stock_cache.py | SQLite 与内存缓存、TTL 和缓存维护入口 |
| tdx_client.py、eltdx_adapter.py | TDX 连接及 ELTDX 适配 |
| zhb_client.py、zhb_sync.py | ZHB 压缩包下载、解析和同步 |
| config.py | 网络、缓存及运行参数 |
| gd_uploader.py | 可选 Google Drive 上传 |
| _accessors.py、_tdx_handshake_patch.py | 内部访问器和 TDX 握手兼容边界 |

公共数据流和跨层约束见[架构说明](../docs/architecture.md)与[架构原则](../docs/ARCHITECTURE_THEORY.md)。模块参数以源码和 --help 为准。