# AccuKnox DevOps Trainee Assessment: Wisecow

This project packages and deploys [Wisecow](https://github.com/nyrahul/wisecow) on Kubernetes. It includes a Docker image, a Kubernetes Deployment and Service, a TLS Ingress, a GitHub Actions pipeline, and two Python monitoring scripts.

The original application uses `fortune` and `cowsay` to generate a message. This project preserves that output and uses a Python HTTP server for request handling. The modified Bash implementation is also included as `wisecow.sh`; the Docker image runs `server.py`.

## Project files

| File | Purpose |
| --- | --- |
| `Dockerfile` | Builds the Wisecow application image. |
| `server.py` | Serves the generated message over HTTP on port 4499. |
| `wisecow.sh` | Modified Bash implementation based on the upstream project. |
| `wisecow-k8s.yaml` | Kubernetes Deployment and ClusterIP Service. |
| `wisecow-ingress.yaml` | Traefik Ingress for local HTTPS. |
| `.github/workflows/ci.yml` | Builds and pushes the image and optionally deploys it. |
| `scripts/system_health.py` | Checks Linux system health metrics. |
| `scripts/app_health.py` | Checks an application URL using HTTP status codes. |

## Prerequisites

- Docker and a running Kubernetes cluster with `kubectl` configured.
- Python 3 for the monitoring scripts.
- Traefik, Helm, and OpenSSL for the local HTTPS example.
- GitHub Actions and GitHub Container Registry access for the pipeline.

## Run with Docker

```sh
docker build -t wisecow:v3 .
docker run -d --name wisecow-app -p 4499:4499 wisecow:v3
```

Open http://localhost:4499 or run:

```sh
curl -i http://localhost:4499/
```

Stop and remove this container when finished with `docker rm -f wisecow-app`.

## Deploy to Kubernetes

The manifest uses `wisecow:v3`. Build that image first and make it available to the cluster. The local Docker Desktop cluster used for the assessment could access it; other clusters may require an image registry or an image-loading step.

```sh
kubectl apply -f wisecow-k8s.yaml
kubectl rollout status deployment/wisecow
kubectl get pods,svc
kubectl port-forward service/wisecow 8081:80
```

Keep port forwarding running and open http://localhost:8081. Press Ctrl+C in the forwarding terminal to stop it.

## Local HTTPS with Traefik

The Ingress expects a Traefik controller and a TLS Secret named `wisecow-tls` in the same namespace as the application. The following example uses a self-signed certificate for `localhost`.

Install Traefik if it is not already installed:

```sh
helm repo add traefik https://traefik.github.io/charts
helm repo update
helm install traefik traefik/traefik --namespace traefik --create-namespace --set service.spec.type=ClusterIP
kubectl rollout status deployment/traefik -n traefik --timeout=180s
```

Generate a certificate in a temporary directory outside the repository and create the Secret. Run the following in a shell with OpenSSL available:

```sh
mkdir -p /tmp/wisecow-tls
openssl req -x509 -nodes -newkey rsa:2048 \
  -keyout /tmp/wisecow-tls/tls.key -out /tmp/wisecow-tls/tls.crt \
  -days 30 -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost"
kubectl create secret tls wisecow-tls --cert=/tmp/wisecow-tls/tls.crt --key=/tmp/wisecow-tls/tls.key
kubectl apply -f wisecow-ingress.yaml
kubectl -n traefik port-forward service/traefik 8443:443
```

In a second terminal, test the certificate and application:

```sh
curl --cacert /tmp/wisecow-tls/tls.crt -i https://localhost:8443/
```

A self-signed certificate is for local testing and is not trusted by browsers by default. TLS terminates at Traefik; traffic from Traefik to the application uses HTTP. Use a trusted certificate and a real domain for a public deployment. Never commit private keys or credentials.

## GitHub Actions CI/CD

On pushes to `main` and manual dispatch, the workflow builds and pushes an image tagged with the commit SHA to GitHub Container Registry. The optional deployment job runs when the repository variable `ENABLE_DEPLOY` is set to `true`.

The deployment job uses a Windows self-hosted runner, pulls the image and updates the existing `wisecow` Deployment in the `docker-desktop` context. It requires the laptop, Docker Desktop, Kubernetes cluster and runner to be running; it does not create the initial Deployment or TLS Secret. Restrict the runner to trusted workflows.

The build and deployment were tested successfully on the local Docker Desktop cluster. The Kubernetes manifest still specifies the local `wisecow:v3` image; the workflow updates the running Deployment to the image built for the commit.

## Problem Statement 2: Python scripts

### System health monitor

```sh
python3 scripts/system_health.py
```

On Linux, the script samples CPU over one second and reports memory, disk usage for `/`, and the count of PIDs visible in `/proc`. It prints `ALERT` when a configured threshold is exceeded. Thresholds are defined at the top of the script. The process count is a count of visible processes, not a count of only actively running processes. When run in a container, the values reflect its Linux environment and visibility.

### Application health checker

```sh
python3 scripts/app_health.py http://localhost:4499/
```

The script reports `UP` for a successful final HTTP response and `DOWN` for an HTTP error or connection failure. It returns exit code 0 for UP, 1 for DOWN, and 2 for incorrect usage. It follows redirects and checks current availability, not historical uptime.

## Validation performed

- Built and ran the Docker image locally.
- Deployed Wisecow to Docker Desktop Kubernetes and accessed it through the Service.
- Tested local HTTPS through Traefik with a self-signed certificate and received HTTP 200.
- Ran the GitHub Actions build and deployment on a self-hosted runner.
- Ran the system health script and tested both UP and DOWN cases for the application checker.

## License

The upstream Wisecow project is distributed under the Apache License 2.0. See [LICENSE](LICENSE).
