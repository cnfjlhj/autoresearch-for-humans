# 可复现远端实验 Gate：把运行经验变成防呆系统

适用于需要 SSH、异构加速器、长任务、resume 或科学对比的研究实验。

## 规则

1. **先有 profile contract，再有 launcher。**把模型、token 上限、拓扑、种子、预算、训练更新数、评估器与 evidence class 写成机器可读文件；不要让聊天文本或随手 `export` 成为唯一记录。
2. **配置必须 fail closed。**profile 中的科学相关变量若与环境冲突，应在占用加速器前失败。禁止为“能跑”静默降 token、卡数、预算或 evaluator。
3. **运行前要有可执行 preflight。**至少检查：目标解释器/模型/SDK、源码修复 hash 或特征、目标测试集、并发 writer、resume artifact 的因果一致性。
4. **source 顺序也是环境契约。**若 SDK 依赖未设置变量，先 `source`，再 `set -u`；这一顺序应锁在 launcher，而不是让操作者重猜。
5. **每一次发车写 receipt。**receipt 至少包含 contract SHA、关键源码 SHA、有效配置、环境身份、已有 artifact hash、测试命令/状态和开始时间。
6. **resume 是状态机，不是重跑。**完成的 artifact 保持不可变；恢复逻辑读取 checkpoint/receipt 后只执行缺失阶段。重复 archive 计数、重复 rollout 或覆盖失败记录都应直接失败。
7. **单 run directory 只允许一个 writer。**用 `flock` 或等价锁；状态脚本必须能先告诉操作者“在跑、失败、可恢复、已完成”，而不是靠 grep 猜。
8. **把执行证据和科学结论分开。**`exit=0`、artifact 存在、测试通过属于 Type-A execution facts；“方法正确、效果更好、可发表”仍需匹配的实验设计与独立结果审查。

## 最小文件组

```text
experiments/<profile>_contract.json
experiments/preflight_<profile>.py
experiments/launch_<profile>.sh
experiments/inspect_<profile>.py
experiments/<PROFILE>_RUNBOOK.md
<RUN>/preflight.json
<RUN>/terminal_receipt.json
```

这样“如何跑”是可执行资产，而不是一次会话里暂时记住的事实。
