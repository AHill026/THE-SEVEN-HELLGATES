# SHG Mobile VS Code Workspace R01

Status: workspace convenience configuration only. This does not install software on the iPhone, provision a remote computer, start a GPU worker, or change game runtime files.

## Open the isolated development branch

Open this URL in Safari or the VS Code app/browser:

https://vscode.dev/github/AHill026/THE-SEVEN-HELLGATES/tree/shg/world-character-boss-ecosystem-r01

Repository: `AHill026/THE-SEVEN-HELLGATES`  
Branch: `shg/world-character-boss-ecosystem-r01`

Sign in to GitHub if prompted. Confirm the branch name before editing. Do not switch to `main`.

## Included workspace configuration

- `.vscode/settings.json`: conservative text-editor defaults and exclusions for generated folders.
- `.vscode/extensions.json`: suggestions for Python, Jupyter, and Godot tooling. Extension availability varies in VS Code for the Web; these recommendations do not guarantee that a native/runtime extension can execute in a browser.

## Important execution boundary

VS Code for the Web is the mobile editing interface. It does not itself provide a persistent Python/Jupyter kernel, a Godot runtime, Blender rendering, or GPU compute.

Those workloads require a separately provisioned and authorized remote runtime/worker. The worker must pull a pinned commit or approved artifact, execute inside an isolated workspace, and return logs/results as artifacts or a proposed branch change.

## Safety and project governance

- Keep protected baselines R01-R06 unchanged.
- Keep all development on the isolated feature branch until separately approved.
- Do not place API keys, worker tokens, private keys, or service credentials in Git.
- Do not automatically execute notebooks or repository scripts merely because the repository is opened.
- GPU worker control remains disabled until the R07.1 security findings are remediated and validated.
- No merge to `main`, deployment, publication, or paid compute is authorized by this workspace setup.

## Current capability

This commit provides editor configuration and a direct VS Code Web entry point. It does not create a remote tunnel or install a worker agent. Those require a separate runtime host and explicit connection/authorization.
