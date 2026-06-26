# 🚀 Deploy Your Crypto Arbitrage Bot to Render.com (FREE)

## Step-by-Step Guide to Get Your Live Bot Link

---

## 📋 What You'll Get:

✅ **Live URL**: `https://crypto-arbitrage-bot-xxxx.onrender.com`  
✅ **24/7 Access**: Monitor from mobile anywhere  
✅ **Free Tier**: No cost (with limitations)  
✅ **Auto-Deploy**: Updates when you push to GitHub  

---

## 🎯 Step 1: Push Code to GitHub

### **If you don't have GitHub repo yet:**

```powershell
# Open PowerShell in your project folder
cd c:\Users\PC\Desktop\arbitage-bot

# Initialize git (if not already done)
git init
git add .
git commit -m "Initial commit - Arbitrage bot"

# Create repository on GitHub:
# 1. Go to https://github.com/new
# 2. Create new repository named "crypto-arbitrage-bot"
# 3. Copy the repository URL

# Add remote and push
git remote add origin https://github.com/YOUR_USERNAME/crypto-arbitrage-bot.git
git branch -M main
git push -u origin main
```

---

## 🎯 Step 2: Sign Up for Render.com

1. Go to **https://render.com**
2. Click **"Get Started for Free"**
3. Sign up with your **GitHub account** (easiest)
4. Complete registration

---

## 🎯 Step 3: Deploy Your Bot

### **Option A: One-Click Deploy (Easiest)**

1. Click this link: **https://render.com/deploy**
2. Select your `crypto-arbitrage-bot` repository
3. Render will auto-detect `render.yaml`
4. Click **"Apply"**

### **Option B: Manual Deploy**

1. Go to **https://dashboard.render.com**
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub repository
4. Fill in:
   - **Name**: `crypto-arbitrage-bot`
   - **Region**: Oregon (closest to India)
   - **Branch**: `main`
   - **Root Directory**: Leave blank
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r backend/requirements.txt`
   - **Start Command**: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Plan**: **Free**

---

## 🎯 Step 4: Add Environment Variables

In Render dashboard, go to **Environment** tab and add:

```
DELTA_API_KEY=CdxtWP4WbMWIbpaPPct1RsrzQfjEE9
DELTA_API_SECRET=B6LZYSqkJXdo6I3sCZzMFUrRYbigL7P6YPvslOYc2Ec8X8ipd8vwfxpY5Bn1
DELTA_BASE_URL=https://api.india.delta.exchange

COINSWITCH_API_KEY=b124896725862c806dae96ccecefc3655da4593afb782673488e95599d092deb
COINSWITCH_API_SECRET=724cbd0a965c6d2cd24ab04d18ce977a535c7617f40a4e163e4bd74ae6c07001

TELEGRAM_BOT_TOKEN=8958663238:AAEI3VyHxpdskdHT_RmT8SvmGOeQrZoLObY
TELEGRAM_CHAT_ID=8030415598

DATABASE_URL=sqlite+aiosqlite:///./arbitrage.db
```

Click **"Save Changes"**

---

## 🎯 Step 5: Wait for Deployment

1. Render will build and deploy your app (~2-5 minutes)
2. You'll see: **"Your service is live 🎉"**
3. Your live URL will be: `https://crypto-arbitrage-bot-xxxx.onrender.com`

---

## 📱 Access From Mobile

### **Backend API:**
```
https://crypto-arbitrage-bot-xxxx.onrender.com
```

### **Dashboard:**
Create a mobile-friendly HTML dashboard:
```
https://crypto-arbitrage-bot-xxxx.onrender.com/dashboard.html
```

### **API Endpoints:**
```
GET  /api/status          - Bot status
POST /api/start           - Start bot
POST /api/stop            - Stop bot
GET  /api/portfolio       - Portfolio data
GET  /api/trades          - Trade history
WS   /api/ws              - WebSocket live updates
```

---

## ⚠️ Important: Free Tier Limitations

### **Render Free Tier:**
- ✅ **Free forever**
- ⚠️ **Spins down after 15 minutes of inactivity**
- ⚠️ **Takes 30-60 seconds to wake up**
- ✅ **Perfect for monitoring**
- ⚠️ **Not ideal for 24/7 bot trading**

### **Solution: Keep Bot Running**

**Option 1: Upgrade to Paid Plan ($7/month)**
- Runs 24/7 without sleeping
- Professional reliability

**Option 2: Use Free Alternative - Railway.app**
- Also offers free tier
- Better for always-on services

**Option 3: Use Cron Job to Prevent Sleep**
- Set up free uptime monitor (UptimeRobot, Pingdom)
- Pings your service every 5 minutes
- Keeps it awake on free tier

---

## 🎯 Alternative: Deploy to Railway.app (Also Free)

### **Why Railway?**
- ✅ Free $5 credit/month
- ✅ Better for always-on services
- ✅ Easy deployment

### **Steps:**
1. Go to **https://railway.app**
2. Sign up with GitHub
3. Click **"New Project"** → **"Deploy from GitHub repo"**
4. Select your repository
5. Add environment variables (same as Render)
6. Deploy!

Your URL: `https://crypto-arbitrage-bot.up.railway.app`

---

## 🔒 Security Warning

**Your API keys are sensitive!** 

After deployment:
1. ✅ Regenerate your exchange API keys
2. ✅ Set IP whitelisting to Render/Railway server IP only
3. ✅ Never share your live URL publicly
4. ✅ Use strong passwords if adding authentication

---

## 📊 Monitor Your Bot

### **From Mobile Browser:**
```
1. Open: https://your-app.onrender.com
2. Click "Start Bot"
3. Watch live updates
4. Check portfolio
5. Monitor trades
```

### **From Telegram:**
```
Bot will send notifications:
✅ Trade opened
✅ Trade closed
✅ Profit/loss updates
✅ Error alerts
```

---

## 🎉 Success!

Once deployed, you'll have:

```
📱 Live URL: https://crypto-arbitrage-bot-xxxx.onrender.com
💰 24/7 Access from mobile
📊 Real-time dashboard
🔔 Telegram notifications
🤖 Automated trading
```

**Enjoy monitoring your bot from anywhere!** 🚀

---

## 🆘 Need Help?

If you encounter issues:
1. Check Render logs: Dashboard → Logs tab
2. Verify environment variables are set correctly
3. Ensure all dependencies are in `requirements.txt`
4. Test locally first before deploying

---

## 💡 Pro Tip: Keep Your PC Off

Once deployed to cloud:
- ✅ **No need to keep PC running**
- ✅ **Bot runs 24/7 in cloud**
- ✅ **Access from any device**
- ✅ **Automatic updates when you push to GitHub**

**This is the BEST solution for mobile access!** 🎯
