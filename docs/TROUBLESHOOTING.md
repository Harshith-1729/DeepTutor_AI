# Troubleshooting DeepTutor.AI

## Common Issues & Solutions

---

## Connection & Setup

### "Could not reach Ollama at 127.0.0.1:11434"

**Problem:** App shows connection error when you start it.

**Causes & Fixes:**
1. **Ollama not running**
   ```bash
   # Start Ollama (in another terminal)
   ollama serve
   ```
   Or open the Ollama macOS app.

2. **Wrong host address**
   ```bash
   # Check OLLAMA_HOST environment variable
   echo $OLLAMA_HOST
   # Should be http://127.0.0.1:11434 (local) or your server IP (cloud)
   ```

3. **Firewall blocking port 11434**
   ```bash
   # Allow port in firewall
   sudo ufw allow 11434
   ```

---

## Models

### "Model not installed" Warning

**Problem:** App says "`qwen2.5:7b` is not installed"

**Fix:**
```bash
ollama pull qwen2.5:7b
```

Download takes ~15-20 min (4.7GB). Wait for it to complete.

### "Reading a photo needs a vision model"

**Problem:** Can't upload images for photo problems.

**Fix:**
```bash
ollama pull qwen2.5vl:7b
```

Download takes ~20-25 min (6.0GB). Vision model is only used for photos, so it's optional.

### Model is slow or keeps timing out

**Causes & Fixes:**

1. **Model too large for your computer**
   - Your RAM is insufficient
   - Solution: Use smaller model
     ```bash
     # Try 7B model (if using 14B)
     export TUTOR_MODEL="qwen2.5:7b"
     ```

2. **Running on CPU (no GPU)**
   - Solution: Install GPU drivers
     ```bash
     # macOS: Come with Metal support built-in
     # Linux: Install CUDA or ROCm drivers
     # Windows: Install NVIDIA CUDA toolkit
     ```

3. **Disk I/O is slow**
   - Models are large, cached to disk
   - Solution: Ensure Ollama folder has fast storage

---

## Features Not Working

### Chat isn't responding / appears stuck

**Fixes:**
1. Refresh the browser
2. Restart Streamlit: Ctrl+C, then `streamlit run app.py`
3. Check Ollama is still running: `ps aux | grep ollama`

### Web search not working

**Problem:** "Search failed" message appears.

**Causes:**
- No internet connection
- DuckDuckGo temporarily down
- Too many requests (rate limiting)

**Fixes:**
- Toggle "Search the web" OFF in sidebar to work offline
- Try again in a few minutes
- Check your internet connection

### Practice problems don't generate

**Problem:** "Could not generate problems" error.

**Causes & Fixes:**
1. **Topic outside selected subject**
   - Pick a topic within your subject (Math, Science, etc.)
   - App now validates and shows warnings

2. **Model too slow**
   - Generation times out
   - Try offline (turn off web search)
   - Or try smaller problem count (3 instead of 5)

3. **Model can't use structured outputs**
   - Some models don't support JSON schema
   - Switch to `TUTOR_MODEL="qwen2.5:7b"` or larger

### Grading incorrect or too harsh

**Known limitations:**
- Small models (7B) can make grading mistakes
- Upgrade to larger model if available:
  ```bash
  export TUTOR_MODEL="qwen2.5:14b"
  ```

---

## Performance & Resources

### App is very slow

**Checklist:**
- [ ] Ollama server still running?
- [ ] Running on CPU only? (install GPU drivers)
- [ ] Model is large? (try 7B instead of 14B)
- [ ] Machine has RAM available? (8GB recommended, 16GB for 14B)
- [ ] Using web search? (turn off for faster responses)

### Out of memory ("OOM") errors

**Causes:**
- Model too large for your RAM
- Too many browser tabs open
- Other apps consuming memory

**Fixes:**
1. Close other apps
2. Restart Ollama: 
   ```bash
   pkill ollama
   ollama serve
   ```
3. Use smaller model:
   ```bash
   export TUTOR_MODEL="qwen2.5:7b"
   ```

---

## Data & Progress

### Progress not saving

**Problem:** Concept scores reset when you refresh.

**Causes & Fixes:**
1. **Check data folder exists and is writable**
   ```bash
   ls -la data/
   chmod 666 data/progress.json
   ```

2. **Running in read-only environment** (cloud)
   - Progress data stored locally only
   - Not synced across devices
   - Cloud deployments can't persist user data

3. **data/ folder is .gitignored** (won't upload)
   - This is intentional (privacy)
   - Each user keeps their own progress locally

### Want to export progress?

**Manual export:**
```bash
# Copy progress file
cp data/progress.json ~/Desktop/my_progress_backup.json
```

**Format:** JSON with structure:
```json
{
  "subject_name": {
    "concept_name": {"correct": 3, "attempts": 5}
  }
}
```

---

## Installation Issues

### "ModuleNotFoundError: No module named 'X'"

**Problem:** Missing dependency.

**Fix:**
```bash
# Activate venv
source .venv/bin/activate

# Reinstall all dependencies
pip install -r requirements.txt
```

### "StreamlitAPIException" on startup

**Problem:** Random Streamlit error.

**Fix:**
```bash
# Clear cache and restart
rm -rf ~/.streamlit/cache
streamlit run app.py
```

### "python: command not found"

**Problem:** Python not in PATH.

**Fix:**
```bash
# Use python3 explicitly
python3 -m venv .venv
source .venv/bin/activate
python3 -m streamlit run app.py
```

---

## Deployment Issues

### Streamlit Cloud app shows "Connection refused"

**Problem:** Frontend can't reach Ollama backend.

**Causes & Fixes:**
1. **OLLAMA_HOST in secrets is wrong**
   - Go to app settings → Secrets
   - Double-check IP address
   - Test: `curl http://YOUR_IP:11434/api/tags`

2. **Firewall blocks incoming connections**
   ```bash
   # SSH to Ollama server
   ssh root@YOUR_IP
   
   # Allow port
   sudo ufw allow 11434
   ```

3. **Ollama server crashed**
   ```bash
   # Restart
   pkill ollama
   nohup ollama serve > /var/log/ollama.log 2>&1 &
   ```

### "DigitalOcean droplet keeps running out of space"

**Cause:** Models take ~12GB total.

**Fix:**
```bash
# SSH to droplet
ssh root@YOUR_IP

# Check space
df -h

# Clean orphaned images (careful!)
ollama list
# Delete unused models:
ollama rm model-name
```

---

## Still Stuck?

1. **Check existing issues:** https://github.com/YOUR_USERNAME/DeepTutor-AI/issues
2. **Search Discussions:** https://github.com/YOUR_USERNAME/DeepTutor-AI/discussions
3. **Open new issue:** Include error message, steps to reproduce, OS/Python version
4. **Email:** your-email@example.com

**Please share:**
- Error message (full text)
- Steps you took
- Your OS & Python version
- Output of `ollama list`

---

**Happy learning!** 🚀

