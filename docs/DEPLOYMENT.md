# AWS EC2 Deployment Guide (Docker + Gunicorn + Nginx)

## 1) Provision EC2
- AMI: Ubuntu 22.04 LTS
- Open security group ports: 22, 80, 443
- SSH into instance.

## 2) Install Docker and Compose plugin
```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo $VERSION_CODENAME) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker $USER
newgrp docker
```

## 3) Pull and configure project
```bash
git clone <your-repo-url>
cd Cloud-Based-Task-Orchestrator
cp .env.example .env
nano .env
```
Set production values: `DEBUG=False`, real `SECRET_KEY`, `ALLOWED_HOSTS`, DB credentials, and S3 values.

## 4) Start containers
```bash
docker compose pull
docker compose up -d --build
```

## 5) Verify services
```bash
docker compose ps
curl http://localhost/health/
```

## 6) Configure domain + TLS (recommended)
Use an ALB or Certbot on instance. If terminating TLS at ALB, keep `SECURE_PROXY_SSL_HEADER` and set `SECURE_SSL_REDIRECT=True`.

## 7) S3 setup
1. Create S3 bucket.
2. Attach IAM policy to EC2 role with `s3:GetObject`, `s3:PutObject`, `s3:DeleteObject` on bucket path.
3. Fill env values:
   - `USE_S3=True`
   - `AWS_STORAGE_BUCKET_NAME=<bucket>`
   - `AWS_S3_REGION_NAME=<region>`

## 8) Rollout updates
```bash
git pull
docker compose up -d --build
docker image prune -f
```