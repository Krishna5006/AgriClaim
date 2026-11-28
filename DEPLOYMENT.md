# AgriClaim Deployment Guide

This guide covers deployment scenarios for AgriClaim.

## 🐳 Docker Deployment (Recommended)

### Prerequisites

- Docker 20.10+ installed
- Docker Compose v2.0+ installed
- 2GB free disk space
- 1GB free RAM

### Production Deployment

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Krishna5006/AgriClaim.git
   cd AgriClaim
   ```

2. **Configure environment (optional for Live AI mode):**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys if using Live AI mode
   ```

3. **Build and start:**
   ```bash
   docker compose up -d --build
   ```

4. **Verify health:**
   ```bash
   # Wait 60 seconds for containers to be healthy
   curl http://localhost/api/health
   ```

5. **Access the application:**
   - Frontend: http://localhost
   - API Docs: Access backend directly on port 8000 (not exposed by default)

### Stopping the Application

```bash
docker compose down
```

### Removing All Data

```bash
docker compose down -v  # WARNING: Deletes all incidents and evidence
```

### Viewing Logs

```bash
# All containers
docker compose logs -f

# Backend only
docker compose logs -f backend

# Frontend only
docker compose logs -f frontend
```

### Updating to Latest Version

```bash
git pull origin main
docker compose down
docker compose up -d --build
```

---

## 🌐 Cloud Deployment

### AWS EC2 Deployment

1. **Launch EC2 instance:**
   - AMI: Amazon Linux 2 or Ubuntu 22.04
   - Instance type: t3.small (minimum)
   - Security group: Open port 80 (HTTP) and 22 (SSH)

2. **Connect and install Docker:**
   ```bash
   ssh -i your-key.pem ec2-user@your-instance-ip
   
   # Install Docker
   sudo yum update -y
   sudo yum install docker -y
   sudo service docker start
   sudo usermod -a -G docker ec2-user
   
   # Install Docker Compose
   sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
   sudo chmod +x /usr/local/bin/docker-compose
   
   # Log out and back in for group changes
   ```

3. **Deploy application:**
   ```bash
   git clone https://github.com/Krishna5006/AgriClaim.git
   cd AgriClaim
   
   # Optional: Configure .env for Live AI mode
   cp .env.example .env
   nano .env
   
   # Start
   docker compose up -d --build
   ```

4. **Access:** http://your-instance-public-ip

### Azure Container Instances

1. **Create resource group:**
   ```bash
   az group create --name agriclaim-rg --location eastus
   ```

2. **Deploy containers:**
   ```bash
   # Build images locally first
   docker compose build
   
   # Tag and push to Azure Container Registry (or Docker Hub)
   # Then deploy using Azure Container Instances
   ```

### Google Cloud Run

Google Cloud Run works well for the backend. The frontend should be served from Cloud Storage + CDN.

---

## 🔧 Manual Deployment (Without Docker)

### Backend Deployment

1. **Install Python 3.11+:**
   ```bash
   python3 --version  # Verify 3.11+
   ```

2. **Set up virtual environment:**
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment:**
   ```bash
   cp ../.env.example ../.env
   # Edit .env as needed
   ```

5. **Run server:**
   ```bash
   # Development
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   
   # Production (use Gunicorn with Uvicorn workers)
   gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
   ```

### Frontend Deployment

1. **Install Node.js 18+:**
   ```bash
   node --version  # Verify 18+
   npm --version
   ```

2. **Install dependencies:**
   ```bash
   cd frontend
   npm install
   ```

3. **Build for production:**
   ```bash
   npm run build
   ```

4. **Serve with Nginx:**
   ```bash
   sudo cp nginx.conf /etc/nginx/sites-available/agriclaim
   sudo ln -s /etc/nginx/sites-available/agriclaim /etc/nginx/sites-enabled/
   sudo cp -r dist/* /var/www/agriclaim/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

---

## 🔒 Production Security Checklist

Before deploying to production:

- [ ] Change `SECRET_KEY` in `.env` to a strong random value
- [ ] Set `APP_ENV=production` in `.env`
- [ ] Configure `FRONTEND_URL` to your actual domain
- [ ] Use HTTPS (configure reverse proxy with SSL certificate)
- [ ] Set up firewall rules (only allow 80/443, block 8000)
- [ ] Enable Docker container resource limits
- [ ] Set up log rotation
- [ ] Configure backup strategy for SQLite database
- [ ] Enable rate limiting at reverse proxy level
- [ ] Set `allow_origins` in CORS to specific domain only
- [ ] Remove or restrict access to `/docs` and `/redoc` endpoints
- [ ] Set up monitoring and alerting
- [ ] Configure automatic security updates

---

## 📊 Monitoring

### Health Checks

```bash
# Backend health
curl http://localhost/api/health

