;============================================================================
; NSIS Installer Script — ERPNext Arabic Edition
; ينتج ملف تثبيت EXE واحد يحتوي على ملفات Docker وسكربت التثبيت
; المطور: taha deab
; طريقة البناء (من ويندوز بعد تثبيت NSIS):
;   makensis.exe erpnext_arabic.nsi
;============================================================================

!include "MUI2.nsh"

; معلومات المثبّت
!define PRODUCT_NAME "ERPNext Arabic Edition"
!define PRODUCT_VERSION "1.0.0"
!define PRODUCT_PUBLISHER "taha deab"
!define PRODUCT_DIR "$PROGRAMFILES64\ERPNextArabic"

Name "${PRODUCT_NAME}"
OutFile "ERPNext_Arabic_Edition_Setup.exe"
InstallDir "${PRODUCT_DIR}"
RequestExecutionLevel admin

; واجهة المثبّت
!define MUI_ABORTWARNING
!define MUI_ICON "${NSISDIR}\Contrib\Graphics\Icons\orange-install.ico"
!define MUI_UNICON "${NSISDIR}\Contrib\Graphics\Icons\orange-uninstall.ico"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Arabic"

Section "ERPNext Arabic Edition" SecMain
    SetOutPath "$INSTDIR"

    ; ملفات Docker (مجلد docker)
    SetOutPath "$INSTDIR\docker"
    File /r ".\docker\*.*"

    ; سكربتات التثبيت والتشغيل
    SetOutPath "$INSTDIR"
    File ".\scripts\install.ps1"
    File ".\scripts\start.bat"
    File ".\scripts\stop.bat"
    File ".\README_INSTALL_AR.md"

    ; اختصارات
    CreateShortCut "$SMPROGRAMS\ERPNext Arabic Edition.lnk" "$INSTDIR\scripts\start.bat"
    CreateShortCut "$DESKTOP\ERPNext Arabic Edition.lnk" "$INSTDIR\scripts\start.bat"
SectionEnd

Section "Post" SecPost
    WriteUninstaller "$INSTDIR\uninstall.exe"
    ; تشغيل سكربت التثبيت التلقائي (WSL2 + Docker + بناء الصورة + التشغيل)
    DetailPrint "جاري تشغيل سكربت التثبيت التلقائي..."
    nsExec::ExecToLog 'powershell -ExecutionPolicy Bypass -File "$INSTDIR\scripts\install.ps1"'
SectionEnd

Section "Uninstall"
    ; إيقاف الخدمات قبل الإزالة
    nsExec::ExecToLog 'cmd /c "$INSTDIR\scripts\stop.bat"'

    ; حذف اختصارات
    Delete "$SMPROGRAMS\ERPNext Arabic Edition.lnk"
    Delete "$DESKTOP\ERPNext Arabic Edition.lnk"

    ; سؤال المستخدم: هل تريد حذف بيانات النظام (قواعد البيانات)؟
    MessageBox MB_YESNO "هل تريد حذف بيانات ERPNext (قواعد البيانات والمواقع)؟$\n$\nاضغط نعم لحذف كل شيء، أو لا لإبقاء البيانات." IDYES deleteData
    Goto keepData

    deleteData:
    DetailPrint "حذف بيانات النظام..."
    nsExec::ExecToLog 'docker volume rm erpnext-arabic-docker_db-data'
    nsExec::ExecToLog 'docker volume rm erpnext-arabic-docker_sites'
    nsExec::ExecToLog 'docker volume rm erpnext-arabic-docker_logs'
    nsExec::ExecToLog 'docker volume rm erpnext-arabic-docker_redis-queue-data'

    keepData:
    ; حذف صورة Docker
    DetailPrint "إزالة صورة ERPNext Arabic..."
    nsExec::ExecToLog 'docker rmi erpnext-arabic:latest'

    ; حذف الملفات
    RMDir /r "$INSTDIR"
SectionEnd
