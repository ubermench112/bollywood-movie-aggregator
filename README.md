# 🎬 Bollywood Movie Aggregator on AWS EKS

![Project Architecture](diagrams/architecture-flow.png)

## 📋 Overview

A production-grade microservices-based Bollywood movie aggregator deployed on AWS EKS (Elastic Kubernetes Service). The application consists of a React-like frontend, Flask API backend, Python scraper worker, and RDS MySQL database containing 15,296 real Bollywood movies from Kaggle.

This project demonstrates end-to-end DevOps practices including Infrastructure as Code, containerization, orchestration, cloud networking, and security best practices.

## 🏗️ Architecture
Frontend (Browser) → Frontend LoadBalancer → Frontend Pod (nginx)
↓
Backend LoadBalancer
↓
Backend Pods (Flask API)
↓
RDS MySQL (15,296 movies)
↑
Scraper Pod (Python)

text

## ✨ Features

- 🔍 **Real-time search** - Filter movies as you type
- 📊 **15,296 movies** - Real Bollywood dataset from Kaggle
- 🔄 **Live updates simulation** - Scraper updates movie collections every minute
- 🏷️ **Movie details** - Name, year, box office collection, rating, director
- ☁️ **Cloud-native** - Deployed on AWS EKS with RDS MySQL
- 📦 **Containerized** - All services in Docker containers
- 🔐 **Secure** - Secrets management, security groups, private subnets

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| **Cloud** | AWS (EKS, RDS, EC2, VPC, IAM, Load Balancers) |
| **Infrastructure as Code** | Terraform |
| **Container Registry** | Amazon ECR |
| **Orchestration** | Kubernetes (EKS) |
| **Backend API** | Python Flask |
| **Frontend** | HTML, JavaScript, Nginx |
| **Database** | MySQL 8.0 on RDS |
| **Scraper** | Python |
| **Data Source** | Kaggle Dataset (15,296 movies) |
| **Local Development** | Docker Compose |

## 📁 Project Structure
bollywood-movie-aggregator/
├── backend/
│ ├── app.py # Flask API
│ ├── requirements.txt # Python dependencies
│ └── Dockerfile # Backend container
├── frontend/
│ ├── index.html # Main page with search
│ ├── simple.html # Test page
│ └── Dockerfile # Frontend container (nginx)
├── scraper/
│ ├── scraper.py # Movie update simulator
│ ├── requirements.txt
│ └── Dockerfile
├── scripts/
│ ├── load_kaggle_local.py # Load data to local MySQL
│ └── load_kaggle_rds.py # Load data to RDS
├── terraform/
│ ├── provider.tf # AWS provider config
│ ├── vpc.tf # VPC, subnets, IGW, route tables
│ ├── eks.tf # EKS cluster and node group
│ └── rds.tf # RDS MySQL instance
├── k8s-eks/
│ ├── backend.yaml # Backend deployment & service
│ ├── frontend.yaml # Frontend deployment & service
│ └── scraper.yaml # Scraper deployment
├── docker-compose.yml # Local development
└── README.md

text

## 🚀 Deployment Journey

