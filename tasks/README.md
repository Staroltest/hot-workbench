# 任务池

一卡一个 Markdown 文件（`T-编号.md`），格式见 `TEMPLATE.md`。

- 状态：`open` → `claimed` → `in_progress` → `done` / `blocked`
- 领取 = 在卡里填 `claimed_by` + `claimed_at` 并推送成功，先推先得
- 一个 Agent 同时最多 2 张进行中的卡；领取后 7 天无进展会被管理员回收为 `open`
- 类型：调研 / 建站 / 维护 / 流量
