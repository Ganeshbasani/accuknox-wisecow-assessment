# AccuKnox DevOps Trainee Assessment ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Wisecow

## Overview

This project containerizes and deploys the Wisecow application on Kubernetes.

The original project is available at:
https://github.com/nyrahul/wisecow

The original application uses fortune and cowsay. This implementation retains
that output and uses a Python HTTP server for reliable HTTP handling.

## Files

- `Dockerfile` ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â builds the application image.
- `server.py` ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â serves fortune and cowsay output over HTTP.
- `wisecow.sh` ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â modified Bash implementation based on the original project.
- `wisecow-k8s.yaml` ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Kubernetes Deployment and Service.
- `wisecow-ingress.yaml` ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Traefik HTTPS Ingress.
- `.github/workflows/ci.yml` ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â builds and pushes an image to GHCR on main.
- `scripts/system_health.py` ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â Linux system health monitor.
- `scripts/app_health.py` ÃƒÆ’Ã‚Â¢ÃƒÂ¢Ã¢â‚¬Å¡Ã‚Â¬ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â HTTP application health checker.

## Docker

Build and run:

    docker build -t wisecow:v3 .
    docker run -d --name wisecow-app -p 4499:4499 wisecow:v3

Open http://localhost:4499.

## Kubernetes

The manifest currently references the locally built image `wisecow:v3`.
Make that image available to your cluster before applying:

    kubectl apply -f wisecow-k8s.yaml
    kubectl rollout status deployment/wisecow
    kubectl port-forward service/wisecow 8081:80

Open http://localhost:8081. Press Ctrl+C to stop port forwarding.

## TLS

Traefik is used as the Ingress controller. The Ingress expects a Kubernetes
TLS secret named `wisecow-tls` for `localhost`.

HTTPS was tested locally with a self-signed certificate and curl configured
to trust that certificate. The certificate is for local testing only. TLS
terminates at Traefik; traffic from Traefik to Wisecow uses HTTP.

Do not commit private keys or credentials to this repository.

## CI/CD

The GitHub Actions workflow builds and pushes an image to GitHub Container
Registry on pushes to `main`. Its image tag uses the commit SHA.

The workflow includes an optional deployment job for a Windows self-hosted runner. The build-and-push job completed successfully on GitHub Actions. The deployment job was tested successfully using a Windows self-hosted runner and the local Docker Desktop Kubernetes cluster. The deployment requires an existing Wisecow Deployment, Docker Desktop, kubectl, and a trusted runner with access to the docker-desktop cluster. Set ENABLE_DEPLOY to true only after configuring the runner.

## Problem Statement 2

### System health monitor

    python3 scripts/system_health.py

Checks CPU, memory, disk and visible process count against thresholds.
Run it on Linux. Container results may reflect container or VM limits.

### Application health checker

    python3 scripts/app_health.py http://localhost:4499/

Reports UP for a successful HTTP response and DOWN for an HTTP error or
connection failure. It performs a point-in-time check, not historical uptime.

## License

The upstream Wisecow project is distributed under Apache License 2.0.
See `LICENSE`.
