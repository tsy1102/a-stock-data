# 测试说明

测试通过 scripts/run_tests.ps1 运行。默认离线模式拦截外网并排除 real_network 用例；真实网络测试必须显式选择对应模式并符合当前授权。

## 分区

| 目录 | 覆盖范围 | 说明 |
|:---|:---|:---|
| core/ | 统一数据层、缓存、类型、日历和核心服务 | [core/README.md](core/README.md) |
| data/ | 来源适配器、解析、限流与数据契约 | [data/README.md](data/README.md) |
| infra/ | 调度器、字段工具、依赖和维护边界 | [infra/README.md](infra/README.md) |
| reports/ | 五大报告、渲染和章节契约 | [reports/README.md](reports/README.md) |
| 根目录 | 碰撞、采集、字段注册与跨模块行为 | 文件名以 test_ 开头 |

## 运行

从仓库根目录执行：

    .\scripts\run_tests.ps1 -Mode skip_real
    .\scripts\run_tests.ps1 -Mode module -Path tests\core\test_core_routing.py
    .\scripts\run_tests.ps1 -Mode expression -Expression "test_cache"
    .\scripts\run_tests.ps1 -Mode real

完整静态检查和离线回归入口是 scripts/run_offline_checks.ps1。真实网络用例使用 pytest.mark.real_network；新增 marker 前先登记在 pyproject.toml。以脚本帮助和当次验收输出为准，不在此维护易过期的测试数量或最近结果。