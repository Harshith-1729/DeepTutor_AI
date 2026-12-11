# Deployment Guide for DeepTutor.AI

## Quick Deploy (Recommended: Streamlit Cloud + DigitalOcean)

### Total Cost: $5-12/month | Setup Time: 30 minutes

---

## Step 1: Push to GitHub

```bash
cd /Users/harisri/PycharmProjects/PythonProject

# Initialize git (if not already done)
git init
git config user.email "your-email@example.com"
git config user.name "Your Name"

# Add all files
git add .
git commit -m "Initial commit: DeepTutor.AI"

# Create repo on GitHub at https://github.com/new
# Then push:
git remote add origin https://github.com/YOUR_USERNAME/DeepTutor-AI.git
git branch -M main
git push -u origin main
```

---

## Step 2: Deploy Frontend to Streamlit Cloud (FREE)

1. Go to **https://share.streamlit.io**
2. Sign in with GitHub account
3. Click **"New app"**
4. Fill in:
   - **Repository:** `YOUR_USERNAME/DeepTutor-AI`
   - **Branch:** `main`
   - **Main file path:** `app.py`
5. Click **"Deploy"**
6. Wait 1-2 minutes

Your app is now live at: **https://YOUR_USERNAME-deeptutor-ai.streamlit.app**

---

## Step 3: Host Ollama Backend ($5-12/month)

### Option A: DigitalOcean Droplet (Recommended)

```bash
# 1. Create droplet at https://cloud.digitalocean.com
#    - Ubuntu 22.04
#    - Basic plan ($5-12/mo)
#    - Copy your SSH key or create new one

# 2. SSH into droplet
ssh root@your-droplet-ip

# 3. Install Ollama
curl https://ollama.ai/install.sh | sh

# 4. Pull models (best effort for 30 mins)
ollama pull qwen2.5:7b
ollama pull qwen2.5vl:7b

# 5. Start Ollama in background
nohup ollama serve > /var/log/ollama.log 2>&1 &

# 6. Allow port 11434 through firewall
ufw allow 11434

# 7. Test from your local machine
curl http://YOUR_DROPLET_IP:11434/api/tags
```

### Option B: AWS EC2, GCP Compute, or Azure VM

Similar setup to DigitalOcean. Cost: $5-30/mo depending on instance size.

---

## Step 4: Connect Backend to Frontend

1. Go to your Streamlit Cloud app
2. Click **⚙️ Settings** (top-right)
3. Click **"Secrets"**
4. Add these secrets:

```toml
OLLAMA_HOST = "https://ollama.example.com"
OLLAMA_TOKEN = "a-random-long-bearer-token"
DATABASE_URL = "postgresql://deeptutor:password@postgres-host:5432/deeptutor"
TUTOR_MODEL = "qwen2.5:7b"
TUTOR_VISION_MODEL = "qwen2.5vl:7b"
```

5. Click "Save"
6. App will auto-redeploy

---

## Production Checklist

- [ ] `.streamlit/config.toml` updated for production
- [ ] `.gitignore` prevents secrets from being committed
- [ ] GitHub repo created and code pushed
- [ ] Streamlit Cloud app deployed
- [ ] Ollama server hosted on DigitalOcean (or equivalent)
- [ ] Secrets configured in Streamlit Cloud
- [ ] Test all features end-to-end
- [ ] Share app URL with users

---

## Monitoring & Maintenance

**Streamlit Cloud:**
- Auto-scales, no config needed
- Check logs: App dashboard → Logs

**Ollama Server:**
```bash
# SSH into droplet
ssh root@YOUR_DROPLET_IP

# Check Ollama status
ps aux | grep ollama

# View logs
tail -f /var/log/ollama.log

# Restart if needed
pkill ollama
nohup ollama serve > /var/log/ollama.log 2>&1 &
```

**Student Data:**
- Progress stored in `data/progress.json` on client's system
- No server-side storage (stays private)

---

## Cost Breakdown

| Service | Cost |
|---------|------|
| Streamlit Cloud | Free (up to 3 public apps) |
| DigitalOcean Droplet | $5-12/mo |
| Domain (optional) | $12+/yr |
| **Total** | **~$5-12/mo** |

---

## Alternative: Railway.app (All-in-One)

If you prefer everything in one place:

```bash
# Install Railway CLI
npm install -g @railway/cli

# Deploy
cd /Users/harisri/PycharmProjects/PythonProject
railway up
```

Cost: ~$5/mo | Setup: 10 min | Limitation: Ollama may timeout on free tier

---

## Troubleshooting

**"Could not reach Ollama"**
- Check droplet IP is correct in secrets
- Verify Ollama is running: `ps aux | grep ollama`
- Check firewall allows port 11434: `ufw status`

**Models not installed**
- SSH into droplet: `ssh root@YOUR_IP`
- Check installed: `ollama list`
- Pull missing: `ollama pull qwen2.5:7b`

**Streamlit app slow**
- Check Ollama logs: `tail -f /var/log/ollama.log`
- Verify droplet resource usage
- Consider larger instance if consistently CPU-bound

---

**Questions?** Open an issue on GitHub!

