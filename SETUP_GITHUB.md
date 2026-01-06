# Setting Up a New GitHub Repository

This guide will help you create a new GitHub repository for this project.

## Step 1: Prepare Your Local Repository

### Option A: Create a Fresh Repository (Recommended)

If you want to start fresh without the existing remote:

```bash
cd /Users/ritik.shreyas/MLOPS-Project/first-mlops-project

# Remove existing remote (if any)
git remote remove origin

# Remove all existing commits (optional - only if you want a clean start)
# WARNING: This will delete all commit history
# git checkout --orphan new-main
# git rm -rf .

# Stage all files
git add .

# Create initial commit
git commit -m "Initial commit: API Error Anomaly Detection System"
```

### Option B: Keep Existing History

If you want to keep your existing commits:

```bash
cd /Users/ritik.shreyas/MLOPS-Project/first-mlops-project

# Remove existing remote
git remote remove origin

# Stage all changes
git add .

# Commit any uncommitted changes
git commit -m "Update: Add train/predict modes and API error table support"
```

## Step 2: Create Repository on GitHub

1. **Go to GitHub**: https://github.com/new
2. **Repository name**: Choose a name (e.g., `api-error-anomaly-detection` or `mlops-anomaly-detector`)
3. **Description**: "Anomaly detection system for API error tables using Isolation Forest"
4. **Visibility**: Choose Public or Private
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click **"Create repository"**

## Step 3: Connect Local Repository to GitHub

After creating the repository, GitHub will show you commands. Use these:

```bash
cd /Users/ritik.shreyas/MLOPS-Project/first-mlops-project

# Add the new remote (replace YOUR_USERNAME and REPO_NAME)
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Or if using SSH:
# git remote add origin git@github.com:YOUR_USERNAME/REPO_NAME.git

# Rename branch to main if needed
git branch -M main

# Push to GitHub
git push -u origin main
```

## Step 4: Verify

1. Go to your GitHub repository page
2. Verify all files are uploaded
3. Check that README.md displays correctly

## What Gets Committed

✅ **Will be committed:**
- Source code (`src/`)
- Configuration files (`config/`)
- Requirements (`requirements.txt`)
- README and documentation
- `.gitignore`

❌ **Will NOT be committed** (excluded by .gitignore):
- Trained models (`models/*.pkl`)
- Output visualizations (`output/`)
- Log files (`logs/*.csv`, `logs/*.log`)
- Virtual environments (`.mlops/`, `venv/`)
- IDE files

## Optional: Add Sample Data

If you want to include sample data for others to test:

```bash
# Create a sample data file (smaller version)
# You can manually create a small sample CSV with 5-10 rows
# Then commit it:
git add logs/sample_api_errors.csv
git commit -m "Add sample data for testing"
git push
```

## Troubleshooting

### If you get "remote origin already exists":
```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
```

### If you get authentication errors:
- Use GitHub CLI: `gh auth login`
- Or use SSH keys instead of HTTPS
- Or use a Personal Access Token

### If you want to start completely fresh:
```bash
# Remove all git history
rm -rf .git
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
git push -u origin main
```

## Next Steps After Pushing

1. Add a license file (MIT, Apache 2.0, etc.)
2. Add topics/tags to your repository
3. Create a `.github/workflows/` directory for CI/CD (optional)
4. Add badges to README (build status, etc.)



