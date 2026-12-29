[CmdletBinding()]
param(
    [string]$Bundle,
    [string]$Extractor,
    [string]$Start,
    [string]$End,
    [int]$FullSize,
    [string]$CliPath,
    [string]$Message = "data: update dog cup relay stats",
    [switch]$Push
)

$ErrorActionPreference = "Stop"
$root = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$updater = Join-Path $PSScriptRoot "update_data.py"

$branch = (& git -C $root branch --show-current).Trim()
if ($LASTEXITCODE -ne 0 -or $branch -ne "main") {
    throw "更新脚本只能在 main 分支运行，当前分支: $branch"
}

$stagedBefore = & git -C $root diff --cached --name-only
if ($LASTEXITCODE -ne 0) {
    throw "无法检查暂存区状态"
}
if ($stagedBefore) {
    throw "暂存区已有文件，请先处理这些文件，避免混入数据更新提交"
}

$arguments = @($updater)
if ($Bundle) { $arguments += @("--bundle", $Bundle) }
if ($Extractor) { $arguments += @("--extractor", $Extractor) }
if ($Start) { $arguments += @("--start", $Start) }
if ($End) { $arguments += @("--end", $End) }
if ($PSBoundParameters.ContainsKey("FullSize")) {
    $arguments += @("--full-size", [string]$FullSize)
}
if ($CliPath) { $arguments += @("--cli-path", $CliPath) }

$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONUTF8 = "1"
& python @arguments
if ($LASTEXITCODE -ne 0) {
    throw "数据更新失败"
}

& git -C $root diff --quiet -- data/dashboard-data.json index.html
if ($LASTEXITCODE -eq 0) {
    Write-Host "狗求杯接龙数据没有变化"
    if ($Push) {
        & git -C $root push
        if ($LASTEXITCODE -ne 0) {
            throw "推送到远程仓库失败"
        }
        Write-Host "已推送当前分支中尚未发布的提交"
    }
    exit 0
}

& git -C $root add -- data/dashboard-data.json index.html
if ($LASTEXITCODE -ne 0) {
    throw "暂存更新文件失败"
}

& git -C $root commit -m $Message -- data/dashboard-data.json index.html
if ($LASTEXITCODE -ne 0) {
    throw "创建本地提交失败"
}

if ($Push) {
    & git -C $root push
    if ($LASTEXITCODE -ne 0) {
        throw "推送到远程仓库失败"
    }
}
