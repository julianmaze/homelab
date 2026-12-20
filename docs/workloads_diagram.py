#!/usr/bin/env python3
"""Generate a diagram of the workloads defined in this repository.

Only workloads represented by the manifests, Helm values, and setup scripts in
Kubernetes/jmaze-k8s-cilium are included. Live-only or K3s built-in addons that
are not configured in this repo (Rancher/Fleet, default CoreDNS, metrics-server,
local-path-provisioner) are intentionally excluded.

The script renders one small diagram per namespace/category, then stitches them
into a single readable image at docs/workloads.png.

Requirements:
    - Graphviz (the `dot` executable)
    - Python packages: diagrams, Pillow

Usage:
    python3 docs/workloads_diagram.py
"""

import tempfile
from pathlib import Path

from diagrams import Diagram
from diagrams.k8s.compute import Cronjob, DaemonSet, Deploy, StatefulSet
from diagrams.onprem.database import MongoDB, PostgreSQL
from diagrams.onprem.dns import Coredns
from diagrams.onprem.monitoring import Grafana, Prometheus
from diagrams.saas.cdn import Cloudflare
from PIL import Image, ImageDraw, ImageFont

DOCS_DIR = Path(__file__).resolve().parent
OUTPUT = DOCS_DIR / "workloads.png"

panel_graph_attr = {
    "bgcolor": "white",
    "fontsize": "18",
    "fontname": "Sans-Serif",
    "pad": "0.25",
    "nodesep": "0.3",
    "ranksep": "0.45",
    "dpi": "120",
}

node_attr = {
    "fontname": "Sans-Serif",
    "fontsize": "11",
}


def replicas(name: str, count: int) -> str:
    """Label a workload with its replica count when it is not 1."""
    if count == 1:
        return name
    return f"{name}\n({count} replicas)"


def render_panel(tmpdir: str, filename: str, title: str, populate) -> Image.Image:
    """Render one namespace/category as a vertical list of workloads."""
    path = Path(tmpdir) / filename
    with Diagram(
        title,
        filename=str(path),
        outformat="png",
        show=False,
        direction="TB",
        graph_attr=panel_graph_attr,
        node_attr=node_attr,
    ):
        populate()

    with Image.open(path.with_suffix(".png")) as image:
        return image.convert("RGB")


def stitch(sections, output: Path) -> None:
    """Stitch rendered panels into a labeled, multi-column image."""
    columns = 3
    cell_width = 1400
    padding = 30
    heading_height = 60
    section_gap = 35

    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
    except OSError:
        font = ImageFont.load_default()

    placements = []
    y = padding
    for heading, panels in sections:
        placements.append(("heading", heading, padding, y))
        y += heading_height

        for start in range(0, len(panels), columns):
            row = panels[start : start + columns]
            row_height = max(image.height for image in row)
            for column, image in enumerate(row):
                x = padding + column * (cell_width + padding)
                x += (cell_width - image.width) // 2
                placements.append(("image", image, x, y))
            y += row_height + padding
        y += section_gap

    width = columns * cell_width + (columns + 1) * padding
    canvas = Image.new("RGB", (width, y), "white")
    draw = ImageDraw.Draw(canvas)

    for placement in placements:
        if placement[0] == "heading":
            _, heading, x, y_pos = placement
            draw.text((x, y_pos), heading, fill="#24292f", font=font)
        else:
            _, image, x, y_pos = placement
            canvas.paste(image, (x, y_pos))

    canvas.save(output, optimize=True)


# --- Application workloads -------------------------------------------------

def media_servers():
    StatefulSet("plex-prod")
    StatefulSet("plex-dev")


def media_management():
    Deploy("bazarr")
    Deploy("prowlarr")
    Deploy("radarr-ds1522")
    Deploy("sonarr-ds1522")
    Deploy("radarr-ds1522-uhd")
    Deploy("sonarr-ds1522-uhd")


def media_downloads():
    Deploy("qbittorrent")
    Deploy("transmission-openvpn")


