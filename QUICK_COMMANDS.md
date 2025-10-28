# Quick Reference Commands for GitHub Upload

## Prerequisites Check
```powershell
# Verify you're in the project directory
cd "c:\Users\leowe\OneDrive\Bureau\Albert School\BOOTCAMP MSC2\ML OPS\ML Project"

# Check if Git is installed
git --version
```

## Git Initialization (Run Once)
```powershell
# Initialize Git repository
git init

# Configure your identity
git config user.name "Your Name"
git config user.email "your.email@example.com"

# Verify configuration
git config --list
```

## Stage and Commit All Files
```powershell
# Stage all files
git add .

# Check what will be committed
git status

# View ignored files
git status --ignored

# Create initial commit
git commit -m "feat: initial commit - complete MLOps pipeline

- Data pipeline with preprocessing (759 images)
- FastAI ResNet34 model training
- MLflow experiment tracking
- S3/MinIO storage integration
- FastAPI REST API with health checks
- Streamlit web interface
- Docker containerization (CPU-optimized)
- Kubernetes deployment with auto-scaling
- GitHub Actions CI/CD pipeline
- Comprehensive documentation

Project Statistics:
- Model: ResNet34 (43.42% validation accuracy)
- Docker Image: 3.7GB (CPU-optimized)
- Kubernetes: 2-5 replicas with HPA
- API: NodePort 30800"
```

## Connect to GitHub
```powershell
# Replace YOUR_USERNAME with your actual GitHub username
git remote add origin https://github.com/YOUR_USERNAME/plant-classification-mlops.git

# Verify remote connection
git remote -v
```

## Push to GitHub
```powershell
# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main

# Enter your GitHub credentials when prompted
# Username: YOUR_GITHUB_USERNAME
# Password: YOUR_PERSONAL_ACCESS_TOKEN (not your password!)
```

## Create First Release
```powershell
# Create and annotate tag
git tag -a v1.0.0 -m "Release v1.0.0 - Initial Production Release

Features:
- Complete data pipeline with 759 processed images
- FastAI ResNet34 model (43.42% accuracy)
- REST API with FastAPI
- Streamlit web interface
- Docker containerization
- Kubernetes deployment
- GitHub Actions CI/CD
- Comprehensive documentation

This is the first production-ready release of the plant classification MLOps pipeline."

# Push tag to GitHub
git push origin v1.0.0

# Then create release on GitHub:
# Go to repository → Releases → Create new release
# Select tag v1.0.0
# Add release notes
# Publish release
```

## Common Git Commands

### Check Status
```powershell
# See current status
git status

# See commit history
git log --oneline

# See last 5 commits
git log --oneline -5

# See detailed commit info
git log --stat
```

### View Changes
```powershell
# See uncommitted changes
git diff

# See changes in specific file
git diff path/to/file.py

# See staged changes
git diff --cached
```

### Branch Management
```powershell
# List branches
git branch

# Create new branch
git checkout -b feature/new-feature

# Switch branches
git checkout main

# Delete branch
git branch -d feature/old-feature
```

### Update from GitHub
```powershell
# Fetch changes from GitHub
git fetch origin

# Pull changes from GitHub
git pull origin main

# Pull and rebase
git pull --rebase origin main
```

## GitHub Personal Access Token

To create a Personal Access Token (required for pushing):

1. Go to GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click "Generate new token (classic)"
3. Name: "MLOps Project Upload"
4. Expiration: 90 days (or custom)
5. Select scopes:
   - ✅ repo (all)
   - ✅ write:packages
   - ✅ read:packages
