# Security Policy for DeepTutor.AI

We take security seriously. This document explains our approach and what to know before using DeepTutor.AI.

---

## Data & Privacy

### What Data is Collected?

**✅ Collected Locally:**
- Student progress: Stored in `data/progress.json` on your device
- Problem responses: Stored in session (RAM, not persisted)
- Chat history: Stored in session only

**❌ NOT Sent to Cloud:**
- Student names or personal info
- Progress/grades/answers
- Photos uploaded for analysis
- Chat conversations

**⚠️ Only Sent to:**
- Ollama server (your local/school server only)
- DuckDuckGo (if "Search the web" is enabled)

### Privacy Guarantees

- ✅ No data stored on our servers
- ✅ No API keys, no authentication required
- ✅ No account creation needed
- ✅ No advertising or tracking
- ✅ No sharing with third parties
- ✅ All data stays on your device/network

### For Cloud Deployments (Streamlit Cloud + DigitalOcean)

When you deploy publicly:
- Streamlit Cloud: Handles zero state (doesn't persist user data)
- DigitalOcean: You control (add HTTPS, firewall, etc.)
- Student data: Stored locally on student's browser, synced to your server only if you set it up

---

## Code Security

### Python Code Execution

`run_python` tool (used for math calculations) has safeguards:

**AST Security Scan (Before Execution):**
- ❌ Blocks: `import os`, `import sys`, `open()`, `exec()`, `eval()`, `__import__`
- ❌ Blocks: Dunder attributes (`.__init__`, `.__dict__`)
- ✅ Allows: `sympy`, `numpy`, `math`, `statistics`, `json`

**Execution Limits:**
- Runs in separate subprocess
- 20-second timeout (prevents infinite loops)
- Output truncated at 6000 chars (prevents DOS)

**This is NOT a sandbox** — it's a guard rail for a self-hosted tool:
- ✅ Safe for trusted teachers/students
- ❌ Not safe if exposed to untrusted users
- ⚠️ Don't expose to public internet without additional controls

**If you need true sandboxing:**
- Run in Docker container
- Use AWS Lambda
- Use `nsjail` or similar

---

## Model Safety

### AI Model Limitations

Qwen2.5 models are:
- ✅ Instruction-following (follow teacher/student prompts)
- ✅ Safe-trained (refuse harmful requests)
- ⚠️ Not perfect (can make up facts, hallucinate)
- ⚠️ Can be fooled (prompt injection attempts)

### What AI Can't Do

- ❌ Will not write malware or exploits
- ❌ Will not generate illegal content
- ❌ Will not discriminate a protected classes
- ❌ Will not bypass its safety training (attempt will fail or ignore)

### What AI Might Do

- ⚠️ Produce incorrect math/science (that's why we have SymPy checks)
- ⚠️ Hallucinate references or "facts" (that's why we have web search)
- ⚠️ Be confidently wrong (double-check important answers)

**Mitigation:**
- Always verify AI output independently
- Use "Search the web" for facts
- Use Python tools for math (don't trust symbolic work)
- Don't rely on AI for medical/legal advice

---

## Reporting Security Issues

### Found a Vulnerability?

**Do NOT open a public issue.** Instead:

1. Email: [your-security-email@example.com](mailto:your-security-email@example.com)
2. Include:
   - Vulnerability description
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if you have one)
3. Allow 48 hours for response

### What Happens Next?

1. We acknowledge receipt
2. We investigate and confirm
3. We develop a fix
4. We release patched version
5. We credit you (if you want)
6. You can then disclose publicly

---

## Dependencies & Supply Chain

### Dependency Policy

We use:
- ✅ Well-maintained popular packages (Streamlit, Ollama, SymPy, NumPy)
- ✅ Pinned versions in `requirements.txt` (reproducible builds)
- ⚠️ Regular updates (check for security patches monthly)

### Check for Vulnerabilities

```bash
# Install safety tool
pip install safety

# Check dependencies
safety check
```

### Deprecated Packages

- ❌ DO NOT use `st.components.v1` (deprecated, disabled by us)
- ✅ DO use `st.components.v2.component()` (if custom components needed)
- ❌ DO NOT pickle untrusted data
- ⚠️ Be wary of user-provided code execution

---

## Deployment Security (For Public Instances)

### If You Deploy to Internet

You're responsible for:

1. **HTTPS/TLS**
   ```bash
   # Use something like letsencrypt
   certbot certonly --standalone -d yourdomain.com
   # Configure reverse proxy (nginx, Apache) to serve HTTPS
   ```

2. **Authentication & Access Control**
   - Add login (Streamlit Cloud has built-in auth)
   - Restrict to your organization only
   - Use strong passwords

3. **Firewall**
   ```bash
   # Only allow necessary ports
   sudo ufw default deny incoming
   sudo ufw allow 22/tcp   # SSH
   sudo ufw allow 80/tcp   # HTTP
   sudo ufw allow 443/tcp  # HTTPS
   sudo ufw allow 11434/tcp # Ollama (only from app server)
   ```

4. **Rate Limiting**
   - Limit API calls (prevent DOS)
   - Throttle model inference requests
   - Monitor resource usage

5. **Monitoring & Logging**
   - Enable audit logs
   - Monitor disk/CPU/memory
   - Set up alerting for anomalies

6. **Regular Updates**
   ```bash
   # Keep dependencies updated
   pip install --upgrade pip
   pip list --outdated
   pip install --upgrade -r requirements.txt
   ```

7. **Backups**
   - Back up `data/` directory regularly
   - Test restore procedures
   - Keep offsite backups

### Streamlit Cloud Specifics

- ✅ HTTPS auto-enabled
- ✅ DDoS protection included
- ✅ Secrets manager built-in (don't commit .env files)
- ⚠️ Rate limiting applies
- ⚠️ Scale limits (check docs)

---

## Student Data Security (For Schools)

### FERPA Compliance (US)

If you store student data:
- ✅ Keep locally, don't upload
- ✅ Encrypt at rest (if centralized storage)
- ✅ Limit access to teachers only
- ✅ Have data retention policy
- ⚠️ Consult school's legal team

### GDPR Compliance (Europe)

If you collect EU student data:
- ✅ Explicit consent from parents/guardians
- ✅ Clear privacy policy
- ✅ Data retention limits (auto-delete after X days)
- ✅ Right to delete on request
- ⚠️ Consult GDPR expert

### General Best Practices

- ✅ Collect only what you need
- ✅ Anonymize data if possible
- ✅ Use role-based access (teachers → students only)
- ✅ Log access / audit trail
- ✅ Encrypt in transit (HTTPS) & at rest

---

## Security Checklist

**Before Deploying:**

- [ ] Review this Security Policy
- [ ] Change default credentials (if any)
- [ ] Enable HTTPS for web app
- [ ] Restrict network access (firewall)
- [ ] Set up access logs
- [ ] Back up data regularly
- [ ] Test incident response (e.g., ransomware scenario)
- [ ] Brief users/students on password hygiene
- [ ] Review dependencies for vulnerabilities (`pip install safety`)
- [ ] Document security procedures

**Ongoing:**

- [ ] Monthly: Check for dependency updates
- [ ] Monthly: Review access logs
- [ ] Quarterly: Security audit
- [ ] Annually: penetration test (optional)
- [ ] Always: Keep Ollama/Python updated

---

## Support & Questions

- **Security issue?** Email [your-security-email@example.com](mailto:your-security-email@example.com)
- **General question?** Open an issue on GitHub
- **Suggestions?** Start a Discussion

---

**Thank you for helping keep DeepTutor safe!** 🔐

