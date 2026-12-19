#!/usr/bin/env bash
# Optional Ubuntu cloud-worker bootstrap for SHG.
# Installs basic tooling only. NVIDIA drivers/CUDA are expected from the
# provider's GPU-enabled image. This script never provisions a VM or pushes code.
set -Eeuo pipefail

REPO_URL="${SHG_REPO_URL:-https://github.com/AHill026/THE-SEVEN-HELLGATES.git}"
WORK_BRANCH="${SHG_WORK_BRANCH:-shg/cloud-gpu-infrastructure-r01}"
WORKSPACE="${SHG_WORKSPACE:-$HOME/shg-worker}"
REPO_DIR="$WORKSPACE/THE-SEVEN-HELLGATES"

if [[ "$WORK_BRANCH" == "main" ]]; then
  echo "Refusing to use protected main as the worker branch." >&2
  exit 20
fi

if ! command -v apt-get >/dev/null 2>&1; then
  echo "This bootstrap currently supports Ubuntu/Debian images only." >&2
  exit 21
fi

sudo apt-get update
sudo apt-get install -y --no-install-recommends git python3 python3-venv python3-pip ca-certificates

mkdir -p "$WORKSPACE"
if [[ -d "$REPO_DIR/.git" ]]; then
  git -C "$REPO_DIR" fetch --no-tags origin "$WORK_BRANCH"
  git -C "$REPO_DIR" checkout "$WORK_BRANCH"
  git -C "$REPO_DIR" pull --ff-only origin "$WORK_BRANCH"
else
  git clone --branch "$WORK_BRANCH" --single-branch "$REPO_URL" "$REPO_DIR"
fi

python3 "$REPO_DIR/tools/gpu_manager/shg_gpu_worker_probe_r01.py" \
  --output "$WORKSPACE/gpu-worker-report.json"

echo
echo "SHG worker bootstrap complete."
echo "Repository: $REPO_DIR"
echo "Branch: $(git -C "$REPO_DIR" branch --show-current)"
echo "GPU report: $WORKSPACE/gpu-worker-report.json"
echo "No GPU drivers were installed. No project assets were changed. No Git push was performed."
