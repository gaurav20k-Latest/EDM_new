# PowerShell script to create empty MS Access database
# Run this in PowerShell as Administrator

param(
    [string]$DatabasePath = "C:\email_monitor\email_monitor.accdb"
)

Write-Host "🗄️ Creating Empty MS Access Database" -ForegroundColor Green
Write-Host "=" * 45

# Create directory if it doesn't exist
$directory = Split-Path -Parent $DatabasePath
if (!(Test-Path $directory)) {
    Write-Host "📁 Creating directory: $directory" -ForegroundColor Yellow
    New-Item -ItemType Directory -Path $directory -Force | Out-Null
}

# Check if file already exists
if (Test-Path $DatabasePath) {
    $response = Read-Host "⚠️  Database file already exists. Overwrite? (y/N)"
    if ($response -ne "y" -and $response -ne "Y") {
        Write-Host "❌ Operation cancelled." -ForegroundColor Red
        exit
    }
    Remove-Item $DatabasePath -Force
}

try {
    Write-Host "🔧 Creating empty Access database..." -ForegroundColor Yellow
    
    # Create Access COM object
    $access = New-Object -ComObject Access.Application
    
    # Create new blank database
    $access.NewCurrentDatabase($DatabasePath)
    
    # Close Access
    $access.Quit()
    
    # Release COM object
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($access) | Out-Null
    
    # Verify file was created
    if (Test-Path $DatabasePath) {
        $fileSize = (Get-Item $DatabasePath).Length
        Write-Host "✅ Database created successfully!" -ForegroundColor Green
        Write-Host "📍 Location: $DatabasePath" -ForegroundColor Cyan
        Write-Host "💾 Size: $([math]::Round($fileSize/1KB, 1)) KB" -ForegroundColor Cyan
        
        Write-Host "`n🎯 Next steps:" -ForegroundColor Yellow
        Write-Host "1. Run: python setup_database.py" -ForegroundColor White
        Write-Host "2. Run: python app.py" -ForegroundColor White
        Write-Host "3. Open: http://localhost:5000" -ForegroundColor White
        Write-Host "4. Login: admin / admin123" -ForegroundColor White
    }
    else {
        Write-Host "❌ Database file was not created" -ForegroundColor Red
    }
}
catch {
    Write-Host "❌ Error creating database: $($_.Exception.Message)" -ForegroundColor Red
    
    if ($_.Exception.Message -like "*Access*" -or $_.Exception.Message -like "*COM*") {
        Write-Host "`n💡 Microsoft Access or Access Runtime required!" -ForegroundColor Yellow
        Write-Host "   Install Microsoft Access or Access Database Engine" -ForegroundColor White
        Write-Host "   Download: https://www.microsoft.com/en-us/download/details.aspx?id=54920" -ForegroundColor Cyan
    }
}

Write-Host "`nPress any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")