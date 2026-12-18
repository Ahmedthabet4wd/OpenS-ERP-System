# Windows Installer — ERPNext Arabic Edition

## المطور

**taha deab**

## محتويات هذا المجلد

| الملف / المجلد | الوظيفة |
|----------------|---------|
| `ERPNext_Arabic_Edition_Setup.exe` | المثبّت الجاهز — ثبّتّه على Windows مباشرة |
| `erpnext_arabic.nsi` | سكربت NSIS المصدر — لبناء EXE جديد |
| `docker/` | ملفات Docker (Dockerfile + compose.yml) تبني وتشغّل النسخة العربية |
| `scripts/install.ps1` | سكربت PowerShell للتثبيت التلقائي (WSL2 + Docker + تشغيل) |
| `scripts/start.bat` | تشغيل النظام |
| `scripts/stop.bat` | إيقاف النظام |
| `README_INSTALL_AR.md` | دليل التثبيت بالعربية |

## بناء المثبّت من المصدر

على نظام Windows بعد تثبيت [NSIS](https://nsis.sourceforge.io/Download):

```
makensis.exe erpnext_arabic.nsi
```

الناتج: `ERPNext_Arabic_Edition_Setup.exe`

## التثبيت

انظر `README_INSTALL_AR.md` للدليل الكامل بالعربية.