# Frontend health  
curl http://localhost/
```

### Database Backup

```bash
# Backup SQLite database
docker compose exec backend sqlite3 /app/data/agriclaim.db ".backup /app/data/backup-$(date +%Y%m%d).db"

# Copy backup to host
docker cp agriclaim-backend:/app/data/backup-$(date +%Y%m%d).db ./backups/
```

### Log Monitoring

```bash
# Watch logs in real-time
docker compose logs -f --tail=100

# Check error logs
docker compose logs backend | grep ERROR
```

---

## 🚨 Troubleshooting

### Container won't start

```bash
# Check logs
docker compose logs backend
docker compose logs frontend

# Check container status
docker compose ps

# Rebuild from scratch
docker compose down -v
docker compose up --build
```

### Frontend can't connect to backend

1. Check nginx configuration in `frontend/nginx.conf`
2. Verify backend is healthy: `docker compose ps`
3. Check Docker network: `docker network inspect agriclaim_agriclaim-network`

### Database errors

```bash
# Reset database (WARNING: deletes all data)
docker compose down -v
docker compose up -d
```

### Port already in use

```bash
# Check what's using port 80
sudo lsof -i :80

# Change port in docker-compose.yml
# ports:
#   - "8080:80"  # Use 8080 instead
```

---

## 🌍 Domain and HTTPS Setup

### Using Nginx Reverse Proxy with Let's Encrypt

1. **Install Certbot:**
   ```bash
   sudo apt install certbot python3-certbot-nginx
   ```

2. **Get SSL certificate:**
   ```bash
   sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
   ```

3. **Update docker-compose.yml:**
   ```yaml
   frontend:
     ports:
       - "8080:80"  # Internal port only
   ```

4. **Configure Nginx on host:**
   ```nginx
   server {
       listen 80;
       server_name yourdomain.com;
       return 301 https://$server_name$request_uri;
   }
   
   server {
       listen 443 ssl;
       server_name yourdomain.com;
       
       ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
       ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
       
       location / {
           proxy_pass http://localhost:8080;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```

---

## 📈 Scaling

### Horizontal Scaling

For high traffic, run multiple backend instances behind a load balancer:

```yaml
# docker-compose-scaled.yml
services:
  backend:
    deploy:
      replicas: 3
  
  load-balancer:
    image: nginx:alpine
    volumes:
      - ./nginx-lb.conf:/etc/nginx/nginx.conf
    ports:
      - "8000:80"
    depends_on:
      - backend
```

### Database Upgrade

For production, migrate from SQLite to PostgreSQL:

1. Update `DATABASE_URL` in `.env`
2. Install PostgreSQL dependencies
3. Migrate data using export/import
4. Update docker-compose.yml to include PostgreSQL service

---

## 💾 Backup Strategy

### Automated Daily Backups

```bash
# Add to crontab
0 2 * * * /path/to/backup-script.sh
```

**backup-script.sh:**
```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/agriclaim"

# Backup database
docker compose exec -T backend sqlite3 /app/data/agriclaim.db ".backup /app/data/backup-${DATE}.db"

# Backup uploads
docker compose cp backend:/app/data/uploads ${BACKUP_DIR}/uploads-${DATE}

# Compress
tar -czf ${BACKUP_DIR}/agriclaim-backup-${DATE}.tar.gz ${BACKUP_DIR}/*-${DATE}*

# Remove old backups (keep 30 days)
find ${BACKUP_DIR} -name "*.tar.gz" -mtime +30 -delete
```

---

## 🎯 Performance Optimization

### Frontend

- Enable gzip compression in Nginx
- Configure browser caching headers
- Use CDN for static assets
- Optimize images before upload

### Backend

- Use connection pooling for database
- Enable FastAPI response caching
- Configure Uvicorn with multiple workers
- Use Redis for session storage (if adding auth)

---

## 📞 Support

For deployment issues:
1. Check logs: `docker compose logs`
2. Review troubleshooting section above
3. Open an issue: https://github.com/Krishna5006/AgriClaim/issues

---

**Last Updated:** November 28, 2026