def media_tools():
    Deploy("overseerr")
    Deploy("requestrr")
    Deploy("tautulli")
    Deploy("cleanuparr")
    Deploy("byparr")


def observability():
    StatefulSet(replicas("alertmanager-main", 3))
    Deploy("blackbox-exporter")
    Grafana("grafana")
    Deploy("kube-state-metrics")
    DaemonSet("node-exporter")
    Deploy(replicas("prometheus-adapter", 2))
    Deploy("prometheus-operator")
    Prometheus("prometheus-k8s")


def development():
    Deploy("code-server")
    Deploy("dog-house")
    Deploy("utility-pod")


def dns():
    Cloudflare("cloudflare-ddns")
    Coredns(replicas("coredns-nextdns", 3))
    Coredns(replicas("coredns-google", 3))
    Deploy("coredns-nextdns-autoscaler")
    Deploy("external-dns")


def cloudflared():
    Deploy(replicas("cloudflared", 2))


def twingate():
    Deploy("twingate-k3s-cilium-1-connector")
    Deploy("twingate-k3s-cilium-2-connector")
    Deploy("twingate-k3s-cilium-3-connector")


def sbi():
    PostgreSQL("postgres")


def unifi():
    Deploy("unifi")
    MongoDB("unifidb-mongodb")


# --- Platform workloads ----------------------------------------------------

def cert_manager():
    Deploy("cert-manager")
    Deploy("cert-manager-cainjector")
    Deploy("cert-manager-webhook")


def cilium():
    DaemonSet("cilium")
    DaemonSet("cilium-envoy")
    Deploy("cilium-operator")
    Deploy("hubble-relay")
    Deploy("hubble-ui")


def csi_nfs():
    Deploy(replicas("csi-nfs-controller", 2))
    DaemonSet("csi-nfs-node")
    Deploy("snapshot-controller")


def longhorn_core():
    DaemonSet("engine-image")
    Deploy("longhorn-driver-deployer")
    DaemonSet("longhorn-manager")
    Deploy("longhorn-ui")


def longhorn_csi():
    Deploy("csi-attacher")
    Deploy("csi-provisioner")
    Deploy("csi-resizer")
    Deploy("csi-snapshotter")
    DaemonSet("longhorn-csi-plugin")


def longhorn_backups():
    Cronjob("tuesday-friday-backup")


with tempfile.TemporaryDirectory(prefix="homelab-workloads-") as tmpdir:
    application_panels = [
        ("media-servers", "media / Media servers", media_servers),
        ("media-management", "media / Media management", media_management),
        ("media-downloads", "media / Downloads", media_downloads),
        ("media-tools", "media / Requests & tools", media_tools),
        ("observability", "observability", observability),
        ("development", "development", development),
        ("dns", "dns", dns),
        ("cloudflared", "cloudflared", cloudflared),
        ("twingate", "twingate", twingate),
        ("sbi", "sbi", sbi),
        ("unifi", "unifi", unifi),
    ]

    platform_panels = [
        ("cert-manager", "cert-manager", cert_manager),
        ("cilium", "kube-system / Cilium + Hubble", cilium),
        ("csi-nfs", "kube-system / NFS CSI + snapshots", csi_nfs),
        ("longhorn-core", "longhorn-system / Core", longhorn_core),
        ("longhorn-csi", "longhorn-system / CSI", longhorn_csi),
        ("longhorn-backups", "longhorn-system / Backups", longhorn_backups),
    ]

    applications = [
        render_panel(tmpdir, filename, title, populate)
        for filename, title, populate in application_panels
    ]
    platform = [
        render_panel(tmpdir, filename, title, populate)
        for filename, title, populate in platform_panels
    ]

stitch(
    [
        ("Application workloads (defined in Kubernetes/)", applications),
        ("Platform workloads (defined in Kubernetes/)", platform),
    ],
    OUTPUT,
)

print(f"Wrote {OUTPUT}")