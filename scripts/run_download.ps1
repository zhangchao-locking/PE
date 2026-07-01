# 下载 CAD-PE、READ、FUMPE 到 data/raw，支持 curl 断点续传。
# 逐行说明：遇到错误立即停止脚本，避免失败下载被误判为成功。
$ErrorActionPreference = "Stop"
# 逐行说明：保存可复用的 PowerShell 变量，用于路径、日志或流程控制。
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
# 逐行说明：切换到项目根目录，保证相对路径解析稳定。
Set-Location $Root

# 逐行说明：在启动下载任务前检查运行前置条件。
if (-not (Get-Command curl.exe -ErrorAction SilentlyContinue)) {
    # 逐行说明：输出阻塞性问题并带上下文终止脚本。
    Write-Error "curl.exe not found. Install curl or use Windows 10+ built-in curl."
# 逐行说明：结束当前 PowerShell 控制代码块。
}

# 逐行说明：保存可复用的 PowerShell 变量，用于路径、日志或流程控制。
$log = Join-Path $Root "data\download.log"
# 逐行说明：写入日志或数据前创建所需本地目录。
New-Item -ItemType Directory -Force -Path (Join-Path $Root "data") | Out-Null

# 逐行说明：向操作者输出进度或完成状态信息。
Write-Host "Project root: $Root"
# 逐行说明：向操作者输出进度或完成状态信息。
Write-Host "Log: $log"
# 逐行说明：向操作者输出进度或完成状态信息。
Write-Host "Tip: large READ zip (~5GB) + many CAD-PE files; expect hours on first run."
# 逐行说明：向操作者输出进度或完成状态信息。
Write-Host ""

# 逐行说明：调用项目下载脚本，下载指定的数据集分组。
python scripts/download_public_datasets.py --datasets read fumpe 2>&1 | Tee-Object -FilePath $log -Append
# 逐行说明：调用项目下载脚本，下载指定的数据集分组。
python scripts/download_public_datasets.py --datasets cad_pe --workers 6 2>&1 | Tee-Object -FilePath $log -Append

# 逐行说明：向操作者输出进度或完成状态信息。
Write-Host ""
# 逐行说明：向操作者输出进度或完成状态信息。
Write-Host "Finished. Manifest: data\manifests\public_pe_datasets_manifest.csv"
