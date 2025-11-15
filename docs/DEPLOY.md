# Deploy to Vercel

## Prerequisites
1. Vercel account (sign up at https://vercel.com)
2. Vercel CLI installed: `npm i -g vercel`

## Deployment Steps

### 1. Install Vercel CLI (if not already installed)
```bash
npm install -g vercel
```

### 2. Login to Vercel
```bash
vercel login
```

### 3. Deploy to Vercel
From the project root directory:
```bash
vercel
```

When prompted:
- Set up and deploy? **Yes**
- Which scope? (Select your account)
- Link to existing project? **No**
- Project name: **ai-test-generator**
- Directory: **./** (or just press Enter)
- Override settings? **No**

### 4. Deploy to Production
```bash
vercel --prod
```

## Configuration

The project is configured with:
- **Project Name**: `ai-test-generator`
- **Domain**: Will be `ai-test-generator.vercel.app` (or your custom domain)

## Environment Variables (if needed)

If you need to set environment variables:
```bash
vercel env add SECRET_KEY
```

Or through the Vercel dashboard:
1. Go to your project on Vercel
2. Settings → Environment Variables
3. Add any required variables

## Important Notes

1. **Ollama Local Model**: The local Ollama option won't work on Vercel since it's serverless. Users will need to use OpenAI or Gemini APIs.

2. **File Storage**: Excel downloads are stored temporarily. For production, consider using a cloud storage solution.

3. **Static Files**: Templates and static files should be automatically served by Vercel.

4. **API Limits**: Be aware of Vercel's serverless function timeout limits (default 10s, can be increased for Pro plans).

## Troubleshooting

- If deployment fails, check the Vercel build logs
- Ensure `requirements.txt` includes all dependencies
- Check that all file paths are relative or properly configured

## Post-Deployment

After deployment, your app will be available at:
- **Production**: `https://ai-test-generator.vercel.app`
- **Preview**: (generated for each commit)

