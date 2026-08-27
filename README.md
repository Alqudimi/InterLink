# InterLink 🔗

**Secure Agent-to-Agent Delegation Protocol and SDK**

InterLink is a production-grade framework for securing communication and authority delegation in **Multi-Agent Systems (MAS)**. It provides a lightweight, deterministic, and evidence-backed way for agents to delegate specific tools and capabilities to other agents.

[![Security: Capability-Based](https://img.shields.io/badge/Security-Capability--Based-blue.svg)](https://en.wikipedia.org/wiki/Capability-based_security)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Status: Alpha](https://img.shields.io/badge/Status-Alpha-orange.svg)]()

## 🌟 Features

- 🔐 **Scoped Delegation:** Delegate specific tools and actions with granular resource constraints.
- 🎟️ **CapTokens:** JWT-like, cryptographically signed Capability Tokens for stateless authorization.
- ⛓️ **Evidence Chains:** Immutable hash-chains of all delegation and execution events.
- ⏳ **Time-Bound Trust:** Automatic expiration of delegated capabilities.
- 🛡️ **Execution Guard:** Middleware for tool providers to verify tokens and enforce policies.
- 🧩 **Ecosystem Ready:** Designed to integrate with `Vouchline`, `PermitWeave`, and `ToolAtlas`.

## 🚀 Quick Start

### Installation

```bash
pip install interlink-sdk
```

### Basic Usage

```python
from interlink.sdk.agent import InterLinkAgent
from interlink.utils.models import CapabilityScope

# 1. Initialize Parent Agent
parent = InterLinkAgent("orchestrator")

# 2. Define Scoped Capabilities
scope = CapabilityScope(
    resources=["/data/public/*"],
    actions=["read"]
)

# 3. Delegate to Child Agent
token_str = parent.delegate(
    child_id="worker-agent",
    capabilities={"file_system": scope},
    ttl=3600
)

print(f"Issued CapToken: {token_str}")
```

## 🏗️ Architecture

InterLink follows a **Zero-Trust** model for agentic communication. Every interaction is signed by the issuer and verified by the consumer.

```mermaid
graph LR
    A[Parent Agent] -->|Grant| B[CapToken]
    B -->|Present| C[Child Agent]
    C -->|Invoke| D[Guard]
    D -->|Execute| E[Tool]
    E -->|Record| F[Evidence Chain]
```

For a deep dive into the architecture, see [DESIGN.md](./DESIGN.md).

## 🛡️ Security Model

InterLink implements **Capability-Based Security** (Object-capability model). Instead of agents having broad identities with global permissions, they carry specific "keys" (tokens) that grant them access to specific "doors" (tools).

## 📊 Evidence & Auditing

Every InterLink agent maintains an internal **Evidence Chain**. This is a cryptographically linked list of all major events (delegations, tool calls). This chain can be exported as a **Vouchline Bundle** for third-party auditing or debugging.

## 🤝 Contributing

We welcome contributions to the InterLink protocol! Please see [CONTRIBUTING.md](./CONTRIBUTING.md) for details.

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
