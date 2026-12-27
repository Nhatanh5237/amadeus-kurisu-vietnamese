<#
.SYNOPSIS
    Đồng bộ bản cập nhật mới nhất từ repo gốc (upstream/main) vào nhánh độ của bạn.

.DESCRIPTION
    1. Fetch lịch sử mới nhất từ remote `upstream`.
    2. Cập nhật nhánh `main` sạch theo đúng `upstream/main` (fast-forward only).
    3. Gộp (`merge`, mặc định) hoặc xếp lại (`-Rebase`) thay đổi mới vào nhánh độ (`my-custom`).

.EXAMPLE
    .\sync-upstream.ps1
    .\sync-upstream.ps1 -DryRun
    .\sync-upstream.ps1 -Rebase
#>
[CmdletBinding()]
param(
    [switch]$Rebase,
    [switch]$DryRun,
    [string]$CustomBranch = ""
)

$ErrorActionPreference = "Stop"

Push-Location $PSScriptRoot
try {
    # Kiểm tra remote upstream
    $upstreamUrl = (& git remote get-url upstream 2>$null)
    if ($LASTEXITCODE -ne 0 -or -not $upstreamUrl) {
        Write-Host "[LỖI] Chưa có remote 'upstream'." -ForegroundColor Red
        Write-Host "Chạy lệnh sau để gắn repo gốc:" -ForegroundColor Yellow
        Write-Host "  git remote add upstream https://github.com/quochoangngo911-dev/amadeus-kurisu-antigravity.git"
        exit 1
    }

    $currentBranch = (& git rev-parse --abbrev-ref HEAD).Trim()
    if (-not $CustomBranch) {
        if ($currentBranch -and $currentBranch -ne "main" -and $currentBranch -ne "HEAD") {
            $CustomBranch = $currentBranch
        } else {
            $CustomBranch = "my-custom"
        }
    }

    # Kiểm tra working tree sạch trước khi merge/rebase
    if (-not $DryRun) {
        $dirty = & git status --porcelain
        if ($dirty) {
            Write-Host "[DỪNG] Bạn đang có thay đổi chưa commit:" -ForegroundColor Yellow
            $dirty | ForEach-Object { Write-Host "  $_" }
            Write-Host "Hãy 'git add . ; git commit -m ...' hoặc 'git stash' trước rồi chạy lại script." -ForegroundColor Yellow
            exit 1
        }
    }

    Write-Host "==> Đang kiểm tra cập nhật từ upstream ($upstreamUrl)..." -ForegroundColor Cyan
    & git fetch upstream
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    $incoming = & git log --oneline main..upstream/main
    if (-not $incoming) {
        Write-Host "[OK] Nhánh 'main' đã khớp bản mới nhất trên upstream/main." -ForegroundColor Green
    } else {
        Write-Host "==> Các commit mới từ repo gốc:" -ForegroundColor Cyan
        $incoming | ForEach-Object { Write-Host "  $_" }
    }

    if ($DryRun) {
        Write-Host "[DRY-RUN] Không thay đổi nhánh nào." -ForegroundColor DarkGray
        exit 0
    }

    # Cập nhật nhánh main sạch
    if ($incoming) {
        Write-Host "==> Đang cập nhật nhánh 'main' (fast-forward)..." -ForegroundColor Cyan
        & git checkout main
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        & git merge --ff-only upstream/main
        if ($LASTEXITCODE -ne 0) {
            Write-Host "[LỖI] Nhánh 'main' có commit lệch khỏi upstream/main. Hãy giữ 'main' sạch để fast-forward." -ForegroundColor Red
            exit $LASTEXITCODE
        }
    }

    # Quay lại nhánh độ và gộp cập nhật từ main
    & git checkout $CustomBranch
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    $behindCustom = & git log --oneline "$CustomBranch..main"
    if (-not $behindCustom) {
        Write-Host "[OK] Nhánh '$CustomBranch' đã có đầy đủ mọi cập nhật mới nhất từ repo gốc!" -ForegroundColor Green
        exit 0
    }

    if ($Rebase) {
        Write-Host "==> Đang rebase nhánh '$CustomBranch' lên trên 'main' mới nhất..." -ForegroundColor Cyan
        & git rebase main
        if ($LASTEXITCODE -ne 0) {
            Write-Host ""
            Write-Host "[CONFLICT] Có xung đột khi rebase. Cách xử lý:" -ForegroundColor Yellow
            Write-Host "  1. Xem file xung đột:  git status"
            Write-Host "  2. Sửa conflict, rồi:  git add . ; git rebase --continue"
            Write-Host "  3. Hoặc hủy rebase:    git rebase --abort"
            exit 1
        }
    } else {
        Write-Host "==> Đang merge nhánh 'main' mới nhất vào '$CustomBranch'..." -ForegroundColor Cyan
        & git merge main --no-edit
        if ($LASTEXITCODE -ne 0) {
            Write-Host ""
            Write-Host "[CONFLICT] Có xung đột khi merge. Cách xử lý:" -ForegroundColor Yellow
            Write-Host "  1. Xem file xung đột:  git status"
            Write-Host "  2. Sửa conflict, rồi:  git add . ; git commit"
            Write-Host "  3. Hoặc hủy merge:     git merge --abort"
            exit 1
        }
    }

    Write-Host ""
    Write-Host "[THÀNH CÔNG] Đã đồng bộ bản gốc mới nhất vào nhánh '$CustomBranch'!" -ForegroundColor Green
    Write-Host "Bước tiếp theo (nếu muốn áp dụng vào Antigravity): chạy '.\install.ps1' hoặc cập nhật plugin." -ForegroundColor Cyan
}
finally {
    Pop-Location
}
