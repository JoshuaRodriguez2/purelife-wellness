# 🚀 Joshua's AI Portfolio - Deployment Guide

## Overview
This guide will help you deploy your AI-powered portfolio with streaming chatbot to production.

## 📋 Pre-Deployment Checklist

### ✅ Required API Keys
- [ ] Anthropic API Key (for Claude 3 Haiku)
- [ ] LangSmith API Key (for monitoring)

### ✅ Code Ready
- [ ] All features tested locally
- [ ] Environment variables configured
- [ ] Production CORS origins updated

---

## 🎯 Recommended Deployment: Vercel + Railway

### **Phase 1: Deploy Backend (Railway)**

1. **Create Railway Account**: https://railway.app
2. **Connect GitHub Repository**
3. **Deploy Backend**:
   ```bash
   # In Railway dashboard:
   # 1. New Project → Deploy from GitHub repo
   # 2. Select your repository  
   # 3. Railway will auto-detect Dockerfile
   ```

4. **Set Environment Variables in Railway**:
   ```
   ANTHROPIC_API_KEY=your_anthropic_key_here
   LANGCHAIN_API_KEY=your_langsmith_key_here
   LANGCHAIN_TRACING_V2=true
   LANGCHAIN_PROJECT=joshua-copilot-prod
   ENV=production
   ```

5. **Get Your Backend URL**:
   - After deployment: `https://your-app-name.railway.app`
   - Note this URL for frontend configuration

### **Phase 2: Update Frontend for Production**

1. **Update API URL in `chatbot.js`**:
   ```javascript
   return 'https://your-backend-url.railway.app';  // Replace this!
   ```

2. **Update CORS in `chatbot/app.py`**:
   ```python
   "https://your-frontend-domain.vercel.app",  # Add your Vercel URL
   ```

### **Phase 3: Deploy Frontend (Vercel)**

1. **Create Vercel Account**: https://vercel.com
2. **Connect GitHub Repository**
3. **Deploy Frontend**:
   ```bash
   # In Vercel dashboard:
   # 1. New Project → Import Git Repository
   # 2. Select your repository
   # 3. Configure build settings:
   #    - Framework Preset: Other
   #    - Root Directory: ./
   #    - Build Command: (leave empty)
   #    - Output Directory: ./
   ```

4. **Custom Domain** (Optional):
   - In Vercel dashboard → Domains
   - Add your custom domain
   - Update DNS records as instructed

---

## 💰 Cost Estimation

### **Monthly Costs**:
- **Railway Backend**: $5/month (500 hours included)
- **Vercel Frontend**: Free (with custom domain)
- **Anthropic API**: ~$5-20/month (depends on usage)
- **LangSmith**: Free tier available

**Total: ~$10-25/month**

---

## 🔧 Alternative Deployment Options

### **Option 2: Netlify + Render**
- **Netlify**: Frontend hosting (free)
- **Render**: Backend hosting ($7/month)

### **Option 3: All-in-One Platforms**
- **Heroku**: $7/month (hobby tier)
- **DigitalOcean App Platform**: $5/month

---

## 🛡️ Security Best Practices

### **Environment Variables**
- Never commit API keys to Git
- Use platform environment variable systems
- Rotate keys regularly

### **CORS Configuration**
- Specify exact domains (no wildcards in production)
- Update when changing domains

### **Rate Limiting** (Optional)
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/chat/stream")
@limiter.limit("10/minute")  # 10 requests per minute
async def stream_chat(request: Request, message: ChatMessage):
    # existing code
```

---

## 📊 Monitoring & Analytics

### **LangSmith Dashboard**
- Monitor token usage and costs
- Track conversation quality
- Debug issues in production

### **Platform Monitoring**
- Railway/Vercel provide built-in monitoring
- Set up alerts for downtime
- Monitor response times

---

## 🚨 Troubleshooting

### **Common Issues**

1. **CORS Errors**:
   - Check CORS origins in `app.py`
   - Ensure frontend URL is whitelisted

2. **API Key Issues**:
   - Verify environment variables are set
   - Check API key format and permissions

3. **Streaming Not Working**:
   - Ensure WebSocket support on platform
   - Check network connectivity

4. **High Costs**:
   - Monitor token usage in LangSmith
   - Implement rate limiting
   - Consider caching frequent questions

### **Health Checks**
```bash
# Test backend health
curl https://your-backend-url.railway.app/health

# Test chat endpoint
curl -X POST https://your-backend-url.railway.app/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello"}'
```

---

## 🔄 Deployment Workflow

### **Continuous Deployment**
Both Railway and Vercel auto-deploy when you push to main branch:

```bash
git add .
git commit -m "Deploy to production"
git push origin main
```

### **Staging Environment** (Optional)
- Create staging branch
- Deploy staging versions for testing
- Merge to main for production

---

## 📞 Support

If you encounter issues:
1. Check platform documentation (Railway/Vercel)
2. Review application logs
3. Test API endpoints directly
4. Check environment variable configuration

Happy deploying! 🎉 