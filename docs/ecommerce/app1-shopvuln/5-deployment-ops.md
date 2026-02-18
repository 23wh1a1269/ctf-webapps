# ShopVuln - Deployment & Operations Guide

This guide covers how to deploy, run, reset, and maintain ShopVuln for CTF events.

---

## System Requirements

### Minimum Specifications
- **OS:** Ubuntu 22.04 LTS (or compatible Linux)
- **RAM:** 2GB
- **Disk:** 20GB
- **CPU:** 2 cores
- **Python:** 3.10 or higher

### Recommended for Multi-Team CTF
- **RAM:** 4GB
- **Disk:** 40GB
- **CPU:** 4 cores
- **Network:** 100 Mbps

---

## Installation Guide

### Option 1: VM Image (Recommended)

**For Trainers/Organizers:**

1. Download the ShopVuln VM image (`.ova` file)

2. Import into VirtualBox:
   - Open VirtualBox
   - File → Import Appliance
   - Select the `.ova` file
   - Click Import

3. Start the VM

4. Login credentials:
   - Username: `ctfuser`
   - Password: `ctf2024`

5. The application is pre-installed at:
```
   /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln
```

6. Start the application (see "Starting the Application" below)

---

### Option 2: Manual Installation

**Prerequisites:**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv git -y
```

**Step 1: Clone Repository**
```bash
cd ~
git clone https://github.com/YOUR_USERNAME/ctf-webapps.git
cd ctf-webapps/ecommerce/app1-shopvuln
```

**Step 2: Create Virtual Environment**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Step 3: Install Dependencies**
```bash
pip install -r requirements.txt
```

**Step 4: Initialize Database**
```bash
python3 seed.py
```

**Step 5: Verify Installation**
```bash
python3 run.py
```

Navigate to `http://localhost:5001` - you should see the homepage.

---

## Starting the Application

### Method 1: Manual Start (Development)
```bash
cd /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln
source venv/bin/activate
python3 run.py
```

**Output:**
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5001
 * Running on http://10.0.2.15:5001
```

**To stop:** Press `Ctrl+C`

---

### Method 2: Systemd Service (Production)

**Create Service File:**
```bash
sudo nano /etc/systemd/system/shopvuln.service
```

**Service Configuration:**
```ini
[Unit]
Description=ShopVuln CTF Application
After=network.target

[Service]
Type=simple
User=ctfuser
WorkingDirectory=/home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln
Environment="PATH=/home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln/venv/bin"
ExecStart=/home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln/venv/bin/python3 run.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Enable and Start Service:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable shopvuln.service
sudo systemctl start shopvuln.service
```

**Check Status:**
```bash
sudo systemctl status shopvuln.service
```

**View Logs:**
```bash
sudo journalctl -u shopvuln.service -f
```

**Stop Service:**
```bash
sudo systemctl stop shopvuln.service
```

---

## Application Configuration

### Environment Variables

Create a `.env` file in the app directory:
```bash
cd /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln
nano .env
```

**Example `.env` file:**
```env
# Flask Configuration
FLASK_SECRET_KEY=supersecretkey123
FLASK_DEBUG=True
FLASK_PORT=5001

# CTF Flags (customize per event)
FLAG_SQLI_LOGIN=CTF{sql1_byp4ss_l0g1n}
FLAG_SQLI_SEARCH=CTF{s3arch_1nj3ct10n}
FLAG_XSS_STORED=CTF{st0r3d_xss_r3v34l}
FLAG_IDOR_ORDERS=CTF{1d0r_0rd3r_acc3ss}
FLAG_ADMIN_PANEL=CTF{4dm1n_p4n3l_unl0ck3d}
FLAG_PATH_TRAVERSAL=CTF{p4th_tr4v3rs4l_f1l3_r34d}
```

### Customizing Flags

**Before each CTF event, regenerate flags:**
```bash
cd /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln

# Generate random flags
python3 << EOF
import secrets
flags = {
    'SQLI_LOGIN': f"CTF{{sqli_{secrets.token_hex(4)}}}",
    'SQLI_SEARCH': f"CTF{{search_{secrets.token_hex(4)}}}",
    'XSS_STORED': f"CTF{{xss_{secrets.token_hex(4)}}}",
    'IDOR_ORDERS': f"CTF{{idor_{secrets.token_hex(4)}}}",
    'ADMIN_PANEL': f"CTF{{admin_{secrets.token_hex(4)}}}",
    'PATH_TRAVERSAL': f"CTF{{path_{secrets.token_hex(4)}}}"
}
for k, v in flags.items():
    print(f"FLAG_{k}={v}")