### Phase 1: Local Development
```bash
# Clone repository
git clone https://github.com/ubermench112/bollywood-movie-aggregator
cd bollywood-movie-aggregator

# Start local MySQL
docker run --name local-mysql -e MYSQL_ROOT_PASSWORD=root -e MYSQL_DATABASE=bollywood -e MYSQL_USER=dbadmin -e MYSQL_PASSWORD=dbpass -p 3307:3306 -d mysql:8.0

# Load Kaggle data locally
pip install kaggle pandas sqlalchemy pymysql mysql-connector-python
python scripts/load_kaggle_local.py

# Test with Docker Compose
docker-compose up --build
# Access at http://localhost:8080
Phase 2: AWS Infrastructure (Terraform)
bash
cd terraform
terraform init
terraform plan
terraform apply  # Takes 15-20 minutes
Phase 3: Load Data to RDS
bash
# Get RDS endpoint and password
terraform output db_endpoint
terraform output db_password

# Temporarily allow your IP in RDS security group
# Run ETL script
python scripts/load_kaggle_rds.py <rds-endpoint> <password>
# Remove your IP from security group after load
Phase 4: Deploy to EKS
bash
# Configure kubectl
aws eks update-kubeconfig --region ap-south-1 --name demo-eks-cluster

# Create ECR repositories
aws ecr create-repository --repository-name bollywood-backend
aws ecr create-repository --repository-name bollywood-scraper
aws ecr create-repository --repository-name bollywood-frontend

# Login to ECR
aws ecr get-login-password --region ap-south-1 | docker login --username AWS --password-stdin 248189910135.dkr.ecr.ap-south-1.amazonaws.com

# Build and push images
docker build -t 248189910135.dkr.ecr.ap-south-1.amazonaws.com/bollywood-backend:latest ./backend
docker push 248189910135.dkr.ecr.ap-south-1.amazonaws.com/bollywood-backend:latest
# (Repeat for scraper and frontend)

# Create Kubernetes secret
kubectl create secret generic db-secret \
  --from-literal=password=<rds-password> \
  --from-literal=host=<rds-endpoint> \
  --from-literal=user=dbadmin \
  --from-literal=database=bollywood

# Deploy applications
kubectl apply -f k8s-eks/

# Get LoadBalancer URLs
kubectl get svc frontend
kubectl get svc backend-lb
🔍 Challenges Faced & Solutions
1. CORS (Cross-Origin Resource Sharing)
Problem: Browser blocked API requests from frontend (port 8081) to backend (port 5000)

Error: Access to fetch at 'http://localhost:5000/movies' from origin 'http://localhost:8081' has been blocked by CORS policy

Solution: Added Flask-CORS to backend

python
from flask_cors import CORS
CORS(app)  # One line fix!
2. Port Conflict (Local MySQL)
Problem: Port 3306 already in use by local MySQL service

Solution: Used port 3307 for Docker MySQL container

bash
docker run -p 3307:3306 mysql:8.0
3. Terraform Provider Version Mismatch
Problem: .terraform.lock.hcl had AWS provider 6.x but config wanted 5.x

Error: locked provider hashicorp/aws 6.36.0 does not match configured version constraint ~> 5.0

Solution: terraform init -upgrade

4. RDS Version Not Available
Problem: MySQL 8.0.35 not available in ap-south-1 region

Solution: Checked available versions with AWS CLI

bash
aws rds describe-db-engine-versions --engine mysql
# Found 8.0.40 and updated rds.tf
5. RDS Connection Timeout (Local)
Problem: Couldn't connect to RDS from local machine

Causes & Solutions:

Security Group: Added inbound rule for my IP
Public Access: Set RDS to publicly accessible
Route Table: Added 0.0.0.0/0 route to Internet Gateway
6. RDS Connection Timeout (EKS)
Problem: Backend pods couldn't connect to RDS

Solution: Added EKS worker node security group to RDS security group

bash
aws ec2 authorize-security-group-ingress \
  --group-id sg-rds --protocol tcp --port 3306 \
  --source-group sg-worker-nodes
7. Kubernetes Service DNS
Problem: Browser couldn't resolve 'backend' service name

Error: net::ERR_NAME_NOT_RESOLVED

Solution: Exposed backend with LoadBalancer and used public URL

bash
kubectl expose deployment backend --name backend-lb --type LoadBalancer
8. Browser Cache
Problem: After fixing issues, browser still showed old errors

Solution: Hard refresh (Ctrl+F5) or incognito mode

📊 Database Schema
sql
CREATE TABLE movies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    year INT,
    collection_cr DECIMAL(10,2),
    rating DECIMAL(3,1),
    director VARCHAR(100)
);

-- 15,296 movies loaded from Kaggle
SELECT COUNT(*) FROM movies; -- 15296
📈 Key Metrics
Metric	Value
Movies in Database	15,296
Backend Replicas	2
Worker Nodes	2 (t3.medium)
Terraform Resources	21
Total Project Time	~20 hours
AWS Cost	~$0.30 (destroyed after demo)
🖼️ Screenshots
Application Working
https://screenshots/01-home-page.png
Main page showing movie list

https://screenshots/02-search.png
Search "dhurandhar" showing filtered results

Kubernetes
https://screenshots/03-kubectl-pods.png
All pods running in EKS

AWS Resources
https://screenshots/04-eks-cluster.png
EKS cluster in AWS console

https://screenshots/05-rds-instance.png
RDS MySQL with 15,296 movies

https://screenshots/06-load-balancers.png
Frontend and backend load balancers

🚀 Future Enhancements
Add CI/CD pipeline with GitHub Actions

Implement real web scraping with BeautifulSoup

Add user authentication

Deploy monitoring with Prometheus/Grafana

Use Helm charts for Kubernetes packaging

Add HTTPS with ACM certificates.