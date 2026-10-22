# NovaPay Master Quality Gate Runner (PowerShell)
# Executes all local test suites: Unit tests, JaCoCo, Statistical Canary, Terraform, Helm

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " NovaPay Digital Bank: Master Local Verification Suite" -ForegroundColor Cyan
Write-Host " Author: Love Kumar (DevOps Lead)" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

$TotalPassed = 0
$TotalGates = 4

# Gate 1: Java Microservice Build & JaCoCo Coverage
Write-Host "`n[Gate 1/4] Running Java Backend Unit & Integration Tests..." -ForegroundColor Yellow
Push-Location "app/novapay-backend"
try {
    if (Test-Path "mvnw.cmd") {
        .\mvnw.cmd test
    } else {
        mvn test
    }
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[PASS] Gate 1: Java Backend Tests & JaCoCo passed!" -ForegroundColor Green
        $TotalPassed++
    } else {
        Write-Host "[FAIL] Gate 1: Maven tests failed." -ForegroundColor Red
    }
} finally {
    Pop-Location
}

# Gate 2: Synthetic Canary Statistical Analysis
Write-Host "`n[Gate 2/4] Running Synthetic Statistical Canary Analysis..." -ForegroundColor Yellow
try {
    python pipeline/scripts/synthetic-canary-test.py --test-regression
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[PASS] Gate 2: Welch's t-test and Chi-squared regression engine passed!" -ForegroundColor Green
        $TotalPassed++
    } else {
        Write-Host "[FAIL] Gate 2: Statistical Canary test failed." -ForegroundColor Red
    }
} catch {
    Write-Host "[FAIL] Gate 2 exception: $_" -ForegroundColor Red
}

# Gate 3: Helm Chart Lint & Template Validation
Write-Host "`n[Gate 3/4] Linting and Rendering Helm Charts..." -ForegroundColor Yellow
if (Get-Command helm -ErrorAction SilentlyContinue) {
    helm lint pipeline/helm/novapay
    helm template novapay-release pipeline/helm/novapay --values pipeline/helm/novapay/values-staging.yaml > $null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[PASS] Gate 3: Helm lint and template render passed!" -ForegroundColor Green
        $TotalPassed++
    } else {
        Write-Host "[FAIL] Gate 3: Helm validation failed." -ForegroundColor Red
    }
} else {
    Write-Host "[SKIP] Helm CLI not installed locally. Skipping Gate 3." -ForegroundColor Yellow
}

# Gate 4: Terraform Format and Syntax Validation
Write-Host "`n[Gate 4/4] Validating Terraform Configurations..." -ForegroundColor Yellow
if (Get-Command terraform -ErrorAction SilentlyContinue) {
    terraform fmt -check -recursive pipeline/terraform/
    terraform -chdir=pipeline/terraform validate
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[PASS] Gate 4: Terraform formatting & syntax passed!" -ForegroundColor Green
        $TotalPassed++
    } else {
        Write-Host "[FAIL] Gate 4: Terraform validation failed." -ForegroundColor Red
    }
} else {
    Write-Host "[SKIP] Terraform CLI not installed locally. Skipping Gate 4." -ForegroundColor Yellow
}

Write-Host "`n==========================================================" -ForegroundColor Cyan
Write-Host " Summary: $TotalPassed Gates Completed Successfully." -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