EOF
```

Copy output to `.env` file.

---

## Resetting the Application

### Quick Reset (Between CTF Sessions)

**Method 1: Using reset.sh script**
```bash
cd /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln
./reset.sh
```

**What it does:**
1. Deletes `instance/shop.db`
2. Recreates database with fresh schema
3. Seeds with default data and flags

**Output:**
```
Resetting ShopVuln database...
✅ Database seeded successfully!
Done! App is ready for a fresh CTF session.
```

---

**Method 2: Manual reset**
```bash
cd /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln
rm -f instance/shop.db
source venv/bin/activate
python3 seed.py
```

---

### Full Reset (Complete Reinstall)
```bash
cd /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln

# Remove everything
rm -rf venv instance/shop.db app/static/avatars/* app/static/files/*

# Reinstall
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Recreate database
python3 seed.py

# Recreate file structure
mkdir -p app/static/files app/static/avatars
echo "CTF{p4th_tr4v3rs4l_f1l3_r34d}" > app/static/files/secret.txt
echo "This is a sample product manual." > app/static/files/manual.txt
```

---

## Multi-Team Deployment

### Option 1: Multiple VM Instances

**For 5 teams, create 5 separate VMs:**

1. Clone base VM 5 times in VirtualBox
2. Rename each: `ShopVuln-Team1`, `ShopVuln-Team2`, etc.
3. Start all VMs
4. Each team gets their own isolated instance
5. Customize flags per team to prevent sharing

**Network Setup:**
- Use Host-Only Adapter
- Assign static IPs: 192.168.56.101-105
- Teams access via: `http://192.168.56.101:5001`

---

### Option 2: Single Server, Multiple Ports

**Run multiple instances on different ports:**

**Team 1:**
```bash
cd /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln-team1
# Modify run.py: port=5001
python3 run.py
```

**Team 2:**
```bash
cd /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln-team2
# Modify run.py: port=5002
python3 run.py
```

**Access:**
- Team 1: `http://server-ip:5001`
- Team 2: `http://server-ip:5002`

---

### Option 3: Docker Containers (Advanced)

**Create Dockerfile:**
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN python3 seed.py

EXPOSE 5001
CMD ["python3", "run.py"]
```

**Build and run:**
```bash
docker build -t shopvuln .
docker run -d -p 5001:5001 --name shopvuln-team1 shopvuln
docker run -d -p 5002:5001 --name shopvuln-team2 shopvuln
```

---

## Monitoring and Maintenance

### Checking Application Status
```bash
# If using systemd
sudo systemctl status shopvuln.service

# If running manually
ps aux | grep python3

# Check if port is open
netstat -tulpn | grep 5001
```

### Viewing Logs
```bash
# Systemd service logs
sudo journalctl -u shopvuln.service -f

# Manual run logs
# Check terminal where python3 run.py is running
```

### Common Log Entries

**Normal operations:**
```
127.0.0.1 - - [18/Feb/2026 10:30:15] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [18/Feb/2026 10:30:20] "POST /login HTTP/1.1" 302 -
```

**SQL Injection attempts:**
```
127.0.0.1 - - [18/Feb/2026 10:35:10] "POST /login HTTP/1.1" 200 -
# Check for unusual query patterns in DB
```

---

## Backup and Restore

### Backup Database
```bash
cd /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln
cp instance/shop.db instance/shop_backup_$(date +%Y%m%d_%H%M%S).db
```

### Restore Database
```bash
cd /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln
cp instance/shop_backup_20260218_103000.db instance/shop.db

# Restart application
sudo systemctl restart shopvuln.service
```

---

## Troubleshooting

### Issue: Application won't start

**Symptom:** `python3 run.py` fails

**Check:**
1. Virtual environment activated?
```bash
   source venv/bin/activate
```

2. Dependencies installed?
```bash
   pip install -r requirements.txt
```

3. Database exists?
```bash
   ls instance/shop.db
   # If missing, run: python3 seed.py
```

4. Port already in use?
```bash
   netstat -tulpn | grep 5001
   # Kill existing process or change port
```

---

### Issue: Database errors

**Symptom:** SQL errors in logs

**Fix:**
```bash
cd /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln
rm -f instance/shop.db
python3 seed.py
```

---

### Issue: Can't access from other machines

**Check:**
1. Application bound to `0.0.0.0`, not `127.0.0.1`
```python
   # In run.py
   app.run(host="0.0.0.0", port=5001)
```

2. Firewall allows port 5001
```bash
   sudo ufw allow 5001
```

3. VM network adapter is Bridged or Host-Only (not NAT)

---

### Issue: SQLi login not working

**Symptom:** Injection payloads don't work

**Fix:**
Passwords must be plaintext, not MD5. Run this:
```bash
cd /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln
python3 << EOF
import sqlite3
db = sqlite3.connect('instance/shop.db')
db.execute("UPDATE users SET password = 'admin123' WHERE username = 'admin'")
db.execute("UPDATE users SET password = 'alice123' WHERE username = 'alice'")
db.execute("UPDATE users SET password = 'bob123' WHERE username = 'bob'")
db.execute("UPDATE users SET password = 'charlie123' WHERE username = 'charlie'")
db.commit()
print("Passwords fixed!")
EOF
```

---

### Issue: File upload not working

**Check permissions:**
```bash
cd /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln
chmod 777 app/static/avatars
```

---

## Security Notes for Trainers

### ⚠️ DO NOT use this application in production

ShopVuln is **intentionally vulnerable**. Never deploy on:
- Public internet
- Corporate networks
- Production environments

### Safe Deployment Checklist

- ✅ Isolated network (lab/VM network)
- ✅ No internet access from app
- ✅ Firewall rules restricting access
- ✅ Unique flags per event
- ✅ Fresh database before each session
- ✅ Monitoring enabled
- ✅ Backups taken

---

## CTF Event Checklist

### 1 Week Before Event
- [ ] Test all 17 vulnerabilities work
- [ ] Generate unique flags
- [ ] Update `.env` file with new flags
- [ ] Backup working database
- [ ] Prepare VM snapshots
- [ ] Test multi-team setup if needed

### 1 Day Before Event
- [ ] Reset database: `./reset.sh`
- [ ] Verify all services start
- [ ] Test network connectivity
- [ ] Prepare hint cards
- [ ] Brief staff on common issues

### During Event
- [ ] Monitor logs for issues
- [ ] Reset database between rounds
- [ ] Assist with technical issues
- [ ] Track flag submissions
- [ ] Watch for cheating (flag sharing)

### After Event
- [ ] Collect feedback
- [ ] Review logs for missed vulnerabilities
- [ ] Update documentation
- [ ] Archive event data
- [ ] Reset for next use

---

## Performance Tuning

### For Large Events (50+ participants)

**1. Use Gunicorn instead of Flask dev server:**
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5001 'app:create_app()'
```

**2. Enable SQLite optimizations:**
```python
# In db.py
db.execute("PRAGMA journal_mode=WAL")
db.execute("PRAGMA synchronous=NORMAL")
```

**3. Increase system limits:**
```bash
# /etc/security/limits.conf
ctfuser soft nofile 4096
ctfuser hard nofile 8192
```

---

## Quick Reference Commands
```bash
# Start application
cd /home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln
source venv/bin/activate
python3 run.py

# Reset database
./reset.sh

# View logs
sudo journalctl -u shopvuln.service -f

# Check status
sudo systemctl status shopvuln.service

# Restart service
sudo systemctl restart shopvuln.service

# Access from browser
http://localhost:5001
```

---

## Support and Contact

For issues or questions during deployment:

1. Check this documentation first
2. Review logs for error messages
3. Verify all prerequisites are met
4. Check GitHub repository issues
5. Contact: `ctf-support@example.com`

---

## Appendix: Default Credentials

### User Accounts (After seed.py)

| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | admin |
| alice | alice123 | user |
| bob | bob123 | user |
| charlie | charlie123 | user |

### Discount Codes

| Code | Discount |
|------|----------|
| SAVE10 | 10% |
| HALFOFF | 50% |
| FREESHIP | 5% |

### CTF Flags (Default)

| Vulnerability | Flag |
|---------------|------|
| SQLi Login | `CTF{sql1_byp4ss_l0g1n}` |
| SQLi Search | `CTF{s3arch_1nj3ct10n}` |
| Stored XSS | `CTF{st0r3d_xss_r3v34l}` |
| IDOR Orders | `CTF{1d0r_0rd3r_acc3ss}` |
| Admin Panel | `CTF{4dm1n_p4n3l_unl0ck3d}` |
| Path Traversal | `CTF{p4th_tr4v3rs4l_f1l3_r34d}` |

---

**END OF DEPLOYMENT GUIDE**