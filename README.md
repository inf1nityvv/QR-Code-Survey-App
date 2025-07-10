# QR Code-Based Survey Application

A minimal, full-stack survey app built using Python (Flask), MongoDB, Docker, and Kubernetes. It allows users to create quick surveys, generate QR codes for voting, collect responses, and automatically clean up expired surveys after a set time. The app is built for streamlined local deployment with Minikube, supporting full-stack containerized operation and testing.

---

## Table of Contents

- [QR Code-Based Survey Application](#qr-code-based-survey-application)
  - [Table of Contents](#table-of-contents)
  - [Features](#features)
  - [Requirements](#requirements)
  - [Setup: Step-by-Step](#setup-step-by-step)
    - [1. Clone the Repository](#1-clone-the-repository)
    - [2. Install Required Tools](#2-install-required-tools)
    - [3. Configure Environment Variables](#3-configure-environment-variables)
    - [4. Build Docker Images](#4-build-docker-images)
      - [Backend (Flask app):](#backend-flask-app)
      - [Database (MongoDB):](#database-mongodb)
    - [5. Start Kubernetes Cluster with Minikube](#5-start-kubernetes-cluster-with-minikube)
    - [6. Load Images into Minikube](#6-load-images-into-minikube)
    - [7. Enable Ingress Controller](#7-enable-ingress-controller)
    - [8. Apply Kubernetes Manifests](#8-apply-kubernetes-manifests)
    - [9. Port Forwarding and Access](#9-port-forwarding-and-access)
      - [Option A: Using port-forward (localhost)](#option-a-using-port-forward-localhost)
      - [Option B: Using Ingress + `/etc/hosts` (custom domain)](#option-b-using-ingress--etchosts-custom-domain)
      - [Option C: Using QR code on phone (Wi-Fi IP method)](#option-c-using-qr-code-on-phone-wi-fi-ip-method)
    - [10. Access MongoDB Manually](#10-access-mongodb-manually)
    - [11. Useful Commands for Checking and Troubleshooting](#11-useful-commands-for-checking-and-troubleshooting)
      - [Check deployments, services, pods, ingress:](#check-deployments-services-pods-ingress)
      - [Enable Ingress (if not already):](#enable-ingress-if-not-already)
      - [Load updated images:](#load-updated-images)
      - [Tunnel access (when Ingress is used):](#tunnel-access-when-ingress-is-used)
      - [Re-apply everything cleanly:](#re-apply-everything-cleanly)
  - [Deployment Architecture](#deployment-architecture)
  - [Project Behavior](#project-behavior)
  - [Troubleshooting](#troubleshooting)

---

## Features

- Create simple surveys with questions.
- Generate QR codes for voting.
- Users can vote Yes/No via mobile or desktop browser.
- Real-time results page.
- Surveys auto-expire and are cleaned from DB and disk after 3 hours.
- Optimized for local Minikube-based Kubernetes deployment.

---

## Requirements

Install the following tools before proceeding:

- [Docker](https://www.docker.com/)
- [Minikube](https://minikube.sigs.k8s.io/docs/)
- [kubectl](https://kubernetes.io/docs/tasks/tools/)
- [MongoDB Shell (mongosh)](https://www.mongodb.com/try/download/shell)

---

## Setup: Step-by-Step

### 1. Clone the Repository

```bash
cd /your/desired/path

git clone https://gitlab.hof-university.de/Bakdaulet/cloud_computing_2025.git
cd cloud_computing_2025
```

### 2. Install Required Tools

Check versions:
```bash
docker --version
minikube version
kubectl version --client
mongosh --version
```

### 3. Configure Environment Variables

Create `.env` in the root directory:
```ini
MONGO_URI=mongodb://mongodb:27017/
LOAD_BALANCER_HOST=survey-app.local
```

🔸 **Note:** If you want to access the app from your phone by scanning a QR code, replace `LOAD_BALANCER_HOST` with your machine’s **local IP address** (e.g., `172.20.10.2`)—the one shared with your phone via Wi-Fi hotspot.

### 4. Build Docker Images

#### Backend (Flask app):
```bash
docker build -t survey-app-bakdaulet-application1:latest -f Dockerfile .
```

#### Database (MongoDB):
```bash
docker build -t survey-app-bakdaulet-db:latest -f ./Database/Dockerfile ./Database
```

### 5. Start Kubernetes Cluster with Minikube
```bash
minikube start
# or specify driver
minikube start --driver=docker
```

### 6. Load Images into Minikube
```bash
minikube image load survey-app-bakdaulet-application1:latest
minikube image load survey-app-bakdaulet-db:latest
```

### 7. Enable Ingress Controller
```bash
minikube addons enable ingress
```

### 8. Apply Kubernetes Manifests
```bash
kubectl apply -f kubernetes-survey-app.yaml
```
This will deploy:
- 2 Flask pods
- 1 MongoDB pod
- Services (backend, DB)
- Ingress routing
- PVC for MongoDB

### 9. Port Forwarding and Access

#### Option A: Using port-forward (localhost)
```bash
kubectl port-forward service/application 5000:5000 -n survey-app-bakdaulet
```
Visit: `http://localhost:5000`

#### Option B: Using Ingress + `/etc/hosts` (custom domain)
```bash
echo "127.0.0.1 survey-app.local" | sudo tee -a /etc/hosts
```
Ensure `LOAD_BALANCER_HOST` is set to `survey-app.local` in `.env`
Then access: `http://survey-app.local`

#### Option C: Using QR code on phone (Wi-Fi IP method)
- Find your local IP:
```bash
ipconfig # (Windows)
ip a | grep inet # (Linux/Mac)
```
- Set `.env` → `LOAD_BALANCER_HOST=172.20.10.2` (your IP)
- Rebuild images, reload into Minikube, re-apply manifests
- Scan QR from phone

### 10. Access MongoDB Manually
```bash
kubectl port-forward svc/mongodb 27017:27017 -n survey-app-bakdaulet
mongosh "mongodb://localhost:27017"
use survey_db
db.surveys.find()
```

### 11. Useful Commands for Checking and Troubleshooting

#### Check deployments, services, pods, ingress:
```bash
kubectl get pods -n survey-app-bakdaulet
kubectl get svc -n survey-app-bakdaulet
kubectl get ingress -n survey-app-bakdaulet
```

#### Enable Ingress (if not already):
```bash
minikube addons enable ingress
```

#### Load updated images:
```bash
minikube image load survey-app-bakdaulet-application1:latest
minikube image load survey-app-bakdaulet-db:latest
```

#### Tunnel access (when Ingress is used):
```bash
sudo minikube tunnel
```

#### Re-apply everything cleanly:
```bash
kubectl delete -f kubernetes-survey-app.yaml
kubectl apply -f kubernetes-survey-app.yaml
```

---

## Deployment Architecture

- **Flask App** (2 pods) behind HAProxy
- **MongoDB** with PVC (persistent data)
- **Kubernetes** manages services, scaling, volumes
- **QR Code Images** saved in static folder
- **Survey Cleanup** runs in daemon thread in Flask app

---

## Project Behavior

- Surveys are timestamped (Europe/Berlin timezone)
- QR codes auto-expire and are deleted (DB + filesystem)
- Votes update MongoDB live and reflect in real time

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `mongosh` not found in container | Use local shell with `kubectl port-forward` |
| QR not loading | Make sure static directory exists |
| App not reachable | Check Ingress and port-forwarding |
| QR not scannable on phone | Set `LOAD_BALANCER_HOST` to your local IP |
| Timestamp is UTC | Use `datetime.now(pytz.timezone("Europe/Berlin"))` in Python |

---

