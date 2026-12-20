# homelab

This is a repo containing all of my homelab configurations.

## Architecture

![Homelab architecture diagram](docs/homelab.png)

The diagrams are generated from [`docs/homelab_diagram.py`](docs/homelab_diagram.py) and [`docs/workloads_diagram.py`](docs/workloads_diagram.py) with [mingrammer/diagrams](https://github.com/mingrammer/diagrams) and focus on the `Kubernetes/` and `Terraform/` components.

### Kubernetes workloads

This inventory is derived from the manifests, Helm values, and setup scripts in `Kubernetes/jmaze-k8s-cilium`. Live-only or K3s built-in addons that are not configured in this repo are excluded.

![Kubernetes workloads defined in this repo](docs/workloads.png)

To regenerate both diagrams:

```sh
# Requires Graphviz (https://graphviz.org/download/)
pip install -r docs/requirements.txt
python3 docs/homelab_diagram.py
python3 docs/workloads_diagram.py
```

## Docker

Contains Docker Compose files and Dockerfiles for running containerized applications in the homelab. This is primarily for test/development functions as all production workloads have been moved to K8s.

## Kubernetes

Includes Kubernetes manifests for namespaces, deployments, services, and gateway configurations. Also contains scripts for setting up and managing the Kubernetes cluster.

## Scripts

Utility scripts for automating tasks such as infrastructure setup, backups, and monitoring.

## SBI

Python utility for collecting financial data with yfinance. See [sbi/README.md](sbi/README.md) for uv setup and usage.

## Terraform

Terraform configurations for provisioning and managing cloud or on-premise infrastructure for the homelab.