6. Click "Generate token"
7. **Copy the token immediately** (you won't see it again!)
8. Use this token as your password when pushing

## Configure Git Credential Manager
```powershell
# Store credentials (so you don't have to enter them every time)
git config --global credential.helper manager-core

# Or for Windows
git config --global credential.helper wincred
```

## GitHub Repository Setup

### Recommended Settings

**Repository Name**: `plant-classification-mlops`

**Description**: 
```
End-to-end MLOps pipeline for plant classification with FastAI, FastAPI, MLflow, and Kubernetes deployment
```

**Topics** (add in About section):
- mlops
- fastapi
- fastai
- kubernetes
- docker
- mlflow
- computer-vision
- deep-learning
- pytorch
- ci-cd
- machine-learning
- image-classification
- devops
- streamlit

### GitHub Secrets (for CI/CD)

Settings → Secrets and variables → Actions → New repository secret:

**GHCR_USERNAME**:
- Your GitHub username

**GHCR_TOKEN**:
- Personal Access Token with `write:packages` scope
- Same token you created above, or create a new one specifically for packages

## Verify Upload

```powershell
# After pushing, verify on GitHub:
# 1. Go to https://github.com/YOUR_USERNAME/plant-classification-mlops
# 2. Check files are uploaded
# 3. Verify README displays correctly
# 4. Check that large files (models, images) are NOT uploaded
# 5. Verify .gitignore is working
```

## Troubleshooting

### Error: Large Files
If you get an error about files being too large:
```powershell
# Find large files
git ls-files | ForEach-Object { if (Test-Path $_) { Get-Item $_ | Where-Object { $_.Length -gt 50MB } } }

# Make sure they're in .gitignore
echo "path/to/large/file" >> .gitignore
git rm --cached path/to/large/file
git commit -m "fix: remove large file from tracking"
```

### Error: Authentication Failed
```powershell
# Make sure you're using Personal Access Token, not password
# GitHub no longer accepts passwords for Git operations

# Clear stored credentials
git credential-manager delete https://github.com

# Try pushing again
git push -u origin main
# Enter username and PAT when prompted
```

### Error: Remote Already Exists
```powershell
# Remove existing remote
git remote remove origin

# Add correct remote
git remote add origin https://github.com/YOUR_USERNAME/plant-classification-mlops.git
```

## After Upload

### Clone to Another Location (to verify)
```powershell
# Clone your repository
git clone https://github.com/YOUR_USERNAME/plant-classification-mlops.git

# Navigate into directory
cd plant-classification-mlops

# Verify files
ls
```

### Keep Repository Updated
```powershell
# Make changes to files
# Stage changes
git add .

# Commit with meaningful message
git commit -m "feat: add new feature"

# Push to GitHub
git push origin main
```

## Quick Reference Card

| Command | Description |
|---------|-------------|
| `git init` | Initialize repository |
| `git add .` | Stage all files |
| `git commit -m "message"` | Commit changes |
| `git status` | Check status |
| `git log` | View history |
| `git remote add origin URL` | Connect to GitHub |
| `git push -u origin main` | Push to GitHub |
| `git pull origin main` | Pull from GitHub |
| `git branch` | List branches |
| `git checkout -b name` | Create branch |
| `git tag -a v1.0.0 -m "msg"` | Create tag |
| `git push origin v1.0.0` | Push tag |

## Need Help?

- **Detailed Guide**: See `GITHUB_SETUP_GUIDE.md`
- **Project Info**: See `GITHUB_READY.md`
- **Git Documentation**: https://git-scm.com/doc
- **GitHub Docs**: https://docs.github.com/

## Success Checklist

Before uploading:
- [ ] Git initialized (`git init`)
- [ ] User configured (`git config`)
- [ ] Files staged (`git add .`)
- [ ] Committed (`git commit`)
- [ ] Remote added (`git remote add`)
- [ ] README.md looks good

After uploading:
- [ ] Files on GitHub
- [ ] README displays correctly
- [ ] Large files not uploaded
- [ ] Topics added
- [ ] Description added
- [ ] Secrets configured (if using CI/CD)
- [ ] Release created (v1.0.0)

---

**You're ready to go! 🚀**

Follow the commands in order, and you'll have your project on GitHub in minutes!
