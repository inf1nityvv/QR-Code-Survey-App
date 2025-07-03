# QR Code-Based Survey Application

A minimal, full-stack survey app built using Python (Flask), MongoDB, Docker, and Kubernetes. It allows users to create quick surveys, generate QR codes for voting, collect responses, and auto-expire surveys after a set time. The app is built for streamlined local deployment with Minikube, supporting full-stack containerized operation and testing.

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
    - [4. Build Docker Image](#4-build-docker-image)
    - [5. Start Kubernetes Cluster with Minikube](#5-start-kubernetes-cluster-with-minikube)
    - [6. Load Images into Minikube](#6-load-images-into-minikube)
    - [7. Apply Kubernetes Manifests](#7-apply-kubernetes-manifests)
    - [8. Port Forwarding and Access](#8-port-forwarding-and-access)
    - [9. Access MongoDB Manually](#9-access-mongodb-manually)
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

This project is hosted on Hof University's private GitLab:  
`https://gitlab.hof-university.de/Bakdaulet/cloud_computing_2025`

Since the repository is private, Git will prompt for your GitLab credentials or personal access token.

```bash
# Open your terminal or Git Bash
# Navigate to your desired directory
cd /path/to/your/projects

# Option 1: Clone with default folder name
git clone https://gitlab.hof-university.de/Bakdaulet/cloud_computing_2025.git
cd cloud_computing_2025

# Option 2: Clone with custom folder name
git clone https://gitlab.hof-university.de/Bakdaulet/cloud_computing_2025.git your-folder-name
cd your-folder-name
```

### 2. Install Required Tools

Ensure the following commands work:

```bash
docker --version
minikube version
kubectl version --client
mongosh --version
```

If not installed, follow their official documentation to install.

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```ini
MONGO_URI=mongodb://mongodb:27017/
LOAD_BALANCER_HOST=survey-app.local
```

### 4. Build Docker Image

```bash
docker build -t survey-app-bakdaulet-application1:latest -f Dockerfile .
```

### 5. Start Kubernetes Cluster with Minikube

```bash
minikube start

# Or, if Docker is not the default driver:
minikube start --driver=docker
```

Make sure Docker and Minikube are configured to work together.

### 6. Load Images into Minikube

```bash
minikube image load survey-app-bakdaulet-application1:latest
```

### 7. Apply Kubernetes Manifests

```bash
kubectl apply -f kubernetes-survey-app.yaml
```

This will deploy:
- 2 application pods (Flask backend)
- 1 MongoDB pod with persistent volume
- Services (internal access)
- Ingress (domain-based access inside Minikube)

### 8. Port Forwarding and Access

To access your app:

```bash
kubectl port-forward service/application 8080:5000 -n survey-app-bakdaulet
```

Now open: `http://localhost:8080` in your browser.

Alternatively, for domain routing via Ingress:

```bash
sudo echo "127.0.0.1 survey-app.local" >> /etc/hosts
kubectl port-forward service/application 80:5000 -n survey-app-bakdaulet
```

Then open `http://survey-app.local`.

### 9. Access MongoDB Manually

To inspect the DB:

```bash
kubectl port-forward svc/mongodb 27017:27017 -n survey-app-bakdaulet
mongosh "mongodb://localhost:27017"
use survey_db
db.surveys.find()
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

- New surveys have a timestamp in Europe/Berlin timezone.
- QR codes expire after 3 hours and are auto-deleted from both DB and disk.
- Vote data is updated live in MongoDB and reflected on result pages.

---

## Troubleshooting

| Issue | Solution |
|------|----------|
| `mongosh` not found in container | Use `kubectl port-forward` and connect locally |
| QR Code not loading | Ensure static folder exists and QR generation path is valid |
| App not reachable | Check if `kubectl port-forward` is active and correct |
| Timestamp is UTC | MongoDB stores in UTC by default. Use `datetime.now(pytz.timezone("Europe/Berlin"))` to convert. |

---
