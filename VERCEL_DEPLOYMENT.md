# 🚀 Vercel Deployment Guide - SmartRecruit AI Frontend

## Prerequisites

✅ GitHub account  
✅ Vercel account (sign up at https://vercel.com)  
✅ Backend deployed (Railway/Render) - Get the backend URL first!

---

## Step-by-Step Deployment

### 1. Push Code to GitHub

If not already done:

```bash
# Initialize git repository
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit - SmartRecruit AI"

# Create repository on GitHub (https://github.com/new)
# Then add remote and push
git remote add origin https://github.com/YOUR-USERNAME/smartrecruit-ai.git
git branch -M main
git push -u origin main
```

### 2. Deploy Backend First (If Not Done)

**Important:** Deploy your backend to Railway/Render FIRST and get the URL.

See `DEPLOYMENT.md` for detailed backend deployment instructions.

Example backend URLs:
- Railway: `https://smartrecruit-backend.railway.app`
- Render: `https://smartrecruit-api.onrender.com`

### 3. Deploy to Vercel

#### Option A: Vercel Dashboard (Recommended)

1. **Go to Vercel**
   - Visit https://vercel.com
   - Click "Add New..." → "Project"

2. **Import Repository**
   - Click "Import Git Repository"
   - Select your GitHub repository
   - Click "Import"

3. **Configure Project**
   ```
   Framework Preset: Vite
   Root Directory: frontend
   Build Command: npm run build
   Output Directory: dist
   Install Command: npm install
   Node Version: 18.x
   ```

4. **Set Environment Variables**
   - Click "Environment Variables"
   - Add:
     ```
     Name: VITE_API_URL
     Value: https://your-backend-url.railway.app
     ```
   - Click "Add"

5. **Deploy**
   - Click "Deploy"
   - Wait 2-3 minutes for build
   - Get your URL: `https://your-app.vercel.app`

#### Option B: Vercel CLI

```bash
# Install Vercel CLI
npm i -g vercel

# Navigate to frontend
cd frontend

# Login to Vercel
vercel login

# Deploy
vercel

# Follow prompts:
# - Set up and deploy? Y
# - Which scope? (select your account)
# - Link to existing project? N
# - Project name? smartrecruit-ai
# - Directory: ./
# - Override settings? N

# Add environment variable
vercel env add VITE_API_URL
# Enter: https://your-backend-url.railway.app
# Which environments? Production

# Deploy to production
vercel --prod
```

### 4. Update Backend CORS

After getting your Vercel URL, update backend environment variables:

**Railway:**
1. Go to your backend project
2. Variables tab
3. Update `CORS_ORIGINS`:
   ```
   CORS_ORIGINS=https://your-app.vercel.app,https://smartrecruit-ai.vercel.app
   ```

**Render:**
1. Go to your backend service
2. Environment tab
3. Update `CORS_ORIGINS`

### 5. Test Deployment

1. **Open your Vercel URL**
   - Example: `https://smartrecruit-ai.vercel.app`

2. **Test Registration**
   - Click "Get Started"
   - Register a new account
   - Verify email validation works

3. **Test Login**
   - Login with credentials
   - Verify redirect to dashboard

4. **Test Resume Upload**
   - Upload a PDF/DOCX resume
   - Verify upload works
   - Check analysis results

5. **Check Network Tab**
   - Open browser DevTools → Network
   - Verify API calls go to correct backend URL
   - Check for CORS errors (should be none)

---

## Configuration Files Explained

### vercel.json
```json
{
  "buildCommand": "npm run build",        // Vite build
  "outputDirectory": "dist",              // Vite output
  "framework": "vite",                    // Auto-detected
  "rewrites": [                           // SPA routing
    {
      "source": "/(.*)",
      "destination": "/index.html"
    }
  ],
  "headers": [                            // Cache static assets
    {
      "source": "/assets/(.*)",
      "headers": [
        {
          "key": "Cache-Control",
          "value": "public, max-age=31536000, immutable"
        }
      ]
    }
  ]
}
```

### .env.production
```env
VITE_API_URL=https://your-backend-url.railway.app
```

---

## Environment Variables

You need to set these in Vercel:

| Variable | Value | Example |
|----------|-------|---------|
| `VITE_API_URL` | Your backend URL | `https://smartrecruit-backend.railway.app` |

**How to set in Vercel Dashboard:**
1. Project Settings → Environment Variables
2. Add variable name and value
3. Select "Production" environment
4. Click "Save"
5. Redeploy if needed

---

## Custom Domain (Optional)

### Add Custom Domain

1. **Buy Domain** (Namecheap, GoDaddy, etc.)

2. **In Vercel Dashboard:**
   - Project Settings → Domains
   - Click "Add"
   - Enter your domain: `smartrecruit.ai`
   - Click "Add"

3. **Update DNS Records**
   
   Vercel will show DNS records to add:
   
   **For root domain (smartrecruit.ai):**
   ```
   Type: A
   Name: @
   Value: 76.76.21.21
   ```
   
   **For www subdomain:**
   ```
   Type: CNAME
   Name: www
   Value: cname.vercel-dns.com
   ```

4. **Wait for Verification**
   - DNS propagation: 5 minutes - 48 hours
   - SSL certificate: Automatic

5. **Update Backend CORS**
   ```
   CORS_ORIGINS=https://smartrecruit.ai,https://www.smartrecruit.ai
   ```

---

## Continuous Deployment

Vercel automatically deploys on every push to main branch.

### Automatic Deployments

```bash
# Make changes
git add .
git commit -m "Update feature"
git push origin main

# Vercel automatically builds and deploys
# Check deployment at: https://vercel.com/dashboard
```

### Preview Deployments

Every pull request gets a preview URL:

```bash
# Create feature branch
git checkout -b feature/new-ui

# Make changes, commit
git add .
git commit -m "New UI changes"
git push origin feature/new-ui

# Create PR on GitHub
# Vercel creates preview: https://smartrecruit-ai-git-feature-new-ui.vercel.app
```

---

## Troubleshooting

### Build Fails

**Error:** `Command "npm run build" exited with 1`

**Solution:**
1. Check Vercel build logs
2. Ensure all dependencies are in `package.json`
3. Test build locally:
   ```bash
   cd frontend
   npm install
   npm run build
   ```

### 404 on Routes

**Error:** `/dashboard` returns 404

**Solution:**
- Ensure `vercel.json` has rewrites configuration
- Vercel should auto-configure for Vite/React Router

### CORS Errors

**Error:** `Access to fetch blocked by CORS policy`

**Solution:**
1. Check backend `CORS_ORIGINS` includes Vercel URL
2. Ensure URL starts with `https://`
3. No trailing slash in URL
4. Restart backend after updating env vars

### API Calls Fail

**Error:** `Network Error` or `404`

**Solution:**
1. Check `VITE_API_URL` in Vercel env vars
2. Verify backend is running: `curl https://your-backend.railway.app/health`
3. Check browser console for actual error
4. Ensure backend URL is correct (no typos)

### Environment Variables Not Working

**Error:** API URL is `undefined`

**Solution:**
1. Vercel env vars must start with `VITE_`
2. After adding env vars, redeploy:
   - Deployments → Three dots → Redeploy
3. Check in browser console: `import.meta.env.VITE_API_URL`

---

## Performance Optimization

### 1. Enable Analytics

```bash
# In Vercel dashboard
Settings → Analytics → Enable
```

### 2. Enable Speed Insights

```bash
cd frontend
npm install @vercel/speed-insights

# Add to src/main.jsx
import { SpeedInsights } from '@vercel/speed-insights/react'

// In component
<SpeedInsights />
```

### 3. Image Optimization

```bash
npm install @vercel/og

# Use Vercel Image component
import Image from 'next/image'
```

### 4. Compression

Vercel automatically:
- Gzip/Brotli compression
- Static asset caching
- Edge network CDN

---

## Monitoring

### View Logs

1. **Vercel Dashboard**
   - Deployments → Click deployment
   - View build logs
   - View function logs

2. **Real-time Logs**
   ```bash
   vercel logs https://your-app.vercel.app
   ```

### Analytics

- **Web Analytics:** Settings → Analytics
- **Speed Insights:** Real user metrics
- **Audience:** Geographic distribution

---

## Production Checklist

Before launching:

- [ ] Backend deployed and running
- [ ] `VITE_API_URL` set correctly
- [ ] Backend CORS includes Vercel URL
- [ ] Test user registration
- [ ] Test login flow
- [ ] Test file upload
- [ ] Test all main features
- [ ] Check mobile responsiveness
- [ ] Test on different browsers
- [ ] Check console for errors
- [ ] Review Lighthouse score
- [ ] Enable analytics
- [ ] Setup custom domain (optional)
- [ ] Update README with live URL

---

## Deployment URLs

After deployment, update these in your README:

```markdown
## 🌐 Live Demo

- **Frontend:** https://smartrecruit-ai.vercel.app
- **Backend API:** https://smartrecruit-backend.railway.app
- **API Docs:** https://smartrecruit-backend.railway.app/docs
```

---

## Cost

**Vercel Pricing:**
- **Hobby (Free):**
  - Unlimited deployments
  - 100GB bandwidth/month
  - Serverless functions
  - Automatic HTTPS
  - Perfect for this project!

- **Pro ($20/month):**
  - 1TB bandwidth
  - Advanced analytics
  - Team collaboration
  - Commercial use

**Your app will run FREE on Vercel Hobby tier! 🎉**

---

## Next Steps After Deployment

1. **Share Your Project**
   - Add live URL to resume
   - Share on LinkedIn
   - Add to portfolio website
   - Create demo video

2. **Monitor Performance**
   - Check Vercel analytics
   - Monitor error rates
   - Track user engagement

3. **Iterate**
   - Gather user feedback
   - Fix bugs
   - Add features from ROADMAP.md

---

## Support

- **Vercel Docs:** https://vercel.com/docs
- **Vite Deployment:** https://vitejs.dev/guide/static-deploy.html
- **Community:** https://vercel.com/community

---

**Ready to deploy! 🚀**

Run these commands:
```bash
cd frontend
vercel login
vercel --prod
```

Then visit your live app and celebrate! 🎉
