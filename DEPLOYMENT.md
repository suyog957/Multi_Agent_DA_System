# Deployment Guide

This guide covers deploying the Multi-Agent Data Analysis System to various free/open-source platforms.

## Prerequisites

Before deploying, ensure you have:

1. **Groq API Key**: Get one free at [groq.com](https://groq.com)
2. **Git Repository**: Your code pushed to GitHub
3. **Platform Account**: Account on your chosen deployment platform

## Platform Comparison

| Platform | Free Tier | Pros | Cons | Best For |
|----------|-----------|------|------|----------|
| **Railway** | 500 hours/month | Easy setup, Great DX | Limited hours | Development/Testing |
| **Render** | 750 hours/month | Auto-deploy from Git | Slower cold starts | Production |
| **Fly.io** | 3 VMs free | Global CDN, Fast | Requires CLI | Global apps |
| **Heroku** | Dyno hours | Mature platform | Sleep after 30 min | Simple apps |
| **Docker** | Unlimited | Full control | Self-hosted | On-premise |

---

## 1. Railway Deployment

### Steps:

1. **Install Railway CLI**
```bash
npm install -g @railway/cli
```

2. **Login to Railway**
```bash
railway login
```

3. **Initialize Project**
```bash
railway init
```

4. **Set Environment Variables**
```bash
railway variables set GROQ_API_KEY=your_key_here
railway variables set ENVIRONMENT=production
```

5. **Deploy**
```bash
railway up
```

6. **Get URL**
```bash
railway open
```

### Configuration

Railway auto-detects the Dockerfile. No additional configuration needed!

---

## 2. Render Deployment

### Steps:

1. **Connect Repository**
   - Go to [render.com](https://render.com)
   - Click "New +" → "Web Service"
   - Connect your GitHub repository

2. **Configure Service**
   - Render will auto-detect `render.yaml`
   - Or manually configure:
     - **Environment**: Docker
     - **Docker Command**: (auto-detected)
     - **Plan**: Free

3. **Set Environment Variables**
   - Add `GROQ_API_KEY` in the Render dashboard
   - Environment → Add Environment Variable

4. **Deploy**
   - Click "Create Web Service"
   - Render will automatically deploy

### Auto-Deploy

Render automatically deploys on push to main branch when `render.yaml` is present.

---

## 3. Fly.io Deployment

### Steps:

1. **Install Fly CLI**
```bash
curl -L https://fly.io/install.sh | sh
```

2. **Login**
```bash
fly auth login
```

3. **Launch App**
```bash
fly launch
```

This will:
- Detect your Dockerfile
- Create `fly.toml` (already provided)
- Set up the app

4. **Set Secrets**
```bash
fly secrets set GROQ_API_KEY=your_key_here
fly secrets set ENVIRONMENT=production
```

5. **Deploy**
```bash
fly deploy
```

6. **Open App**
```bash
fly open
```

### Scaling

```bash
# Scale to 0-1 instances (auto-scale)
fly scale count 0-1

# Check status
fly status
```

---

## 4. Heroku Deployment

### Steps:

1. **Install Heroku CLI**
```bash
# macOS
brew tap heroku/brew && brew install heroku

# Linux/WSL
curl https://cli-assets.heroku.com/install.sh | sh
```

2. **Login**
```bash
heroku login
```

3. **Create App**
```bash
heroku create your-app-name
```

4. **Set Environment Variables**
```bash
heroku config:set GROQ_API_KEY=your_key_here
heroku config:set ENVIRONMENT=production
```

5. **Deploy**
```bash
git push heroku main
```

6. **Open App**
```bash
heroku open
```

### Container Deployment

For Docker-based deployment:

```bash
heroku stack:set container
git push heroku main
```

---

## 5. Docker Compose (Self-Hosted)

### Local/VPS Deployment

1. **Clone Repository**
```bash
git clone https://github.com/suyog957/Multi_Agent_DA_System.git
cd Multi_Agent_DA_System
```

2. **Create .env File**
```bash
cp .env.example .env
# Edit .env and add your API keys
```

3. **Build and Run**
```bash
docker-compose up -d
```

4. **Check Logs**
```bash
docker-compose logs -f
```

5. **Access API**
```
http://localhost:8000
```

### Update Deployment

```bash
git pull
docker-compose down
docker-compose up -d --build
```

---

## 6. Kubernetes Deployment

### Prerequisites

- Kubernetes cluster
- kubectl installed
- Docker image pushed to registry

### Deployment YAML

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: multiagent-da
spec:
  replicas: 2
  selector:
    matchLabels:
      app: multiagent-da
  template:
    metadata:
      labels:
        app: multiagent-da
    spec:
      containers:
      - name: api
        image: ghcr.io/suyog957/multi_agent_da_system:latest
        ports:
        - containerPort: 8000
        env:
        - name: GROQ_API_KEY
          valueFrom:
            secretKeyRef:
              name: multiagent-secrets
              key: groq-api-key
        - name: ENVIRONMENT
          value: "production"
---
apiVersion: v1
kind: Service
metadata:
  name: multiagent-da-service
spec:
  type: LoadBalancer
  ports:
  - port: 80
    targetPort: 8000
  selector:
    app: multiagent-da
```

### Deploy

```bash
# Create secrets
kubectl create secret generic multiagent-secrets \
  --from-literal=groq-api-key=your_key_here

# Deploy
kubectl apply -f deployment.yaml

# Check status
kubectl get pods
kubectl get services
```

---

## Environment Variables Reference

### Required

| Variable | Description | Example |
|----------|-------------|---------|
| `GROQ_API_KEY` | Groq API key for LLM | `gsk_...` |

### Optional

| Variable | Description | Default |
|----------|-------------|---------|
| `ENVIRONMENT` | Deployment environment | `production` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `API_PORT` | API port | `8000` |
| `DEFAULT_LLM_MODEL` | LLM model | `llama-3.3-70b-versatile` |
| `LLM_TEMPERATURE` | LLM temperature | `0.7` |
| `KAGGLE_USERNAME` | Kaggle username (optional) | - |
| `KAGGLE_KEY` | Kaggle API key (optional) | - |

---

## Health Checks

All platforms can use the health endpoint:

```
GET /health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "environment": "production",
  "agents_initialized": true
}
```

---

## Monitoring & Logs

### View Logs

**Railway:**
```bash
railway logs
```

**Render:**
- View logs in dashboard under "Logs" tab

**Fly.io:**
```bash
fly logs
```

**Heroku:**
```bash
heroku logs --tail
```

**Docker:**
```bash
docker-compose logs -f
```

---

## Troubleshooting

### Common Issues

#### 1. "Orchestrator not initialized"
- **Cause**: API key missing or invalid
- **Solution**: Check `GROQ_API_KEY` is set correctly

#### 2. Port binding error
- **Cause**: Port already in use
- **Solution**: Change `API_PORT` or stop conflicting service

#### 3. Out of memory
- **Cause**: Insufficient resources
- **Solution**: Upgrade to paid tier or optimize code

#### 4. Cold start timeout
- **Cause**: Free tier sleep/wake
- **Solution**: Use paid tier or implement ping service

### Debug Mode

Enable debug logging:

```bash
export LOG_LEVEL=DEBUG
export ENVIRONMENT=development
```

---

## Performance Optimization

### 1. Caching
Add Redis for caching (future enhancement)

### 2. Database
Use PostgreSQL for persistent storage (future enhancement)

### 3. CDN
Use CDN for static assets (visualizations)

### 4. Load Balancing
Use multiple instances behind load balancer

---

## Security Best Practices

1. **Never commit secrets** to Git
2. **Use environment variables** for sensitive data
3. **Enable HTTPS** in production
4. **Implement rate limiting** for API endpoints
5. **Regular security updates** for dependencies

---

## Cost Estimation

### Free Tier Limits

| Platform | Compute | Storage | Bandwidth | Database |
|----------|---------|---------|-----------|----------|
| Railway | 500h/mo | 100GB | 100GB | N/A |
| Render | 750h/mo | Ephemeral | 100GB | N/A |
| Fly.io | 3 VMs | 3GB | 160GB | N/A |
| Heroku | 1000h/mo | Ephemeral | N/A | N/A |

### Recommended for Production

For production use with persistent data:
- **Railway Pro**: $5/month
- **Render Standard**: $7/month
- **Fly.io Scale**: Pay as you go
- **VPS (DigitalOcean/Linode)**: $5-10/month

---

## CI/CD Integration

### GitHub Actions (Included)

The repository includes GitHub Actions workflow that:
1. Runs tests on push
2. Builds Docker image
3. Pushes to GitHub Container Registry
4. Deploys to production (when configured)

### Platform-Specific CI/CD

**Railway:** Auto-deploys from Git
**Render:** Auto-deploys from Git
**Fly.io:** Use GitHub Actions + `flyctl`
**Heroku:** Use GitHub integration or Heroku CI

---

## Support

For deployment issues:
1. Check platform-specific documentation
2. Review logs for error messages
3. Open an issue on [GitHub](https://github.com/suyog957/Multi_Agent_DA_System/issues)
4. Join community discussions

---

**Happy Deploying!**
