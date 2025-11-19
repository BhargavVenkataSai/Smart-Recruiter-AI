# Network Troubleshooting Guide

## Issue: pip Cannot Connect to PyPI

You're seeing `[Errno 11001] getaddrinfo failed` which means DNS resolution is failing.

---

## Quick Fixes (Try in Order)

### 1. Check Internet Connection
```powershell
# Test basic connectivity
ping google.com
ping pypi.org
```

### 2. Use Different DNS
```powershell
# Flush DNS cache
ipconfig /flushdns

# Try using Google DNS or Cloudflare DNS temporarily
```

### 3. Use pip with Different Index URL
```powershell
# Try with a mirror (if in China/Asia)
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# Or try default PyPI with explicit URL
pip install -r requirements.txt --index-url https://pypi.org/simple/
```

### 4. Disable VPN/Proxy (if using one)
- Temporarily disable any VPN
- Check proxy settings:
```powershell
# Check proxy
echo $env:HTTP_PROXY
echo $env:HTTPS_PROXY

# Unset if present
$env:HTTP_PROXY=""
$env:HTTPS_PROXY=""
```

### 5. Try pip with Timeout Increase
```powershell
pip install -r requirements.txt --timeout 100
```

### 6. Install Packages One by One
```powershell
# If bulk install fails, try individually
pip install fastapi
pip install uvicorn
pip install sqlalchemy
# ... continue with each package
```

---

## Alternative: Use Cached/Offline Install

If you have another computer with internet access:

1. **On connected computer:**
```bash
pip download -r requirements.txt -d packages/
# This downloads all .whl files
```

2. **Transfer `packages/` folder to your computer**

3. **Install offline:**
```powershell
pip install --no-index --find-links=packages -r requirements.txt
```

---

## For Vercel Deployment (Doesn't Require Local Install)

**Good News:** You don't need to install backend dependencies locally to deploy to Vercel (frontend only deployment).

Your frontend is already built and ready. You can:

1. **Deploy Frontend to Vercel** (no Python needed)
2. **Deploy Backend to Railway/Render** (they install dependencies in cloud)

---

## Recommended Path Forward

Since you're deploying to Vercel, focus on frontend deployment:

### Deploy Frontend Now:
```powershell
# Install Vercel CLI
npm install -g vercel

# Deploy frontend
cd D:\Educator-AI\frontend
vercel login
vercel --prod
```

### Deploy Backend Later (Cloud-based):
- Use Railway/Render dashboard
- They handle `pip install` in their build environment
- No local Python dependencies needed

---

## If You Still Need Local Backend

Try this fixed requirements.txt approach:

```powershell
# Install packages without version constraints first
pip install fastapi uvicorn sqlalchemy psycopg2-binary alembic pydantic-settings

# Then install AI/ML packages
pip install sentence-transformers spacy scikit-learn

# Install remaining
pip install python-jose passlib bcrypt python-multipart PyPDF2 python-docx google-generativeai
```

---

## Check Your Network

```powershell
# Test if you can reach PyPI
nslookup pypi.org

# Test with curl
curl https://pypi.org/simple/

# Check Windows Firewall isn't blocking Python
```

---

## Summary

**For Vercel deployment:** Skip backend install, deploy frontend directly  
**For local testing:** Fix network connection or use alternative PyPI mirror  
**For production:** Railway/Render will install dependencies automatically
