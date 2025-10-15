# ⚡ Quick Start Guide

## 🎯 Simple 3-Step Setup

### Step 1: Create Empty Database File
Choose **one** of these methods:

**Option A - Double-click batch file:**
```
📁 Double-click: create_database.bat
```

**Option B - PowerShell (if you have Access):**
```powershell
powershell create_empty_accdb.ps1
```

**Option C - Manual (if you have Microsoft Access):**
1. Open Microsoft Access
2. Create → Blank Database
3. Save as: `C:\email_monitor\email_monitor.accdb`
4. Close Access

### Step 2: Setup Database Tables
```bash
python setup_database.py
```

### Step 3: Run Application
```bash
python app.py
```

## 🌐 Access Dashboard
- **URL**: http://localhost:5000
- **Login**: admin / admin123

## ❓ Troubleshooting

**Database file creation fails?**
- Run Command Prompt as Administrator
- Try different path in config.py: `%USERPROFILE%\Documents\`

**"Driver not found" error?**  
- Install: [Microsoft Access Database Engine](https://www.microsoft.com/en-us/download/details.aspx?id=54920)

**Still not working?**
- See detailed guide: `CREATE_ACCDB_MANUAL.md`
- Check: `SETUP_GUIDE.md`

## 🎉 That's it!
Your Flask Email Monitor with MS Access database is ready! 📊