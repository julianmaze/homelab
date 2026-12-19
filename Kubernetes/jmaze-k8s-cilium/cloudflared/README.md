# cloudflared

[cloudflared](https://github.com/cloudflare/cloudflared) runs a remotely managed
Cloudflare Tunnel connector in `jmaze-k8s-cilium`.

## Create a tunnel

1. Open the [Cloudflare dashboard](https://dash.cloudflare.com/) and go to
   **Networking > Tunnels**.
2. Select **Create a tunnel**, then choose **Cloudflared**.
3. Name the tunnel (for example, `jmaze-k8s-cilium`) and copy the tunnel token.
4. Add public hostname or private network routes for the services that should be
   reachable through the tunnel. In-cluster services can be referenced by their
   Kubernetes DNS names.

## Create the tunnel token secret

Copy `secret.yaml`, replace `<TUNNEL_TOKEN>` with the token from the dashboard,
and apply it. Do not commit the real token.

```bash
kubectl apply -f ./Kubernetes/jmaze-k8s-cilium/namespaces/cloudflared.yaml
kubectl apply -f ./Kubernetes/jmaze-k8s-cilium/cloudflared/secret.yaml
```

## Deploy cloudflared

```bash
kubectl apply -f ./Kubernetes/jmaze-k8s-cilium/cloudflared/deployment.yaml
```

## Verify

```bash
kubectl -n cloudflared rollout status deployment/cloudflared
kubectl -n cloudflared get pods
kubectl -n cloudflared logs -l app.kubernetes.io/name=cloudflared --tail=50
```

The tunnel should also show as connected in the Cloudflare dashboard. The
`cloudflared` replicas provide high availability; Cloudflare Tunnel does not load
balance traffic across them.

This deployment uses HTTP/2 over TCP/7844 because outbound UDP/7844 (QUIC) is
blocked in this environment. The Cloudflare connectivity pre-checks confirm that
HTTP/2 connectivity is available.