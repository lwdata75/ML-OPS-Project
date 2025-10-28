# 🚀 GitHub Setup Guide

This guide will help you upload your Plant Classification MLOps project to GitHub with proper version control.

## 📋 Prerequisites

- Git installed on your system
- GitHub account created
- Project verification and cleanup completed

## 🎯 Step-by-Step Instructions

### Step 1: Initialize Git Repository (if not already done)

```powershell
cd "c:\Users\leowe\OneDrive\Bureau\Albert School\BOOTCAMP MSC2\ML OPS\ML Project"

# Initialize Git repository
git init

# Verify .gitignore exists
if (Test-Path .gitignore) {
    Write-Host "✅ .gitignore exists" -ForegroundColor Green
} else {
    Write-Host "❌ .gitignore missing - create it first!" -ForegroundColor Red
}
```

### Step 2: Create GitHub Repository

1. **Go to GitHub**: https://github.com
2. **Click** the `+` icon in the top-right corner
3. **Select** "New repository"
4. **Fill in details**:
   - **Repository name**: `plant-classification-mlops`
   - **Description**: "End-to-end MLOps pipeline for plant classification with FastAI, FastAPI, MLflow, and Kubernetes"
   - **Visibility**: Public or Private (your choice)
   - **DO NOT** initialize with README (we already have one)
   - **DO NOT** add .gitignore or license (we have them)
5. **Click** "Create repository"

### Step 3: Prepare Documentation

```powershell
# Replace the main README with the GitHub version
Move-Item README.md README_OLD.md -Force
Move-Item README_GITHUB.md README.md -Force
```

### Step 4: Stage All Files

```powershell
# Add all files to Git
git add .

# Check what will be committed
git status

# Verify large files are ignored
git status --ignored
```

### Step 5: Create Initial Commit

```powershell
# Configure Git (if not done already)
git config user.name "Your Name"
git config user.email "your.email@example.com"

# Create first commit
git commit -m "feat: initial commit - complete MLOps pipeline

- Data pipeline with preprocessing
- FastAI ResNet34 model training
- MLflow experiment tracking
- S3/MinIO storage integration
- FastAPI REST API
- Streamlit web interface
- Docker containerization
- Kubernetes deployment with HPA
- GitHub Actions CI/CD pipeline

Project includes:
- 759 processed images
- CPU-optimized Docker image
- Complete documentation
- Production-ready deployment"
```

### Step 6: Connect to GitHub Repository

```powershell
# Replace YOUR_USERNAME with your actual GitHub username
git remote add origin https://github.com/YOUR_USERNAME/plant-classification-mlops.git

# Verify remote is set
git remote -v
```

### Step 7: Push to GitHub

```powershell
# Push to main branch
git branch -M main
git push -u origin main
```

### Step 8: Verify Upload

1. **Open** your repository on GitHub
2. **Check** that all files are uploaded
3. **Verify** README displays correctly
4. **Confirm** large files (models, data) are not uploaded

## 🎨 Customize Your Repository

### Add Topics/Tags

1. Go to your repository on GitHub
2. Click "About" settings (gear icon)
3. Add topics:
   - `mlops`
   - `fastapi`
   - `fastai`
   - `kubernetes`
   - `docker`
   - `mlflow`
   - `computer-vision`
   - `deep-learning`
   - `pytorch`
   - `ci-cd`

### Create Repository Description

Add this description in the "About" section:
```
End-to-end MLOps pipeline for plant classification with FastAI, FastAPI, MLflow, and Kubernetes deployment
```

### Enable GitHub Pages (Optional)

If you want to host documentation:
1. Go to Settings → Pages
2. Select source: `main` branch, `/docs` folder
3. Save

## 🔧 Post-Upload Configuration

### Set Up GitHub Secrets (for CI/CD)

1. Go to **Settings** → **Secrets and variables** → **Actions**
2. Click **New repository secret**
3. Add secrets:
   - **GHCR_USERNAME**: Your GitHub username
   - **GHCR_TOKEN**: Personal Access Token with `write:packages` scope

