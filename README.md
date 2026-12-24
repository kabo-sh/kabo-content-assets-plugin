# 内容资产管理中台 · 导入与管理插件

在 Claude Code 或 Codex 中，用自然语言完成两件事：

1. **一键导入成草稿**：把当前对话产出的工作流（步骤、提示词、可执行文件及文稿引用的本地分镜图）、成片（含语言标注）、可复用素材、爆款参考（任意平台链接或本地原视频）存为内容中台私有草稿，同批内容自动关联。
2. **检索并批量删除**：按关键词、类型、项目、工作流或日期，检索并批量删除你自己上传的成片和素材。

数据按团队《导入数据标准》（`schema_version: 1`）整理。

> **当前版本**：`0.2.5`（导入、成片语言归并、本地爆款登记、本地分镜图自动打包、检索与批量删除均已上线）  
> **中台地址**：<https://kabo.sh/admin/content-assets/>  
> **插件仓库**：<https://github.com/kabo-sh/kabo-content-assets-plugin>

---

## 快速开始（3 步配置）

### 1. 生成访问令牌

打开内容中台「我的工作区 → 访问令牌」，填写名称 → 点击「生成」→ 点击「复制」。  
明文只会出现这一次，丢失就重新生成；用该令牌导入或删除的内容都记在你名下。

### 2. 在本机保存令牌

二选一：

- **方式 A（推荐，Claude Code 和 Codex 共用）**：打开「终端」，粘贴下面命令并回车，看到「粘贴令牌后回车」时粘贴令牌再回车（令牌写入 `~/.kabo/content-assets-token`，权限 `600`，不进命令历史）：

  ```sh
  (umask 077; mkdir -p ~/.kabo; printf '粘贴令牌后回车：'; read -rs t; printf '%s' "$t" > ~/.kabo/content-assets-token; echo; echo 已保存)
  ```

- **方式 B（环境变量）**：设置 `KABO_CONTENT_ASSETS_TOKEN`。

> **安全提醒**：不要把令牌贴进 Claude、Codex 对话框，也不要发到群里。若不慎泄露，请在「我的工作区 → 访问令牌」点击「作废」并重新生成。  
> 连预发环境时，可额外设置环境变量 `KABO_CONTENT_ASSETS_URL`。

### 3. 安装插件

确认你的 GitHub 账号有权限访问 `kabo-sh/kabo-content-assets-plugin`（没有权限找研发开通）。

**Claude Code**：在终端依次运行

```sh
claude plugin marketplace add kabo-sh/kabo-content-assets-plugin
claude plugin install content-assets@content-assets-plugin
```

**Codex**：先在终端运行

```sh
codex plugin marketplace add kabo-sh/kabo-content-assets-plugin
```

然后打开 Codex，输入 `/plugins`，找到「内容资产管理中台」点击安装。

安装完成后，**重开一次 Claude Code 或 Codex** 即可使用。

---

## 功能一：导入内容到中台

在做完东西的那个对话里直接说，例如：

- `把这次做的导入内容中台`
- `把这次对话做出来的流程导入中台，作为一个工作流`
- `把这个文件夹里的成片和素材导入中台，关联到 <爆款链接>`

### 执行流程

1. **征得读取同意**：插件会先询问是否允许读取当前对话和本次用到的工作目录，你同意后才开始读取。
2. **确认 Project 与成片语言**：
   - 询问要导入到哪个 Project。
   - **本批包含成片时，必问成片语言**（整批新建成片共用这一个，不会自己猜）。打包时会自动归并常见同义写法：
     - `中文` / `汉语` / `普通话` / `Chinese` → `中文`
     - `英文` / `English` → `英语`
     - `日文` / `Japanese` → `日语`
     - `韩文` / `Korean` → `韩语`
     - `西班牙语` / `西班牙文` / `Spanish` → `西语`
     - `巴西葡萄牙语` / `巴西葡语` / `PT-BR` → `巴葡`
     - 其余写法（如 `法语`、`粤语`、`葡语`）按原样保留。
3. **自动识别四类资产**：
   - **工作流（Workflow）**：提取最终跑通的方法步骤、提示词和最小可运行文件集；文稿内以 `![说明](相对路径.png)` 引用的本地分镜图会自动收进工作流包并登记为素材。
   - **成片（Output）**：本次保留的最终成片视频，必须关联到一个工作流。
   - **素材（Asset）**：可复用的图片、视频片段或音频。
   - **爆款参考（Viral）**：支持**任意平台链接**，也支持直接登记工作目录里的**本地原视频**（`.mp4` / `.webm` / `.mov` / `.m4v`）。同批导入的工作流、成片、素材会自动关联到本批爆款。
4. **核对清单与密钥脱敏**：插件展示完整导入清单（数量、关联关系、语言、体积、剔除了哪些密钥、跳过哪些 `.env` 文件及没导入什么）。
5. **确认上传**：你明确回复确认（并确认工作流内无残留密钥）后才执行直传，返回每条草稿链接。

