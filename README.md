# 内容资产管理中台 · 导入插件

在 Claude Code 或 Codex 里，把这次对话做出来的东西直接存成内容中台的草稿：工作流（步骤、提示词、文件）、用它做出的成片、素材、爆款链接。也能检索并批量删除你自己上传的成片和素材。

数据按团队的《导入数据标准》（schema_version 1）整理。

状态：0.2.5。导入成片时要填写语言，这一批新建的成片都用这一个。中文和汉语、English 和英语这类同一种语言会收成同一个名字。0.2.3 新增删除，需要中台部署了删除接口（`/v1/content-assets-import/deletes`）才能用。

## 怎么用

在对话里提到插件，或者直接说「把这次做的导入内容中台」。之后：

1. 它先问能不能读当前对话和工作目录，你同意后才读。
2. 它问你导入到哪个 Project。这一批里有成片时，再问这些成片用的语言，整批共用一个，不会自己猜。汉语会记成中文，English 会记成英语。
3. 它列出清单：要导入哪些工作流、成片、素材、链接，剔除了哪些密钥，没导入什么。
4. 你确认后它上传，返回每一条草稿的链接。
5. 草稿只有你自己看得到，去网页上核对后发布。

## 删除自己上传的成片和素材

直接说「把中台里我传的法式卧室那几条成片删掉」这类话。之后：

1. 它按你说的关键词、类型、项目、工作流、上传日期，找出**你自己上传的**成片和素材。
2. 你挑要删的，它向中台要一份删除清单，列给你看：标题、类型、项目、日期、草稿还是已发布。
3. 你明确回复确认后，它才真正删除，最后告诉你删了几条、哪些没删成。

规则：

- 只能删成片和素材。爆款视频、工作流、素材组都不能删。
- 只能删自己上传的，别人的不会出现在检索结果里，中台也会拦。
- 删除不可恢复。一次最多 50 条。
- 清单带一个确认码，只对这份清单有效、10 分钟内用一次。改了清单或过期了，要重新生成。

## 安装

Claude Code：

```sh
claude plugin marketplace add <组织>/<这个仓库>
claude plugin install content-assets@content-assets-plugin
```

Codex：

```sh
codex plugin marketplace add <组织>/<这个仓库>
codex plugin add content-assets@content-assets-plugin-codex
```

Codex 的清单是照 Kabo 公开插件的写法做的，还没有在 Codex 里实际装过。

## 导入令牌

在内容中台页面生成导入令牌后，自己保存到本机，二选一：

- 文件 `~/.kabo/content-assets-token`，权限设为 600。
- 环境变量 `KABO_CONTENT_ASSETS_TOKEN`。

不要把令牌贴进对话。插件和 agent 都不会读取或显示它，只有上传脚本在发请求时使用。

连预发环境：设置 `KABO_CONTENT_ASSETS_URL`。

## 目录

```
.claude-plugin/            Claude Code 的清单
.agents/plugins/           Codex 的清单
plugin.json                通用插件清单
skills/delete-content-assets/
  SKILL.md                 检索和删除的流程与规则（脚本用导入那边的 hub.py）
skills/import-content-assets/
  SKILL.md                 流程和规则
  references/              什么算什么、字段怎么填
  scripts/hub.py           扫描密钥、打包、上传（只用 Python 标准库）
docs/backend-api.md        给研发：需要新增的导入令牌和接口
```

## 脚本

```sh
python3 skills/import-content-assets/scripts/hub.py scan <路径>
python3 skills/import-content-assets/scripts/hub.py pack --manifest manifest.json --out plan
python3 skills/import-content-assets/scripts/hub.py upload --plan plan --dry-run
python3 skills/import-content-assets/scripts/hub.py find --q 卧室 --kind 成片
python3 skills/import-content-assets/scripts/hub.py delete --ids <id> <id>
python3 skills/import-content-assets/scripts/hub.py delete --confirm <确认码>
```

- `scan`：报告看起来像密钥的位置，只给名称和行号，不显示值。
- `pack`：按标准校验清单，把工作流文件复制出来、把密钥的值替换成占位、生成包里的 `manifest.json`、打成 zip。`.env` 文件不打包。不会改动原文件。
- `upload --dry-run`：不发请求，只显示会发什么。
- `find`：列出你自己上传的成片和素材，可按关键词、类型、项目、工作流、日期筛选。
- `delete --ids`：不删除，只向中台要删除清单和确认码。
- `delete --confirm`：按确认码删除那份清单。

## 已知的限制

- 密钥是按常见格式识别的，可能漏。所以上传工作流前必须由人确认一次。
- 成片必须有视频文件，并且必须对得上一个工作流。
- 线上的内容中台现在存不下标准里的大部分字段（步骤、素材组、发布链接等），见接口说明第 1 节。
- 文件上传没有做断点续传。
- 还没有「把工作流拉取到本地」。
