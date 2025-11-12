# Create project structure
Write-Host "Creating Advanced Fraud Detection Project Structure..." -ForegroundColor Green

# Create directories
$directories = @(
    "data",
    "models", 
    "utils",
    "reports",
    "notebooks"
)

foreach ($dir in $directories) {
    if (!(Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force
        Write-Host "Created directory: $dir" -ForegroundColor Yellow
    }
}

# Create __init__.py files
$initFiles = @(
    "data/__init__.py",
    "models/__init__.py", 
    "utils/__init__.py",
    "reports/__init__.py",
    "notebooks/__init__.py"
)

foreach ($file in $initFiles) {
    if (!(Test-Path $file)) {
        New-Item -ItemType File -Path $file -Force
        Write-Host "Created file: $file" -ForegroundColor Blue
    }
}

Write-Host "Project structure created successfully!" -ForegroundColor Green
Write-Host "
Next steps:" -ForegroundColor Cyan
Write-Host "1. Place your bank_transactions.csv file in the 'data' folder" -ForegroundColor White
Write-Host "2. Run: streamlit run app_enhanced_dashboard.py" -ForegroundColor White
Write-Host "3. Or run: .\run_advanced_dashboard.ps1" -ForegroundColor White
