# 狗求杯接龙统计

这个仓库只发布 **狗球求求球杯** 的群接龙统计

- GitHub 仓库：<https://github.com/twoearcat/gouqiu>
- GitHub Pages：<https://twoearcat.github.io/gouqiu/>
- 默认分支：`main`
- 远程地址：`origin https://github.com/twoearcat/gouqiu.git`

推送到 `main` 后，GitHub Pages 会自动发布。通常等待 1 到 5 分钟，再用无痕窗口或强制刷新查看最新数据

## Agent 触发词规则

后续 agent 必须先按主人的原话判断要执行哪条流程，不能默认顺手更新年度报告

| 主人原话 | 必须执行的流程 | 年度报告是否允许修改 |
| --- | --- | --- |
| “更新数据”“更新接龙数据”“刷新接龙统计” | 只运行 `.\scripts\update-and-push.ps1 -Push` | 不允许 |
| “更新年度报告”“年度报告也更新”“全部更新”“连年度报告一起更新” | 运行 `.\scripts\update-annual-report.ps1 -Push` | 必须更新 |
| “检查一下”“看看数据”“先别更新” | 只做只读检查 | 不允许 |

普通“更新数据”只更新 `data/dashboard-data.json` 和首页 `index.html`，不得运行年度报告脚本，也不得修改 `annual-report/index.html`

只有主人明确强调要更新年度报告时，才允许执行年度报告自动化流程。年度报告流程会同时刷新接龙统计并推送，确保主人打开网页就能看到完整的新版本

如果年度报告生成出现“称号墙覆盖不一致”、成员身份冲突、源数据一致性失败或测试失败，agent 必须停下来报告具体原因，不能跳过检查，也不能手工修改最终 HTML 冒充生成结果

## 页面结构

- `index.html`：公开接龙统计首页，不含复制、导出、返回选群等管理入口
- 右下角入口：点击后在同一页面全屏打开年度报告
- `annual-report/index.html`：年度报告，通过独立 `iframe` 加载，CSS 和脚本不会互相污染
- `data/dashboard-data.json`：当前公开统计数据的唯一数据源
- `site.config.json`：固定群名、站点标题和年度报告路径
- `src/dashboard.template.html`：公开首页模板
- `scripts/`：数据更新、首页构建和测试辅助脚本

所有页面资源都使用相对路径，不能改成以 `/` 开头的根路径，因为 GitHub Pages 地址带有 `/gouqiu/` 子路径

## 年度报告同步规则

年度报告的唯一基准文件是

```text
E:\wanjv\exports\2026狗球年度报告\index.html
```

原年度报告目录是本地生成源，不是公开部署仓库。不要从这个目录执行 `git push`，因为它和公开仓库指向同一个远程，推送会覆盖当前接龙统计主页

只有主人明确要求更新年度报告时，运行

```powershell
Set-Location E:\wanjv\狗求杯接龙统计
.\scripts\update-annual-report.ps1 -Push
```

这个脚本会自动完成

- 检查公开仓库位于 `main`，且暂存区没有混入其他文件
- 在原年度报告目录运行 `build_audit.py`
- 运行 `build_candidates.py` 重新计算年度统计
- 运行 `check_source_consistency.py` 检查关键事实
- 运行 `build_report.py` 生成 `群年度报告.html`
- 将 `群年度报告.html` 同步成原目录的 `index.html`
- 整文件同步到本仓库的 `annual-report/index.html`
- 校验两个年度报告文件的 SHA-256 完全一致
- 运行公开站点测试和年度报告口径检查
- 只提交 `annual-report/index.html`
- 最后更新接龙统计并推送到 `origin/main`

如果还需要重新导出十张分卡和年度长图，才额外传入

```powershell
.\scripts\update-annual-report.ps1 -ExportImages -Push
```

不要在公开仓库和原年度报告目录里分别手工改数据，也不要用公开仓库里的旧副本反向覆盖原年度报告

## 普通更新数据

主人只说“更新数据”或“更新接龙数据”时，只运行

```powershell
.\scripts\update-and-push.ps1 -Push
```

这条流程不会运行年度报告脚本，也不会修改 `annual-report/index.html`