To create a Personal Access Token:
1. Go to **Settings** → **Developer settings** → **Personal access tokens** → **Tokens (classic)**
2. Click **Generate new token**
3. Select scopes:
   - `write:packages`
   - `read:packages`
   - `delete:packages`
4. Click **Generate token**
5. Copy the token (you won't see it again!)

### Protect Main Branch

1. Go to **Settings** → **Branches**
2. Add rule for `main` branch
3. Enable:
   - Require pull request reviews before merging
   - Require status checks to pass before merging
   - Include administrators

### Set Up Self-Hosted Runner (for local K8s deployment)

1. Go to **Settings** → **Actions** → **Runners**
2. Click **New self-hosted runner**
3. Follow instructions for Windows:

```powershell
# Create runner directory
mkdir actions-runner ; cd actions-runner

# Download runner
Invoke-WebRequest -Uri https://github.com/actions/runner/releases/download/v2.311.0/actions-runner-win-x64-2.311.0.zip -OutFile actions-runner-win-x64-2.311.0.zip

# Extract
Add-Type -AssemblyName System.IO.Compression.FileSystem ; [System.IO.Compression.ZipFile]::ExtractToDirectory("$PWD/actions-runner-win-x64-2.311.0.zip", "$PWD")

# Configure (use the token from GitHub page)
./config.cmd --url https://github.com/YOUR_USERNAME/plant-classification-mlops --token YOUR_TOKEN

# Run as service
./run.cmd
```

## 📝 Create Additional Documentation

### Create Wiki Pages

1. Go to **Wiki** tab
2. Create pages:
   - **Home**: Overview and quick start
   - **Installation**: Detailed setup instructions
   - **API Reference**: Complete API documentation
   - **Deployment Guide**: Kubernetes deployment
   - **Troubleshooting**: Common issues and solutions

### Add Project Board

1. Go to **Projects** tab
2. Click **New project**
3. Choose template: "Automated kanban"
4. Add columns:
   - To Do
   - In Progress
   - Review
   - Done

## 🏷️ Create Releases

### Version 1.0.0 Release

```powershell
# Create and push a tag
git tag -a v1.0.0 -m "Release v1.0.0 - Initial production release

Features:
- Complete data pipeline
- FastAI ResNet34 model
- REST API with FastAPI
- Streamlit web interface
- Docker containerization
- Kubernetes deployment
- GitHub Actions CI/CD

Statistics:
- 759 processed images
- 43.42% validation accuracy
- 3.7GB Docker image
- 2-5 auto-scaling replicas"

git push origin v1.0.0
```

Then on GitHub:
1. Go to **Releases** → **Create a new release**
2. Choose tag: `v1.0.0`
3. Title: "v1.0.0 - Initial Production Release"
4. Add release notes (same as tag message)
5. Attach files (optional):
   - Trained model (if not too large)
   - Sample images
   - Documentation PDF
6. Click **Publish release**

## 🔍 Repository Quality Checks

### Add Badges to README

Already included in README_GITHUB.md:
- Python version
- FastAPI version
- Docker version
- Kubernetes version
- MLflow version

Additional badges to consider:
```markdown
[![Tests](https://github.com/YOUR_USERNAME/plant-classification-mlops/workflows/Tests/badge.svg)](https://github.com/YOUR_USERNAME/plant-classification-mlops/actions)
[![codecov](https://codecov.io/gh/YOUR_USERNAME/plant-classification-mlops/branch/main/graph/badge.svg)](https://codecov.io/gh/YOUR_USERNAME/plant-classification-mlops)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
```

### Add Issue Templates

Create `.github/ISSUE_TEMPLATE/`:

**Bug Report** (`.github/ISSUE_TEMPLATE/bug_report.md`):
```markdown
---
name: Bug report
about: Create a report to help us improve
title: '[BUG] '
labels: bug
assignees: ''
---

**Describe the bug**
A clear and concise description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:
1. Go to '...'
2. Run command '....'
3. See error

**Expected behavior**
What you expected to happen.

**Screenshots**
If applicable, add screenshots.

**Environment:**
 - OS: [e.g. Windows 11]
 - Python Version: [e.g. 3.9.7]
 - Docker Version: [e.g. 20.10.17]

**Additional context**
Any other context about the problem.
```

**Feature Request** (`.github/ISSUE_TEMPLATE/feature_request.md`):
```markdown
---
name: Feature request
about: Suggest an idea for this project
title: '[FEATURE] '
labels: enhancement
assignees: ''
---

**Is your feature request related to a problem?**
A clear description of the problem.

**Describe the solution you'd like**
What you want to happen.

**Describe alternatives you've considered**
Other solutions you've considered.

**Additional context**
Any other context or screenshots.
```

### Add Pull Request Template

Create `.github/pull_request_template.md`:
```markdown
## Description
Brief description of changes.

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added to complex code
- [ ] Documentation updated
- [ ] No new warnings
- [ ] Tests added/updated
- [ ] All tests pass
- [ ] No merge conflicts

## Testing
Describe testing done.

## Screenshots (if applicable)
Add screenshots.
```

## 📊 Analytics and Insights

### Enable Repository Insights

GitHub automatically tracks:
- Contributors
- Commits
- Code frequency
- Dependency graph
- Network graph

View at: `https://github.com/YOUR_USERNAME/plant-classification-mlops/pulse`

### Set Up Dependabot

Create `.github/dependabot.yml`:
```yaml
version: 2
updates:
  - package-ecosystem: "pip"
    directory: "/"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 10

  - package-ecosystem: "docker"
    directory: "/"
    schedule:
      interval: "weekly"

  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
```

## 🎉 Final Verification

Run this checklist:

```powershell
Write-Host "=== GitHub Repository Checklist ===" -ForegroundColor Cyan

$checks = @(
    @{Name="Repository created"; Check={git remote -v}},
    @{Name="Files pushed"; Check={git log}},
    @{Name="README displays"; Check={Test-Path README.md}},
    @{Name="LICENSE exists"; Check={Test-Path LICENSE}},
    @{Name="CONTRIBUTING.md exists"; Check={Test-Path CONTRIBUTING.md}},
    @{Name=".gitignore exists"; Check={Test-Path .gitignore}},
    @{Name="CI/CD workflow exists"; Check={Test-Path .github/workflows/ci-cd.yml}}
)

foreach ($check in $checks) {
    try {
        $result = & $check.Check 2>$null
        if ($LASTEXITCODE -eq 0 -or $result) {
            Write-Host "✅ $($check.Name)" -ForegroundColor Green
        } else {
            Write-Host "❌ $($check.Name)" -ForegroundColor Red
        }
    } catch {
        Write-Host "❌ $($check.Name)" -ForegroundColor Red
    }
}
```

## 📚 Next Steps

1. **Share your repository** with colleagues or on social media
2. **Star** similar projects for inspiration
3. **Watch** for updates and security alerts
4. **Contribute** to related open-source projects
5. **Document** your learnings in the Wiki

## 🆘 Troubleshooting

### Large Files Error

If you get an error about large files:
```powershell
# Find large files
git rev-list --objects --all | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' | Where-Object {$_ -match '^blob'} | Sort-Object {[int]($_ -split '\s+')[2]} -Descending | Select-Object -First 10

# Remove from Git history (if accidentally committed)
git filter-branch --force --index-filter "git rm --cached --ignore-unmatch path/to/large/file" --prune-empty --tag-name-filter cat -- --all

# Force push
git push origin --force --all
```

### Authentication Issues

Use Personal Access Token instead of password:
```powershell
# When prompted for password, use your PAT
git push origin main
Username: YOUR_USERNAME
Password: YOUR_PERSONAL_ACCESS_TOKEN
```

Or configure credential helper:
```powershell
git config --global credential.helper manager-core
```

## ✅ Success!

Your project is now on GitHub! 🎉

Repository URL: `https://github.com/YOUR_USERNAME/plant-classification-mlops`

**Remember to:**
- Keep repository updated
- Respond to issues and PRs
- Update documentation as needed
- Maintain good commit history
- Follow semantic versioning

---

**Need help?** Check the [GitHub Docs](https://docs.github.com/) or open an issue.
