# ShopKart E-commerce App with Database

This is a Flipkart-style e-commerce learning project. It does **not** use Flipkart's logo, name, brand assets, UI assets, or official code. It is a generic e-commerce clone for DevOps/Kubernetes practice.

## Features

- User register and login
- Stateless token authentication
- Product listing
- Search products
- Product categories
- Product details
- Add to cart
- Update cart quantity
- Remove cart item
- Checkout
- Order history
- SQLite database for local practice
- PostgreSQL database for Kubernetes practice
- FastAPI backend
- Simple frontend using HTML, CSS and JavaScript
- Dockerfile
- Docker Compose
- Kubernetes YAML
- PostgreSQL StatefulSet with PVC
- ConfigMap and Secret
- Liveness and readiness probes
- HPA autoscaling YAML
- Prometheus `/metrics` endpoint
- Jenkinsfile

## Folder structure

```text
shopkart-ecommerce-k8s-db/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── auth.py
│   ├── seed.py
│   └── static/
│       ├── index.html
│       ├── style.css
│       └── app.js
├── k8s/
│   ├── namespace.yaml
│   ├── configmap.yaml
│   ├── secret.yaml
│   ├── postgres.yaml
│   ├── app-deployment.yaml
│   ├── app-service.yaml
│   ├── ingress.yaml
│   └── hpa.yaml
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── Jenkinsfile
└── README.md
```

## Run locally without Docker

```bash
cd shopkart-ecommerce-k8s-db
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open:

```text
http://localhost:8000
http://localhost:8000/docs
```

## Run with Docker only

```bash
docker build -t shopkart-api:latest .
docker run -p 8000:8000 shopkart-api:latest
```

Open:

```text
http://localhost:8000
```

## Run with Docker Compose + PostgreSQL

```bash
docker compose up --build
```

Open:

```text
http://localhost:8000
```

## Deploy to Kubernetes with PostgreSQL

For Minikube:

```bash
minikube start
eval $(minikube docker-env)
docker build -t shopkart-api:latest .

kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/postgres.yaml
kubectl apply -f k8s/app-deployment.yaml
kubectl apply -f k8s/app-service.yaml
kubectl apply -f k8s/hpa.yaml
```

Check:

```bash
kubectl get all -n shopkart
kubectl get pvc -n shopkart
kubectl logs -n shopkart deploy/shopkart-api
```

Access app:

```bash
kubectl port-forward -n shopkart svc/shopkart-api-service 8081:80
```

Open:

```text
http://localhost:8081
```

## Ingress

```bash
minikube addons enable ingress
kubectl apply -f k8s/ingress.yaml
minikube ip
```

Add this to hosts file:

```text
<minikube-ip> shopkart.local
```

Open:

```text
http://shopkart.local
```

## Test API

Register:

```bash
curl -X POST http://localhost:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Rithish","email":"rithish@example.com","password":"123456"}'
```

Login:

```bash
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"email":"rithish@example.com","password":"123456"}'
```

Products:

```bash
curl http://localhost:8000/api/products
```

## Interview explanation

I created a Flipkart-style e-commerce application for learning. It has user authentication, product listing, cart, checkout and order history. I used FastAPI for backend, SQLAlchemy ORM for database, SQLite for local development and PostgreSQL for Kubernetes deployment. I containerized the application using Docker and deployed it to Kubernetes using Deployment, Service, ConfigMap, Secret, StatefulSet, PVC, HPA and Ingress.

## Real-world note

In real production, payment service, inventory service, order service, user service and notification service are usually separate microservices. This project keeps them in one FastAPI application so that a fresher can first understand database + Docker + Kubernetes deployment clearly. After this, you can split it into multiple microservices.
