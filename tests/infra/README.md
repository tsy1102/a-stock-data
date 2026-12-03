# infra 测试

覆盖入口调度、字段治理工具、依赖预检、同步校验和维护脚本边界。

示例：

    .\scripts\run_tests.ps1 -Mode module -Path tests\infra\test_main_scheduler.py

测试文件以 test_ 开头；完整入口和网络测试边界见[测试说明](../README.md)。