后续 agent 按下面步骤确认

1. 先确认仓库和当前状态

```powershell
Set-Location E:\wanjv\狗求杯接龙统计
git status --short --branch
git remote -v
```

如果发现与本次更新无关的修改，不要顺手提交，也不要使用 `git add -A` 或 `git add .`

2. 更新狗求杯数据、重建首页、本地提交并推送

```powershell
.\scripts\update-and-push.ps1 -Push
```

这个命令会调用旁边的 `E:\wanjv\微信小玩具合集\NewJielong.py`，并且故意不传群名，因此只会读取该脚本默认的狗求杯群

它会依次完成

- 读取最新微信接龙数据
- 再次校验群名必须是“狗球求求球杯”
- 更新 `data/dashboard-data.json`
- 重新生成公开首页 `index.html`
- 只暂存和提交这两个公开文件
- 推送到 `origin/main`

3. 检查本地结果

```powershell
git status --short --branch
git log -1 --oneline
```

正常情况下工作区干净，并显示本地分支已经与 `origin/main` 同步

4. 检查 GitHub Pages

等待 1 到 5 分钟后打开

<https://twoearcat.github.io/gouqiu/>

如果仍看到旧数据，先用强制刷新或无痕窗口排除浏览器缓存，再检查 GitHub 仓库的 Pages 部署状态

## 常用参数

指定 `wechat-cli` 路径

```powershell
.\scripts\update-and-push.ps1 -CliPath E:\wanjv\wechat-cli -Push
```

指定统计日期

```powershell
.\scripts\update-and-push.ps1 -Start 2026-01-01 -End 2026-12-31 -Push
```

只更新和本地提交，不推送

```powershell
.\scripts\update-and-push.ps1
```

也可以导入已经生成的 dashboard bundle

```powershell
$bundle = Join-Path $env:TEMP "gouqiu-bundle.json"
.\scripts\update-and-push.ps1 -Bundle $bundle -Push
```

原始 bundle 应放在系统临时目录或仓库外。即使仓库已经忽略常见 bundle 文件名，也不要为了省事把原始微信导出放进仓库

## 隐私与提交边界

可以提交的内容只有

- `index.html`
- `data/dashboard-data.json`
- `annual-report/index.html`，仅在年度报告内容确实需要更新时修改
- `scripts/`、`tests/`、`src/`、`site.config.json`、`README.md` 等站点代码和说明

公开页面本身会展示接龙统计和页面所需的成员显示名，这是该站点的公开数据范围

以下内容不得提交

- 原始微信群聊记录、联系人、成员 ID、原始消息和未经处理的提取结果
- `dashboard bundle`、原始 JSON、CSV、Excel、压缩包和临时导出
- `candidate_results.json`、`confirmed_rules.json`、`export_audit.json` 和年度报告中间文件
- `数据核对清单.md`、`奖项候选核对清单.md`、`群年度报告.html`、年度长图和 `cards/`
- `NewJielong.py` 及 `E:\wanjv\微信小玩具合集` 里的私人工具文件
- `wechat-cli` 账号、数据库、缓存、登录态、Cookie 和浏览器配置
- `.env`、密钥、证书、令牌、密码、日志和本地私有配置
- `.tmp/`、`private/`、`local/`、`exports/`、`accounts/`、`profiles/`、`.vendor/` 等目录

`.gitignore` 已经覆盖这些常见路径和文件类型，但它只是兜底，不是授权。不要使用 `git add -f` 强行加入被忽略文件

提交前至少确认一次暂存文件

```powershell
git diff --cached --name-only
```

数据更新提交通常应该只出现

```text
data/dashboard-data.json
index.html
```

## 本地预览

```powershell
python -m http.server 8000
```

打开 <http://127.0.0.1:8000/>

## 单独重建首页

```powershell
python .\scripts\build_site.py
```

构建脚本会拒绝其他群聊数据，并检查公开首页中是否残留顶部数据看板、复制、导出或返回选群入口

## 测试

```powershell
python -m unittest discover -s tests -v
```

测试会检查公开管理入口是否被移除、年度报告是否继续使用 `iframe`，以及隐私文件是否确实被 Git 忽略
