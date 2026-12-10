# NOVA

Nova is being developed as one unified agent product with a single
identity, shared runtime, tools, memory, and later specialist worker
capabilities.

## First testing phase

This branch starts from the stable Hermes Agent v1.0.0 source snapshot.
The source is being adapted in-place for Nova; it is not a separate
Hermes service in the Nova product.

## Codespaces

The repository devcontainer targets Python 3.14 and prepares the locked
Python environment. After you create a Codespace:

```bash
uv run nova --help
uv run nova setup
```

Configure provider credentials through the setup flow or Codespaces
secrets. Never commit API keys, OAuth credentials, cookies, or tokens.

GitHub Actions is used for bounded build/test jobs. Codespaces is the
interactive development environment. Neither is a permanent 24/7 host.
The same source tree will later be deployed to Altare.
