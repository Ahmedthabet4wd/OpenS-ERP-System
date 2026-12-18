##############################################################################
# install.ps1 — سكربت تثبيت ERPNext Arabic Edition على Windows
# يقوم بتثبيت WSL2 و Docker Desktop تلقائياً، ثم بناء وتشغيل النظام.
# المطور: taha deab
# ملاحظة: يشغّل من PowerShell كمسؤول (Run as Administrator)
##############################################################################

$ErrorActionPreference = "Stop"
$installDir = Join-Path $env:ProgramFiles "ERPNextArabic"
$dockerDir = Join-Path $installDir "docker"
$siteUrl = "http://localhost:8080"

function Write-Step($msg) {
    Write-Host "`n==> $msg" -ForegroundColor Cyan
}

function Test-Administrator {
    $currentPrincipal = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
    if (-not $currentPrincipal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        Write-Host "ERROR: هذا السكربت يتطلب صلاحيات المسؤول." -ForegroundColor Red
        Write-Host "اضغط كليك يمين على PowerShell واختر: Run as Administrator" -ForegroundColor Red
        exit 1
    }
}

function Install-WSL2 {
    Write-Step "التحقق من WSL2..."
    if (Get-Command wsl -ErrorAction SilentlyContinue) {
        $wslStatus = (wsl --status 2>&1) -join " "
        if ($LASTEXITCODE -ne 0 -or $wslStatus -match "is not installed") {
            Write-Step "تثبيت WSL2..."
            wsl --install --no-launch
            wsl --update
        } else {
            Write-Host "WSL2 مثبت بالفعل." -ForegroundColor Green
        }
    } else {
        Write-Step "تثبيت WSL2..."
        wsl --install --no-launch
        wsl --update
    }
}

function Install-DockerDesktop {
    Write-Step "التحقق من Docker Desktop..."
    if (Test-Path "C:\Program Files\Docker\Docker Desktop.exe") {
        Write-Host "Docker Desktop مثبت بالفعل." -ForegroundColor Green
        return
    }
    Write-Step "تنزيل Docker Desktop..."
    $installer = "$env:TEMP\DockerDesktopInstaller.exe"
    $url = "https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe"
    Invoke-WebRequest -Uri $url -OutFile $installer
    Write-Step "تثبيت Docker Desktop (قد يطلب إعادة تشغيل الجهاز)..."
    Start-Process -FilePath $installer -ArgumentList "install", "--quiet", "--accept-license" -Wait
    Remove-Item $installer -Force
}

function Start-Docker {
    Write-Step "تشغيل Docker Desktop..."
    Start-Process "C:\Program Files\Docker\Docker Desktop.exe" -ErrorAction SilentlyContinue
    $retries = 0
    do {
        Start-Sleep -Seconds 10
        $running = (docker info 2>&1) -match "Server Version"
        $retries++
        if ($retries -gt 30) {
            Write-Host "تنبيه: لم يصبح Docker جاهزاً بعد 5 دقائق. قد تحتاج لإعادة تشغيل الجهاز وفتح هذا السكربت مرة أخرى." -ForegroundColor Yellow
            break
        }
    } while (-not $running)
    Write-Host "Docker جاهز." -ForegroundColor Green
}

function Build-Image {
    Set-Location $dockerDir
    Write-Step "بناء صورة ERPNext Arabic Edition (قد يستغرق من 30 إلى 90 دقيقة حسب سرعة الإنترنت والجهاز)..."
    docker build -t erpnext-arabic:latest .
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: فشل بناء الصورة. تأكد من اتصال الإنترنت ومن أن Docker يعمل." -ForegroundColor Red
        exit 1
    }
}

function Start-Services {
    Write-Step "تشغيل خدمات ERPNext Arabic Edition..."
    Set-Location $dockerDir
    docker compose up -d
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: فشل تشغيل الخدمات." -ForegroundColor Red
        exit 1
    }
    Write-Step "انتظار تهيئة الموقع (قد يستغرق حتى 5 دقائق)..."
    $ready = $false
    for ($i = 0; $i -lt 60; $i++) {
        Start-Sleep -Seconds 10
        try {
            $response = Invoke-WebRequest -Uri $siteUrl -UseBasicParsing -TimeoutSec 5
            if ($response.StatusCode -eq 200) { $ready = $true; break }
        } catch {}
        Write-Host "  ...الانتظار ($(($i+1)*10) ثانية)"
    }
    if ($ready) {
        Write-Host "`nتم! النظام جاهز." -ForegroundColor Green
        Write-Host "افتح المتصفح على: $siteUrl" -ForegroundColor Green
        Write-Host "المستخدم: Administrator   كلمة المرور: admin" -ForegroundColor Green
        Write-Host "`nلإيقاف النظام لاحقاً: افتح '$installDir\stop.bat'" -ForegroundColor Yellow
    } else {
        Write-Host "`nتنبيه: الخدمات تعمل لكن الموقع ما زال يُهيَّأ. افتح $siteUrl بعد بضع دقائق." -ForegroundColor Yellow
    }
}

function Create-Shortcuts {
    Write-Step "إنشاء اختصارات سطح المكتب..."
    $desktop = [Environment]::GetFolderPath("Desktop")
    $shell = New-Object -ComObject WScript.Shell
    $shortcut = $shell.CreateShortcut("$desktop\ERPNext Arabic Edition.lnk")
    $shortcut.TargetPath = "cmd.exe"
    $shortcut.Arguments = "/c start $siteUrl"
    $shortcut.Description = "ERPNext Arabic Edition - النسخة العربية"
    $shortcut.WorkingDirectory = $installDir
    $shortcut.IconLocation = "C:\Windows\System32\imageres.dll,14"
    $shortcut.Save()
    Write-Host "تم إنشاء اختصار سطح المكتب." -ForegroundColor Green
}

function Main {
    Write-Host "============================================" -ForegroundColor Magenta
    Write-Host "  مثبّت ERPNext Arabic Edition - v1.0" -ForegroundColor Magenta
    Write-Host "  المطور: taha deab" -ForegroundColor Magenta
    Write-Host "============================================" -ForegroundColor Magenta

    Test-Administrator
    Install-WSL2
    Install-DockerDesktop

    Write-Step "إذا طُلب منك إعادة تشغيل الجهاز، أعد التشغيل ثم شغّل هذا السكربت مرة أخرى." -ForegroundColor Yellow
    Start-Sleep -Seconds 3

    Start-Docker
    Build-Image
    Start-Services
    Create-Shortcuts

    Write-Host "`n============================================" -ForegroundColor Green
    Write-Host "  اكتمل التثبيت بنجاح!" -ForegroundColor Green
    Write-Host "  الواجهة: $siteUrl" -ForegroundColor Green
    Write-Host "  المستخدم: Administrator" -ForegroundColor Green
    Write-Host "  كلمة المرور: admin" -ForegroundColor Green
    Write-Host "============================================" -ForegroundColor Green
}

Main
