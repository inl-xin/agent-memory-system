# Agent Memory System

[English](#english) | [中文](#中文)

## English

A long-term memory governance method for AI agents, packaged as a reusable skill. It runs in production every day for a personal agent; this repo is the method, templates and references, not anyone's private memory.

One-line version: one source of truth (a local file or SQLite, pick one), every memory carries a fixed ID for life and states when it should be recalled, five small ledgers sit beside it for rules, pending work, mistakes and skills, irreversible actions check memory first as a hard gate, and every synced copy carries checksums so tampering is detected, never silently absorbed.

### Why

Agent memory usually dies in boring ways: an auto-summary quietly rewrites or downgrades an entry; the same fact lives in two places and the copies drift; a sync renames a title and orphans a ledger row; a copy gets edited elsewhere and nobody knows which version is true. This method makes those failures structurally impossible, or at least loud when they happen.

### The method in six rules

1. **One source.** The single source of truth is either a local `MEMORY.md` or a local SQLite database — pick one, one writer only. Everything else is a derived view: sync out, never write back. On conflict, the source wins.
2. **Fixed IDs.** Every memory gets an ID at birth (e.g. `m-001`), unchanged for life, never reused after deletion. Renames and merges are ordinary field updates, because sync reconciles by ID, not by title.
3. **When to recall.** Every entry states its trigger in one line — the situation where it should come to mind — plus cross-references to related entries. A memory without a trigger never surfaces when it matters.
4. **Five ledgers.** Beside the source sit five small ledgers (local SQLite): memories, rules, pending tasks, mistakes, skills. Before starting work, recall by keyword across all five, then open the ledger that matches the task. The mistake ledger is not decoration: past errors and their prevention rules must actually be applied.
5. **Hard gate before irreversible actions.** Before messaging on the user's behalf, spending money, or deleting/overwriting anything, check the relevant memories and history first. A circuit in the workflow, not a reminder that depends on the model remembering.
6. **Checksums and backups.** Synced copies carry per-row checksums; file sets carry signed hash manifests. A mismatch is treated as suspected tampering: stop, report, never quietly overwrite or restore. Daily backups, local plus offsite.

### Governance layer (current version, V3.5)

Running the method exposed execution gaps, not design gaps, so later versions added: an explicit authority hierarchy (latest user instruction > memory/rules > manuals > daily logs) where temporary exceptions never silently become permanent rules; six-slot entry writing (state / trigger / action / boundary / exception / fallback — and the fallback is never invented, because retired rules resurrect through made-up else-branches); trust levels and supersede timelines instead of in-place edits; validity windows enforced at recall time; HMAC seals covering everything recall trusts, plus table-level collection digests that catch silent row deletions; nightly "sleep consolidation" that runs a fixed recall exam (120 cases) before and after, repairs aliases through a candidate gate, and rolls back if the system got worse at remembering; and shadow-forgetting reports that propose decay candidates with evidence but never delete on their own.

The full design history, version by version, is in the Chinese section below — it is the detailed spec. The skill itself (`SKILL.md`) is what an agent executes.

### How to use

Copy this directory into your agent's skills folder, pick your source of truth (file at workspace root, or database inside the workspace), and the ledger database is created on first run. Agents without a local filesystem: see `references/no-code-variants.md` for cloud-table variants.

Hand this repo to your agent and let it set up its own memory governance.

### License

MIT

---

## 中文

一套给 AI Agent 用的长期记忆方法，打包成一个可复用的技能。

一句话版本：一个源头是唯一事实源（本地文件或 SQLite 二选一），每条记忆带终身不变的固定 ID，每条记忆写明「何时想起」，记忆文件旁有五本小台账管规矩、等待事项、错误和技能，不可逆动作前强制查记忆，每份同步副本带校验码，篡改会被发现而不是被悄悄吸收。

## 为什么需要它

Agent 的记忆通常死在无聊的地方：自动整理悄悄改写或降级了一条记忆；同一事实存了两份、副本慢慢漂移；同步时改了标题、台账行变孤儿；副本在别处被编辑，没人知道哪个版本是真的。这套方法的目标是让这些失效在结构上不可能发生，或者至少发生时足够响。

## 方法六条

1. **一个源头。** 唯一事实源可以是本地文件 `MEMORY.md`，也可以是本地 SQLite 数据库，二选一、只许一个写者。其他一切都是派生视图，只许往外同步、不许反向写回。副本冲突时以源头为准。数据库源换来原子写入、触发器与全文检索；文件源换来人工可编辑。
2. **固定 ID。** 每条记忆出生时领一个 ID，如 `m-001`，终身不变，删掉也不回收。改名、合并都是普通字段更新，因为同步按 ID 对账、不按标题。
3. **何时想起。** 每条记忆用一句话写明触发场景：什么情况下应该想起它。相关条目互加「参见」指针。没有触发条件的记忆，关键时刻永远不会被想起。
4. **五册台账。** 源头旁放五本小台账（本地 SQLite）：记忆库（记忆正文或索引）、规则集（长期规矩与裁决，一条一行）、任务栏（一切等待事项）、错题本（错误与防再犯）、技能书（技能状态与变更）。接活开工前按任务类型查对应册子。
5. **不可逆动作硬门禁。** 代用户发消息、花钱、删除或覆盖任何东西之前，先查相关记忆条目与历史沟通。这是流程里的电路，不是靠想起来才做的提醒。
6. **校验与备份。** 同步副本逐行带校验码，文件集带签名哈希清单。对不上按疑似篡改处理：停手、汇报、绝不擅自覆盖或恢复。每日备份，本地多份加异地一份。换组件时新旧并行跑一阵再退役旧的。

## 仓库结构

- `SKILL.md`：Agent 执行的技能指令。
- `skill.yaml`：技能描述文件。
- `templates/MEMORY.md`：记忆文件模板，含条目格式。
- `references/five-ledgers.md`：五册台账与接活路由。
- `references/integrity.md`：校验、备份与迁移规矩。
- `references/no-code-variants.md`：无本地文件系统的 Agent 变体——豆包+飞书多维表格、WorkBuddy+腾讯文档，五册变五张云表。

## 治理层（V2.1）

方法跑了一阵后暴露的是执行缺口、不是设计缺口：规矩写了但登记靠 Agent 自觉，后台整理可能静默降级条目，也没人验证记忆到底有没有被想起。治理层补五件：

- **权威等级。** 用户最新指令 > 记忆文件/规则集 > 操作手册 > 人物页 > 每日日志（历史记录，无现行效力）。指令分普通任务、临时例外、长期变更三类；临时授权绝不悄悄变成长期规矩。
- **收尾五项检查。** 任务收尾查：新事实、新规矩、等待事项、错误、技能变更。有待处理项就不算完成。
- **预算门禁。** 常驻记忆文件有字符预算。超过 90%，新增必须先释放至少等量空间；到 100% 禁止直接写入。
- **保护清单。** 一份关键条目 ID 短名单，每次同步检测。确认是后台降级才可自动恢复；原因不明只报警；版本冲突停手询问。绝不因为 ID 缺失就恢复旧文本。
- **月度验证。** 召回测试（记忆检索加规则执行，含不该触发的负向场景）与本地、异地备份隔离恢复演练。从没恢复过的备份只是希望，不是备份。

## 怎么用

把本目录复制到你的 Agent 技能目录，选定源头（文件放工作区根目录，或数据库放工作区内），台账数据库在技能首次运行时创建。没有本地文件系统的 Agent 看 `references/no-code-variants.md` 的云表格变体。

## V3.1 修订

- **trust 三级。** 每条记忆带来源与信任级（user/verified/untrusted）；外部内容默认 untrusted，不得直接成规矩。
- **supersede 时间线。** 事实变化不就地改：新条目新 ID 串链，旧条目保留并标失效日期；就地编辑只修笔误。
- **负向探针与盲测。** 召回考试含「形近意错」的负向题，正向命中率与负向误召回率分开报；另留未入题库的盲测探针月度轮换，防开卷。
- **误采纳率为主指标。** 错误条目被实际采用才算，目标 0；误召回只作基线。
- **5 行下沉规则。** protected 永不下沉、superseded 先下沉、90 天未用、零引用、下沉留指针不删除；不用淘汰分公式。
- **六动作语义。** add/supersede/recall/gate/verify/scan，CLI 或触发器加脚本都算实现。
- **预算按实现定、公开规范滞后不超过 1 个提交。** 实测数据见 `eval.json`（脱敏）。

## V3.2 修订（召回排序）

- **RRF 多通道融合。** 召回拆成并行通道——关键词/全文、语义向量、别名精确命中——各自出排名，用 Reciprocal Rank Fusion（权重/(60+名次) 求和，别名精确权重最高）融合。一条融合规则替代逐次考试打上去的加分与插入补丁。
- **语义门禁保留。** 相似度低于阈值的记忆条目从融合结果里剔除；无门禁的融合会让语义通道把无关条目带进每次结果。
- **返回条目不返回合成答案。** 调用方需要 ID 出处来引用、核对、过门禁；合成答案掩盖出处还引入随机性。
- **先考试后上线。** 权重与阈值事前定死、不对考试调参；300 题（正例 195、负例 105）实测正例命中 188→193、负例误召回 76→78，带环境变量开关可回退。
- **文档扩展默认不用。** 给每条记忆预生成假想问句拼进 embedding 会整体抬高相似度、稀释固定门禁（同卷负例误召回 76→84、正例持平）。无门禁流水线里有效的招，搬进有门禁的流水线可能添乱，先在自己流水线里考。
- **通道故障降级。** 任一通道挂掉（向量服务不可用、索引缺失）就用其余通道继续召回，召回在每件任务的关键路径上，不能跟着陪葬。

## V3.3 修订（六格写作模板）

- **状态+判断+动作，再补边界/异常/else。** 新登记、改版、瘦身的条目按六格写：状态（这条管的变量）、if（何时想起）、动作（想起后做什么）、边界（什么不算、别触发）、异常（状态对不上怎么办）、else（条件不成立的默认）。自然语言省略后三格靠人脑补，Agent 临场脑补就是猜；登记时写明，无则写无，绝不让模型编 else——已废除的规矩最容易从 else 里复活。
- **是写作模板，不是表结构、不是召回机制。** 10 条试点考试：结构化没提升召回（边界关键词对不上真实误召回问法、结构化 embedding 与现行文本打平）。价值在登记质量：过期状态、空格、编造默认一拆就暴露，不再埋在层层叠加的长正文里。
- **不全量重写存量。** 条目被创建/改版/触及时顺手六格化，存量自然收敛；已确认过期的长条目优先瘦身，旧文进历史归档。

## V3.4 修订（完整性、试点表、睡眠巩固）

- **seal 覆盖召回信任的一切。** 每行校验码（HMAC）覆盖标题、类别、状态、摘要、别名、正文，不只正文——召回按摘要和别名排序，seal 不管的别名被改就是无声的排序攻击。扩围时先验全部旧 seal，再一次性重签全表并要求零不符，旧函数保留审计。
- **同步原子化、先验签后写。** 同步/渲染加非阻塞文件锁（第二个进程大声失败而不是交错写）、写前验全部 seal 不符即中止、全文索引单事务重建（没有删完待建的空窗）、渲染文件临时写后原子替换。规格承诺了脚本没强制的性质，比不承诺更糟——审计要查「声称的约束与代码强制的约束之间的差」，不只查表结构。
- **引用与历史在库里强制，不靠调用方自觉。** 历史触发器覆盖全部列（后加的列不补就会静默逃出历史）；关系端点、反馈目标、保护清单加校验触发器拒绝悬空/自环写入；FTS 加同步触发器防两次重建之间过期；状态字段加枚举触发器。每道门禁都要用一笔坏写入证明它真的拦。
- **试点表靠证据去留。** 两张可选表带复查日期试点：`entry_relations`（see_also/supersedes/depends/conflicts/governs，从既有参见指针与规则引用回填）与 `recall_feedback`（adopted/ignored/false_adoption/missed，让误采纳率可测而不是凭感觉）。一张表值得留的前提是写的人、读的人、保留规则都明确；复查时按真实数据与真实消费者决定去留，不按「听起来有用」。条目几百量级时，表的成本是治理不是性能。
- **睡眠巩固：离线巩固、做梦出题、防遗忘验收。** 每晚备份前：先跑正式召回考试、快照、经候选门禁修未映射别名、只报告重复/零命中/新条目不自动改正文；再「做梦」——便宜模型只喂脱敏标签（绝不喂正文与密钥）自造口语探针题，进独立梦题池、永不进正式基线，防系统背自己的考题；梦题答错进待审候选门禁不自动入库，巩固期间不动阈值。巩固后再考正式卷：正向掉分或负向误召回变多就回滚快照并报警。巩固必须证明自己没让系统遗忘——新学挤掉旧知正是要防的失效模式。试点实测正向 75/75→75/75、负向误召回不变、修别名 1 条、梦题 12 题全命中。
- **外部审计只给结构不给内容。** 第二个模型审计记忆系统只喂 schema 与聚合统计；全量喂正文是一次性明确授权的例外，永不成为常态。审计结论先本地核实再修，修复按严重度批量——能用的系统有治理债，不逐条发现逐条重构。

## V3.5 修订（采纳同行 PR 的做法，本地自研落地）

- **集合摘要防删行【已实现】。** 行级 seal 证明行没被改，证明不了行没被删。每张关键表把排序后的（主键，校验码或行哈希）集合摘要存 meta，meta 再整体摘要 seal——删保护行、删误采纳记录、回滚 ID 计数器都报警。原本没行级 seal 的表（保护清单、问题类型、误采纳）先补行级 seal。verify 只读报警；sync 先验后写、摘要不符中止；刷新摘要是合法写入后的显式 accept 步骤，永不自动——每次 sync 自动刷新等于把删行洗白成合法。accept 路径仍拒绝行级 seal 不符，只给未封的新行补封。坏写入实测：事务里删保护行与误采纳行双双报警，回滚恢复全绿，改封字段被行级 seal 抓。
- **有效期在召回时强制【已实现】。** 条目带 valid_from/valid_to（valid_to 为首个无效日）；默认召回在所有通道排除过期与未生效条目，包括不带有效期信息的全文命中；as-of 参数回答某天当时什么是现行的。有字段不强制等于装饰。
- **考试夹具三类【已实现】。** 每晚在隔离副本上跑、永不碰真实库：过期陷阱（过期条目默认不得召回、as-of 窗口内必须召回）、冲突选择（争议条目必须带标呈现、不得静默选边）、假记忆标注（untrusted 条目必须带未验证标）。夹具测的是探针考试看不见的行为。
- **disputed 争议条目【部分实现】。** 冲突说法并存标争议，召回带可见标注呈现，行动前等用户确认，绝不静默选边。参考部署现以 trust 字段标记加召回标注落地，正式状态枚举待表结构迁移。
- **影子遗忘【已实现，只报告】。** 衰减候选（年久、从未被召回、无保护）每晚只报告、从不自动动作；受保护、被引用、规则类豁免。遗忘是用户决定，系统负责带证据呈报候选。
- **未经考试不采纳：** 语义面 facet 召回与纯索引常驻仍是候选；同行小规模实测（17 条）不能未经检验搬到更大量级的台账。

## 许可

MIT
