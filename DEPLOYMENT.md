# SmartRecruit AI - Deployment Guide

## 🚀 Production Deployment

### Prerequisites
- GitHub account
- Railway/Render account (backend)
- Vercel account (frontend)
- Gemini API key

---

## Backend Deployment (Railway)

### 1. Prepare Repository
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-github-repo>
git push -u origin main
```

### 2. Deploy to Railway

1. **Create New Project**
   - Go to [Railway.app](https://railway.app)
   - Click "New Project" → "Deploy from GitHub repo"
   - Select your repository

2. **Add PostgreSQL Database**
   - In your project, click "New" → "Database" → "PostgreSQL"
   - Railway will automatically create a database and provide connection URL

3. **Configure Backend Service**
   - Click "New" → "GitHub Repo" → Select your repo
   - Set root directory: `backend`
   
4. **Set Environment Variables**
   In Railway dashboard, add these variables:
   ```env
   DATABASE_URL=${{Postgres.DATABASE_URL}}
   JWT_SECRET_KEY=your-super-secret-production-key-change-this
   GEMINI_API_KEY=your-gemini-api-key-here
   CORS_ORIGINS=https://your-frontend-domain.vercel.app,https://smartrecruit-ai.vercel.app
   ENVIRONMENT=production
   MAX_UPLOAD_SIZE=10485760
   UPLOAD_DIR=/app/uploads
   ```

5. **Configure Build**
   Railway auto-detects Python. If needed, add `railway.json`:
   ```json
   {
     "build": {
       "builder": "NIXPACKS"
     },
     "deploy": {
       "startCommand": "uvicorn app.main:app --host 0.0.0.0 --port $PORT",
       "healthcheckPath": "/health"
     }
   }
   ```

6. **Deploy**
   - Railway will automatically build and deploy
   - Get your backend URL: `https://your-app.railway.app`

### Alternative: Render

