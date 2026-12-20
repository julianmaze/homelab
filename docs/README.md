# Homelab diagrams

Two diagrams are generated from the code in this directory:

- `homelab.png` — high-level architecture covering `Kubernetes/` and
  `Terraform/` (`homelab_diagram.py`).
- `workloads.png` — every workload defined by the manifests, Helm values, and
  setup scripts in `Kubernetes/jmaze-k8s-cilium`, grouped by namespace/category
  (`workloads_diagram.py`). Live-only or K3s built-in addons that are not
  configured in this repo are excluded.

## Regenerate

Install Graphviz and the Python dependencies, then run both scripts:

```sh
python3 -m pip install -r docs/requirements.txt
python3 docs/homelab_diagram.py
python3 docs/workloads_diagram.py
```

`workloads_diagram.py` renders one small diagram per namespace/category and
stitches them into a single image with Pillow so the result stays readable.
Both images are embedded in the top-level `README.md`.