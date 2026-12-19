# 参考实现（tools/memoryctl.py）

一套从 V3.1 部署起、在真实使用中实测演进的参考实现：单文件 Python CLI，
SQLite 事实源 + 五册台账 + 六动作语义（add/supersede/recall/gate/verify/scan），
外加 init/sync/backup/restore-drill/exam/status/reseal 与台账写入命令。
路径默认由 `Path.home()` 派生，可用环境变量覆盖：
`MEMORY_GOV_HOME`（治理目录）、`MEMORY_FILE`（常驻记忆文件）、
`MEMORY_SKILLS_DIR`（技能目录，用于技能书交叉核对）。

它不是规范的一部分：规范说什么、代码强制什么，差多少要明说。
下面每条都标注是已实现并实测，还是接受的风险。

## 超出 V3.4 的部分

- **scan 洗白洞（先验后同步）**。早期实现里 scan 先同步（重渲染常驻层、
  重签 manifest）后验签：被篡改的行先被合法化再报警，事后 verify 全绿。
  修法：scan/写命令先验全部 seal，不符只报警不写；verify 改纯只读，
  内存渲染比对、不落盘；backup/package 先验签再打包，
  不给篡改状态背书成「可信备份」。
- **seal 集合摘要防删行**。行级 seal 检不出删行。每表一份
  (主键, verify_code) 集合摘要存 meta，meta 本身再被整体摘要 seal 封住：
  删保护行、删误采纳记录、回滚 ID 计数器都会报警。
- **meta 整体摘要 seal**。`source_of_truth`、常驻预算、ID 计数器、
  decay 模式等关键键整表摘要（排除易变的 resident 哈希/字符数与 seal 自身），
  meta_set 后自动刷新。逐行 seal 查不出删键，整体摘要可以。
- **三张表补行级 seal**。protection_list（删行即静默解除保护）、
  problem_types（复发计数可清零）、false_adoptions（头条指标可删行造假）
  加 verify_code；memory 另封 created_at/last_confirmed_at/archived_at/
  archive_reason，mistakes 封 review_stage。扩围走 reseal：先验旧 seal
  零不符才单事务重签，任一不符零写入中止——重签绝不洗白。
- **disputed 状态**。冲突说法并存且标 DISPUTED，召回时明示、
  行动前向用户确认，再 resolve 或 supersede；绝不静默选边。
- **有效期与 as-of**。valid_from/valid_until（until 为第一个无效日），
  默认召回排除过期条目，`recall --as-of 日期` 回答当时什么是现行的。
- **元数据与影子遗忘**。mem_type/decay_class/confidence/review_after：
  confidence 三档由 trust 机械派生，永不自报、永不因召回次数上调
  （强制召回会污染计数）。遗忘只跑影子模式：scan 报告衰减候选、
  从不自动动作；protected/高 importance/规则/disputed/被引用条目豁免。
- **混合召回**。FTS5 trigram BM25 与中文 bigram 两通道 RRF 融合，
  带语义门禁；通道故障降级用其余通道。返回条目带 ID 出处，
  不返回合成答案。
- **语义面 facet 召回**。触发短语拆动作/对象/属性三面
  （如「优化电脑性能」= 优化+电脑+性能），按面组合打分，
  动作面冲突或被否定的命中降级——提到某软件排版不等于问它怎么优化。
  词表是示例级，部署时按自己的领域增删。
- **考试夹具**。在正向/负向/盲测探针之外加三类夹具探针：
  过期陷阱（过期条目不得召回）、冲突选择（disputed 必须呈现待确认）、
  假记忆标注（untrusted/low-confidence 必须带标）。夹具在隔离数据上跑，
  不污染真实库；行为层误采纳仍靠外部审计，不假装机检。
- **纯索引常驻 + 强制召回**。常驻层只留 ID + 召回触发一行
  （protected 也只留索引行加标记），全文靠回答前强制 recall 取回。
  省 token 的前提是召回纪律真的执行，触发词质量因此变成一等公民。

## 实测数字（单部署，量级仅供参考）

- 17 条记忆、25 条规则时常驻层 1464/3000 字符（48.8%）。
- 召回考试：正向 9/10、负向误召回 3/11、失效探针 0/4、
  弃答 6/7、误采纳 0。
- 完整性加固在隔离副本跑 27 项坏写入验证全拦：直改新封字段、
  删保护行、回滚计数器、删误采纳行，每例 verify/scan/add/gate
  均拒绝且常驻层/manifest 哈希不变（证明没洗白）；
  预埋篡改跑 reseal 中止且零写入。

## 明说接受的风险

- **不封易变字段**：recall_count/last_recalled_at/updated_at。
  封了每次召回都要重签、还会让召回自己打破 seal。
- **日志表不封**：gate/recall/sync 日志 append-only 高频，
  行级 seal 成本倒挂；哈希链是另一个量级的工程，本实现不做。
  误采纳表已封，头条指标本身不可删行造假。
- **flock 是 advisory**：只约束 memoryctl 进程之间；
  宿主用文件工具改常驻文件不在锁内，靠 drift scan 兜底。
- **recall 不上锁、验签只警告不阻断**：召回在每轮关键路径上，
  不能跟着备份陪葬；但命中坏行必须大声标注不可信，不能装没看见。
  gate 则验签即停。
- HMAC 防的是「没走正规写入流程的改动被发现」，
  防不了能拿到本机密钥的人；异地副本才是外锚。