1. **Create Web Service**
   - Go to [Render.com](https://render.com)
   - New → Web Service → Connect GitHub
   - Select repository

2. **Configure**
   ```
   Name: smartrecruit-backend
   Region: Choose closest
   Branch: main
   Root Directory: backend
   Runtime: Python 3
   Build Command: pip install -r requirements.txt && python -m spacy download en_core_web_sm
   Start Command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```

3. **Add PostgreSQL Database**
   - New → PostgreSQL
   - Copy the Internal Database URL

4. **Set Environment Variables** (same as Railway)

---

## Frontend Deployment (Vercel)

### 1. Prepare for Deployment

Update `frontend/.env.production`:
```env
VITE_API_URL=https://your-backend-url.railway.app
```

### 2. Deploy to Vercel

1. **Import Project**
   - Go to [Vercel.com](https://vercel.com)
   - New Project → Import Git Repository
   - Select your repository

2. **Configure Build Settings**
   ```
   Framework Preset: Vite
   Root Directory: frontend
   Build Command: npm run build
   Output Directory: dist
   Install Command: npm install
   ```

3. **Set Environment Variables**
   ```env
   VITE_API_URL=https://your-backend-url.railway.app
   ```

4. **Deploy**
   - Click "Deploy"
   - Vercel will build and deploy automatically
   - Get your URL: `https://your-app.vercel.app`

### 3. Configure Custom Domain (Optional)

1. In Vercel dashboard → Settings → Domains
2. Add your custom domain
3. Update DNS records as instructed
4. Update CORS_ORIGINS in backend with new domain

---

## Database Migrations

### Railway/Render

After deploying, run migrations:

```bash
# Using Railway CLI
railway run alembic upgrade head

# Or via Render shell
# Go to Shell tab in Render dashboard
alembic upgrade head
```

---

## Environment Variables Checklist

### Backend
- ✅ DATABASE_URL (auto-provided by Railway/Render)
- ✅ JWT_SECRET_KEY (generate secure random string)
- ✅ GEMINI_API_KEY (from Google AI Studio)
- ✅ CORS_ORIGINS (your frontend URLs)
- ✅ ENVIRONMENT=production

### Frontend
- ✅ VITE_API_URL (your backend URL)

---

## Post-Deployment Checklist

### 1. Test Backend
```bash
# Health check
curl https://your-backend.railway.app/health

# API docs
# Open: https://your-backend.railway.app/docs
```

### 2. Test Frontend
- Open your Vercel URL
- Register a new account
- Upload a test resume
- Verify all features work

### 3. Monitor
- Railway: Check logs in dashboard
- Vercel: Check deployment logs
- Set up error tracking (Sentry, etc.)

---

## Continuous Deployment

Both Railway and Vercel support automatic deployments:

1. **Automatic Deploys**
   - Push to `main` branch → auto-deploy
   - Pull requests → preview deployments

2. **Manual Deploys**
   - Railway: Click "Deploy" button
   - Vercel: Use Vercel CLI or dashboard

---

## Docker Deployment (Alternative)

### Deploy to Any Cloud Provider

1. **Build Images**
   ```bash
   docker build -t smartrecruit-backend ./backend
   docker build -t smartrecruit-frontend ./frontend
   ```

2. **Push to Registry**
   ```bash
   docker tag smartrecruit-backend your-registry/smartrecruit-backend
   docker push your-registry/smartrecruit-backend
   
   docker tag smartrecruit-frontend your-registry/smartrecruit-frontend
   docker push your-registry/smartrecruit-frontend
   ```

3. **Deploy**
   - AWS ECS, Google Cloud Run, Azure Container Instances
   - Or any VPS with Docker support

### Using Docker Compose on VPS

1. **SSH into server**
   ```bash
   ssh user@your-server-ip
   ```

2. **Clone repository**
   ```bash
   git clone <your-repo>
   cd smartrecruit-ai
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with production values
   nano .env
   ```

4. **Deploy**
   ```bash
   docker-compose -f docker-compose.yml up -d
   ```

5. **Setup reverse proxy (Nginx)**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:5173;
       }
       
       location /api {
           proxy_pass http://localhost:8000;
       }
   }
   ```

---

## SSL/HTTPS Setup

### For VPS Deployment

Use Let's Encrypt:
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### For Railway/Vercel

- SSL is automatically provided
- Custom domains get automatic SSL certificates

---

## Monitoring & Maintenance

### 1. Health Checks
Set up monitoring:
- UptimeRobot or Pingdom
- Monitor `/health` endpoint

### 2. Logs
- Railway: Built-in log viewer
- Render: Log streams in dashboard
- Vercel: Deployment logs

### 3. Backups
- Railway/Render: Automated PostgreSQL backups
- Manual: `pg_dump` database regularly

### 4. Updates
```bash
git pull origin main
# Railway/Vercel auto-deploy on push
```

---

## Performance Optimization

### Backend
1. Enable gzip compression
2. Add caching headers
3. Use CDN for static files
4. Database connection pooling (already configured)

### Frontend
1. Code splitting (Vite does this)
2. Image optimization
3. Lazy loading
4. CDN deployment (Vercel does this)

---

## Security Best Practices

1. ✅ Use environment variables (never commit secrets)
2. ✅ Enable HTTPS
3. ✅ Set strong JWT_SECRET_KEY
4. ✅ Configure CORS properly
5. ✅ Validate file uploads
6. ✅ Rate limiting (implement if needed)
7. ✅ Keep dependencies updated

---

## Troubleshooting

### Build Fails
- Check build logs
- Verify all dependencies in requirements.txt/package.json
- Ensure Python/Node versions match

### Database Connection Issues
- Verify DATABASE_URL
- Check firewall rules
- Ensure database is running

### CORS Errors
- Update CORS_ORIGINS in backend
- Include https:// in URLs
- Check frontend API_URL

### 404 on Frontend Routes
- Vercel: Should auto-configure for SPA
- If custom deployment: configure rewrites

---

## Cost Estimates

### Railway (Backend + Database)
- Free tier: $5 credit/month
- Hobby: ~$5-10/month
- Pro: ~$20-50/month

### Render (Alternative)
- Free tier available (with limitations)
- Starter: $7/month
- Standard: $25/month

### Vercel (Frontend)
- Free tier: Generous limits
- Pro: $20/month (if needed)

### Total Estimated Cost
- Development: **FREE**
- Production (small scale): **$5-15/month**
- Production (growing): **$30-75/month**

---

## Support & Resources

- Railway Docs: https://docs.railway.app
- Render Docs: https://render.com/docs
- Vercel Docs: https://vercel.com/docs
- FastAPI Docs: https://fastapi.tiangolo.com
- React Docs: https://react.dev

---

## Demo Deployment

Try the live demo at:
- Frontend: https://smartrecruit-ai.vercel.app
- API: https://smartrecruit-api.railway.app/docs

---

**Ready to deploy! 🚀**

For issues, check logs or open a GitHub issue.
