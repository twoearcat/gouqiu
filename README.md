# 狗求杯接龙统计

这个仓库只发布 **狗球求求球杯** 的群接龙统计

远程仓库：<https://github.com/twoearcat/gouqiu>

## 页面结构

- 首页 `index.html`：狗求杯接龙统计，不含复制、导出、返回选群等管理入口
- 右下角入口：点击后在同一页面全屏打开年度报告
- `annual-report/index.html`：年度报告通过独立 `iframe` 加载，CSS 和脚本不会互相污染
- `data/dashboard-data.json`：当前公开统计数据的唯一数据源

## 更新数据

默认会调用旁边的 `E:\wanjv\微信小玩具合集\NewJielong.py`，并且不传群名，因此只会处理该脚本默认的狗求杯群

```powershell
.\scripts\update-and-push.ps1
```

更新并明确要求推送

```powershell
.\scripts\update-and-push.ps1 -Push
```

指定日期或 `wechat-cli` 路径

```powershell
.\scripts\update-and-push.ps1 -Start 2026-01-01 -End 2026-12-31 -CliPath E:\wanjv\wechat-cli -Push
```

也可以先准备好 `dashboard bundle` JSON，再导入更新

```powershell
.\scripts\update-and-push.ps1 -Bundle .\bundle.json -Push
```

脚本只会暂存并提交 `data/dashboard-data.json` 和 `index.html`。不加 `-Push` 时只留在本地，不会自动推送

## 本地预览

```powershell
python -m http.server 8000
```

然后打开 <http://127.0.0.1:8000/>

## 重新生成首页

```powershell
python .\scripts\build_site.py
```

构建脚本会拒绝其他群聊数据，并检查公开首页中是否残留顶部数据看板、复制、导出或返回选群入口

## 测试

```powershell
python -m unittest discover -s tests
```
