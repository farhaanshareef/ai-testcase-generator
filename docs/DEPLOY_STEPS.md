# Step-by-Step Vercel Deployment Commands

## Prerequisites Check
```bash
# Check if you're in the project directory
pwd
# Should show: /Users/admin/PycharmProjects/llm_testing

# Check if npm is installed
npm --version
```

## Step 1: Install Vercel CLI
```bash
npm install -g vercel
```

## Step 2: Login to Vercel
```bash
vercel login
```
This will open a browser window for authentication. Follow the prompts.

## Step 3: Verify Project Files
```bash
# Make sure these files exist:
ls vercel.json
ls api/index.py
ls requirements.txt
ls app.py
```

## Step 4: Deploy to Vercel (Preview)
```bash
vercel
```

When prompted:
- **Set up and deploy?** → Type `Y` and press Enter
- **Which scope?** → Select your account (usually option 1)
- **Link to existing project?** → Type `N` and press Enter
- **Project name:** → Type `ai-test-generator` and press Enter
- **Directory:** → Press Enter (use current directory `./`)
- **Override settings?** → Type `N` and press Enter

## Step 5: Deploy to Production
```bash
vercel --prod
```

## Step 6: Verify Deployment
After deployment, you'll see URLs like:
```
🔗  Production: https://ai-test-generator.vercel.app [copied to clipboard]
```

## Optional: Set Environment Variables (if needed)
```bash
# If you need to set SECRET_KEY or other env vars:
vercel env add SECRET_KEY production
# Enter the value when prompted
```

## Troubleshooting Commands

```bash
# Check deployment status
vercel ls

# View deployment logs
vercel logs

# Remove a deployment
vercel rm [deployment-url]

# Update project settings
vercel --yes
```

