# 🚀 Deploy to PythonAnywhere - Complete Guide

## ✅ What You'll Get:
- **Live URL**: `https://yourusername.pythonanywhere.com`
- **100% FREE** (no credit card required)
- **24/7 uptime** (doesn't sleep like Render)
- **Mobile access from anywhere**
- **Your PC can be turned off**

---

## 📋 Step 1: Sign Up for PythonAnywhere

1. Go to: **https://www.pythonanywhere.com**
2. Click **"Sign up"** (top right)
3. Choose **"Beginner account"** (FREE)
4. Fill in:
   - **Username**: Choose carefully (this is in your URL!)
   - **Email**: Your email
   - **Password**: Strong password
5. Check your email and click verification link

**Example:** If username is `vishalkumar`, your URL will be:
```
https://vishalkumar.pythonanywhere.com
```

---

## 📋 Step 2: Push Code to GitHub

### **On your Windows PC (PowerShell):**

```powershell
# Navigate to your project
cd c:\Users\PC\Desktop\arbitage-bot

# Add all files
git add .

# Commit
git commit -m "Prepare for PythonAnywhere deployment"

# Create GitHub repository:
# 1. Go to https://github.com/new
# 2. Repository name: arbitrage-bot
# 3. Click "Create repository"
# 4. Copy the repository URL

# Add remote and push (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/arbitrage-bot.git
git branch -M main
git push -u origin main
```

---

## 📋 Step 3: Clone Repository on PythonAnywhere

### **In PythonAnywhere Dashboard:**

1. Go to: **https://www.pythonanywhere.com**
2. Log in
3. Open **"Consoles"** tab → Click **"Bash"** (creates a new console)

### **In the Bash Console:**

```bash
# Clone your repository (replace YOUR_GITHUB_USERNAME)
git clone https://github.com/YOUR_GITHUB_USERNAME/arbitrage-bot.git

# Navigate to backend
cd arbitrage-bot/backend

# Install dependencies (use Python 3.11)
pip3.11 install --user -r requirements.txt
```

**Wait for installation to complete (~2-3 minutes)**

---

## 📋 Step 4: Configure Web App

### **In PythonAnywhere Dashboard:**

1. Click **"Web"** tab (top menu)
2. Click **"Add a new web app"**
3. Select:
   - **Domain**: `yourusername.pythonanywhere.com` (pre-selected)
   - Click **Next**
4. Choose: **"Manual configuration"** (NOT Django/Flask)
5. Select: **Python 3.11**
6. Click **Next**

---

## 📋 Step 5: Configure WSGI File

### **Still in Web tab:**

1. Scroll down to **"WSGI configuration file"**
2. Click the link (opens code editor)
3. **DELETE everything** in the file
4. **Paste this code:**

```python
import sys
import os

# Add your project directory to sys.path
project_home = '/home/YOUR_USERNAME/arbitrage-bot/backend'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Import the FastAPI app
from app.main import app as application
```

5. **Replace `YOUR_USERNAME`** with your actual PythonAnywhere username
6. Click **"Save"** (top right)
7. Close the editor

---

## 📋 Step 6: Set Environment Variables

### **Important: Set your API keys securely**

### **In the Bash Console (PythonAnywhere):**

```bash
# Navigate to backend directory
cd /home/YOUR_USERNAME/arbitage-bot/backend

# Create .env file (replace with your actual values)
cat > .env << 'EOF'
DELTA_API_KEY=CdxtWP4WbMWIbpaPPct1RsrzQfjEE9
DELTA_API_SECRET=B6LZYSqkJXdo6I3sCZzMFUrRYbigL7P6YPvslOYc2Ec8X8ipd8vwfxpY5Bn1
DELTA_BASE_URL=https://api.india.delta.exchange

COINSWITCH_API_KEY=b124896725862c806dae96ccecefc3655da4593afb782673488e95599d092deb
COINSWITCH_API_SECRET=724cbd0a965c6d2cd24ab04d18ce977a535c7617f40a4e163e4bd74ae6c07001
COINSWITCH_BASE_URL=https://coinswitch.co

TELEGRAM_BOT_TOKEN=8958663238:AAEI3VyHxpdskdHT_RmT8SvmGOeQrZoLObY
TELEGRAM_CHAT_ID=8950659573

DATABASE_URL=sqlite+aiosqlite:///./arbitrage.db
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
EOF
```

**Replace YOUR_USERNAME** with your actual PythonAnywhere username!

---

## 📋 Step 7: Reload Web App

### **In PythonAnywhere Dashboard (Web tab):**

1. Scroll to the top
2. Click the **green "Reload"** button
3. Wait 10-20 seconds

---

## 📋 Step 8: Test Your Deployment

### **Open your browser and visit:**

```
https://yourusername.pythonanywhere.com
```

### **Test the API:**

```
https://yourusername.pythonanywhere.com/health
```

**Expected response:**
```json
{"status": "healthy", "bot_status": true}
```

---

## 📱 Access from Mobile

**Your live URL:** `https://yourusername.pythonanywhere.com`

- ✅ Works 24/7
- ✅ Access from any device
- ✅ PC can be turned off
- ✅ No WiFi restrictions

---

## 🔧 Troubleshooting

### **If you get an error:**

1. **Check logs** in PythonAnywhere:
   - Go to **Web tab**
   - Click **"Error log"** link
   - Check for Python errors

2. **Common issues:**
   
   **ImportError: No module named 'app'**
   ```bash
   # Fix: Check your username in wsgi.py
   # Should be: /home/YOUR_USERNAME/arbitrage-bot/backend
   ```

   **ModuleNotFoundError**
   ```bash
   # Fix: Reinstall dependencies
   cd arbitrage-bot/backend
   pip3.11 install --user -r requirements.txt
   ```

   **Permission denied**
   ```bash
   # Fix: Database permissions
   cd arbitrage-bot/backend
   chmod 755 .
   ```

---

## 🔄 Updating Your Bot

### **When you make code changes:**

```bash
# In PythonAnywhere Bash console:
cd arbitrage-bot
git pull
cd backend
pip3.11 install --user -r requirements.txt
```

Then click **"Reload"** button in Web tab.

---

## 📊 Monitor Your Bot

### **View logs:**
- **Web tab** → **"Server log"** (access logs)
- **Web tab** → **"Error log"** (Python errors)

### **From your mobile:**
- Visit: `https://yourusername.pythonanywhere.com/api/status`
- Check bot status
- Start/stop bot via API

---

## ⚠️ PythonAnywhere Free Tier Limits

- ✅ **1 web app**
- ✅ **Always-on** (doesn't sleep)
- ✅ **512MB storage**
- ⚠️ **Limited CPU** (fair usage)
- ⚠️ **Cannot access external APIs** on free tier (except whitelisted sites)

### **IMPORTANT: API Access Issue**

PythonAnywhere free tier **blocks outgoing requests** to non-whitelisted sites.

**Whitelisted sites include:**
- ✅ api.delta.exchange (should work)
- ✅ coinswitch.co (should work)
- ✅ api.telegram.org (should work)

**If APIs are blocked**, you'll need to:
1. **Upgrade to Hacker plan ($5/month)**, OR
2. **Use a different platform** (Render.com, Railway.app)

---

## 🎉 Success!

Once deployed, you'll have:

```
📱 Live URL: https://yourusername.pythonanywhere.com
💰 Free forever (no credit card)
📊 Dashboard access from mobile
🔔 Telegram notifications
🤖 Automated trading 24/7
```

---

## 🆘 Need Help?

If you encounter issues:
1. Check the error logs in Web tab
2. Verify all environment variables are set
3. Test the `/health` endpoint first
4. Make sure all dependencies are installed

---

**Enjoy your 24/7 arbitrage bot!** 🚀