草稿只有你自己看得到，打开网页核对无误后发布即可；已发布的成片还可以进一步提交到 **Makmok 样片库**，并在中台的 **「Makmok 主页映射」** 拖拽调整展示顺序。

> **关于密钥误报**：自动检测按常见模式识别。若某处被误报为密钥（例如普通变量名、URN 或常量），插件会展示具体文件与行号；经你确认不是密钥后，才可将该 `"file:line"` 加入工作流的 `notSecrets` 并重新打包。

---

## 功能二：检索并批量删除自己上传的成片和素材

直接说，例如：

- `把中台里我传的法式卧室那几条成片删掉`
- `帮我查一下上周我传到 Makmok 的素材`

### 执行流程

1. 按关键词、类型（成片/素材）、Project、工作流或日期，检索**你自己上传的**成片和素材（含草稿和已发布）。
2. 你挑出要删除的条目后，插件向中台申请一份带确认码的删除清单（标题、类型、项目、日期、状态）。
3. 你明确回复确认后，插件才执行永久删除，并汇报成功与失败明细。

### 删除规则

- **只能删成片和素材**：爆款视频、工作流、素材组不能通过插件删除。
- **只能删自己上传的**：别人的内容不会出现在检索结果里，中台也会拦截。
- **不可恢复**：单次最多 **50 条**。
- **确认码限制**：只对当前清单有效，**10 分钟内单次可用**；修改清单或过期后需重新生成。

---

## 仓库目录

```text
.claude-plugin/                              Claude Code 插件与市场清单
.agents/plugins/                             Codex 市场清单
.codex-plugin/plugin.json                    Codex 插件清单
plugin.json                                  通用插件清单
skills/
  import-content-assets/
    SKILL.md                                 导入流程与规则
    references/
      what-to-import.md                      四类资产识别与拆分规则
      fields.md                              清单字段规范
    scripts/
      hub.py                                 扫描密钥、打包、上传、检索、删除（仅用 Python 标准库）
      hub_pack_test.py                       打包与校验单元测试
  delete-content-assets/
    SKILL.md                                 检索与删除流程与规则（复用 hub.py）
docs/backend-api.md                          给研发：导入令牌与后端接口说明
```

---

## 本地脚本命令

`hub.py` 位于 `skills/import-content-assets/scripts/hub.py`（需要 Python 3.9+，零第三方依赖）：

```sh
python3 skills/import-content-assets/scripts/hub.py context
python3 skills/import-content-assets/scripts/hub.py scan <路径>
python3 skills/import-content-assets/scripts/hub.py pack --manifest manifest.json --out plan
python3 skills/import-content-assets/scripts/hub.py upload --plan plan --dry-run
python3 skills/import-content-assets/scripts/hub.py find --q 卧室 --kind 成片
python3 skills/import-content-assets/scripts/hub.py delete --ids <id> <id>
python3 skills/import-content-assets/scripts/hub.py delete --confirm <确认码>
```

| 命令 | 作用 |
| --- | --- |
| `context` | 拉取当前中台的 Project、账号池、素材组与已有工作流列表 |
| `scan` | 扫描疑似密钥位置，只输出名称与行号，不显示值 |
| `pack` | 校验清单、脱敏复制工作流文件、跳过 `.env`、生成 `manifest.json` 并打包 zip（不改动原文件） |
| `upload --dry-run` | 仅预览会发送的请求，不实际上传 |
| `find` | 检索本人上传的成片和素材（支持 `--q`、`--kind`、`--project`、`--workflow`、`--since`、`--until`） |
| `delete --ids` | 仅生成删除清单与 10 分钟有效的确认码，不执行删除 |
| `delete --confirm` | 按确认码永久删除清单内条目 |

---

## 常见问题

- **提示找不到导入令牌**：未在 `~/.kabo/content-assets-token` 保存令牌或未设置 `KABO_CONTENT_ASSETS_TOKEN`，按「快速开始第 2 步」配置即可。
- **提示令牌无效 / 已作废**：在内容中台「我的工作区 → 访问令牌」重新生成一个并覆盖保存。
- **无权访问插件仓库**：你的 GitHub 账号需加入 `kabo-sh` 并拥有该仓库权限，找研发开通。
- **自动脱敏误报**：看到 `NAME（file:line）` 确实不是密钥时，向插件确认后可加入 `notSecrets` 重新打包。
- **上传中途失败**：直接对插件说「重试」即可。批次按内容生成幂等键，已成功条目不会重复创建。

---

## 当前限制

- 密钥检测基于常见格式模式，可能存在漏报，因此上传工作流前必须由人工确认一次。
- 成片必须包含视频文件，并且必须关联到一个工作流（无对应工作流的视频可改为作为素材导入）。
- 单文件上传暂不支持断点续传。
- 暂不支持把中台里的工作流一键拉取到本地。
