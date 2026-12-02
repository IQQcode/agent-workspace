# {{workspace_name}}

用途：{{purpose}}

代表性行为：{{representative_behavior}}

使用平台：{{platforms}}

本文件是本工作空间的入口唯一源。AGENTS.md 与 CLAUDE.md 通过相对链接读取本文件；具体知识和操作说明放在各自责任目录。

## 找到上下文

- 知识路由：[docs/README.md](docs/README.md)。
- 资产登记：[docs/INDEX.md](docs/INDEX.md)。
- 维护记录：[docs/LOG.md](docs/LOG.md)。
- 仓库与调用关系：[repos/index.md](repos/index.md)。
- 可复用能力：`skills/名称/SKILL.md`；按问题需要读取。
- 自定义角色：`agents/`；只使用当前平台确实支持的定义。

## 工作规则

1. 先从路由与索引选择相关材料，避免全量加载资产。
2. 代码仍在目标仓库中工作；先读取其现有规则、overview、setup、test。
3. 外部资料按索引到所属系统读取当前内容，本地只保存摘要和导航。
4. 已有文件、源码和分支保持原样；新增、修改与有风险的操作区分授权。
5. 验证记录区分结构、运行、组件、集成和冷上下文。未运行标为 UNRUN，不以静态通过代替真实路径。
6. 收尾调用当前可见的知识沉淀能力，将稳定经验与当轮活动分开，更新索引并追加日志。

## 目录职责

`docs/knowledge/` 放长期规则、经验与外部索引；`docs/activity/` 放有日期的活动和证据；`skills/` 放完整技能；`agents/` 放按需定义的角色；`repos/` 放源码入口与仓库说明。

资产只保留一个正文落点，其余都是指针。工作空间移动后重新检查平台与外部源码链接。
