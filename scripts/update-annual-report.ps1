[CmdletBinding()]
param(
    [string]$SourceRoot = "E:\wanjv\exports\2026狗球年度报告",
    [switch]$ExportImages,
    [switch]$Push
)

$ErrorActionPreference = "Stop"
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$source = (Resolve-Path -LiteralPath $SourceRoot).Path

$branch = (& git -C $root branch --show-current).Trim()
if ($LASTEXITCODE -ne 0 -or $branch -ne "main") {
    throw "年度报告更新只能在公开仓库的 main 分支运行，当前分支: $branch"
}

$stagedBefore = & git -C $root diff --cached --name-only
if ($LASTEXITCODE -ne 0) {
    throw "无法检查公开仓库暂存区状态"
}
if ($stagedBefore) {
    throw "公开仓库暂存区已有文件，请先处理，避免混入年度报告更新"
}

$required = @(
    "scripts\build_audit.py",
    "scripts\build_candidates.py",
    "scripts\check_source_consistency.py",
    "scripts\build_report.py"
)
foreach ($relative in $required) {
    $path = Join-Path $source $relative
    if (-not (Test-Path -LiteralPath $path)) {
        throw "年度报告源目录缺少必要文件: $path"
    }
}

$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"

Push-Location $source
try {
    foreach ($script in @(
        "scripts\build_audit.py",
        "scripts\build_candidates.py",
        "scripts\check_source_consistency.py",
        "scripts\build_report.py"
    )) {
        Write-Host "运行年度报告流程: $script"
        & python $script
        if ($LASTEXITCODE -ne 0) {
            throw "年度报告流程失败: $script"
        }
    }

    Copy-Item -LiteralPath "群年度报告.html" -Destination "index.html" -Force

    if ($ExportImages) {
        Write-Host "运行年度报告流程: scripts\export_images.py"
        & python "scripts\export_images.py"
        if ($LASTEXITCODE -ne 0) {
            throw "年度报告分卡和长图导出失败"
        }
    }
}
finally {
    Pop-Location
}

$sourceReport = Join-Path $source "index.html"
$publicReport = Join-Path $root "annual-report\index.html"
Copy-Item -LiteralPath $sourceReport -Destination $publicReport -Force

$sourceHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $sourceReport).Hash
$publicHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $publicReport).Hash
if ($sourceHash -ne $publicHash) {
    throw "年度报告同步后哈希不一致"
}

& python -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) {
    throw "公开站点测试失败，未创建年度报告提交"
}

& git -C $root diff --quiet -- annual-report/index.html
if ($LASTEXITCODE -eq 0) {
    Write-Host "年度报告内容没有变化"
}
else {
    & git -C $root add -- annual-report/index.html
    if ($LASTEXITCODE -ne 0) {
        throw "暂存年度报告失败"
    }
    & git -C $root commit -m "data: refresh 2026 annual report"
    if ($LASTEXITCODE -ne 0) {
        throw "创建年度报告提交失败"
    }
}

$updateArgs = @{}
if ($Push) {
    $updateArgs.Push = $true
}
& (Join-Path $PSScriptRoot "update-and-push.ps1") @updateArgs
if ($LASTEXITCODE -ne 0) {
    throw "年度报告已更新，但接龙统计更新或推送失败"
}
