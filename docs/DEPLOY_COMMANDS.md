# Step-by-Step Vercel Deployment Commands

Run these commands **one by one** in your terminal from the project directory:

## ✅ Step 1: Install Vercel CLI
```bash
npm install -g vercel
```

**Note**: If you get a network error, try:
```bash
npm install -g vercel --registry https://registry.npmjs.org/
```

Or install via Homebrew:
```bash
brew install vercel-cli
```

---

## ✅ Step 2: Navigate to Project Directory
```bash
cd /Users/admin/PycharmProjects/llm_testing
```

---

## ✅ Step 3: Login to Vercel
```bash
vercel login
```

**What happens:**
- Opens browser for authentication
- Click "Allow" to authorize
- Return to terminal when done

---

## ✅ Step 4: Deploy to Preview (Test)
```bash
vercel
```

**Answer the prompts:**
1. `Set up and deploy?` → Type **`Y`** and press Enter
2. `Which scope?` → Select your account (press Enter for default)
3. `Link to existing project?` → Type **`N`** and press Enter
4. `What's your project's name?` → Type **`ai-test-generator`** and press Enter
5. `In which directory is your code located?` → Press Enter (use `./`)
6. `Want to override the settings?` → Type **`N`** and press Enter

**Expected output:**
```
🔗  Preview: https://ai-test-generator-[random].vercel.app
```

---

## ✅ Step 5: Deploy to Production
```bash
vercel --prod
```

**Expected output:**
```
🔗  Production: https://ai-test-generator.vercel.app [copied to clipboard]
✅  Deployment complete!
```

---

## ✅ Step 6: Verify Deployment

Open in browser:
```
https://ai-test-generator.vercel.app
```

---

## 📝 Optional: Environment Variables

If you need to set environment variables:

```bash
# Add environment variable
vercel env add SECRET_KEY production

# List environment variables
vercel env ls

# Pull environment variables locally
vercel env pull .env.local
```

---

## 🔧 Troubleshooting

### Check deployment status:
```bash
vercel ls
```

### View logs:
```bash
vercel logs
```

### Remove a deployment:
```bash
vercel rm [deployment-url]
```

### Redeploy:
```bash
vercel --prod --force
```

---

## 📌 Quick Reference

**Project Name:** `ai-test-generator`  
**Production URL:** `https://ai-test-generator.vercel.app`  
**Project Files:**
- ✅ `vercel.json` - Configuration
- ✅ `api/index.py` - Serverless function entry point
- ✅ `requirements.txt` - Python dependencies
- ✅ `app.py` - Flask application
- ✅ `templates/` - HTML templates
- ✅ `static/` - CSS/JS files

---

## 🚀 All-in-One Command Sequence

Copy and paste this entire block (will prompt you for inputs):

```bash
cd /Users/admin/PycharmProjects/llm_testing && \
npm install -g vercel && \
vercel login && \
vercel && \
vercel --prod
```

