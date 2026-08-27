# InterLink: Secure Agent-to-Agent Delegation Protocol

## 1. Vision and Purpose

**InterLink** is a production-grade protocol and SDK designed to solve the security and trust challenges inherent in **Multi-Agent Systems (MAS)**. As agents move from single-task execution to complex collaborative swarms, the need for a standardized, secure way to delegate authority becomes critical. 

InterLink provides a **Capability-Based Security** model for agents, ensuring that delegation is:
- **Least-Privilege:** Agents only receive the exact tools and scopes needed for a task.
- **Time-Bound:** Capabilities automatically expire to minimize the attack surface.
- **Verifiable:** Every delegation and subsequent action is recorded in an immutable evidence chain.
- **Deterministic:** The state of the system can be replayed and audited with 100% accuracy.

## 2. Core Architecture

The architecture of InterLink is built around three primary pillars: **CapTokens**, the **Delegation Protocol**, and the **Evidence Chain**.

### 2.1 Capability Tokens (CapTokens)

A `CapToken` is a cryptographically signed manifest that defines what an agent is allowed to do. Unlike traditional API keys, CapTokens are context-aware and granular.

| Field | Description | Example |
| :--- | :--- | :--- |
| `iss` | Issuer (Parent Agent ID) | `agent-001` |
| `sub` | Subject (Child Agent ID) | `agent-002` |
| `cap` | Capabilities (Tools & Scopes) | `{"file_read": {"path": "/docs/*"}}` |
| `exp` | Expiration Timestamp | `1724764800` |
| `sig` | HMAC-SHA256 Signature | `a5f8...` |

### 2.2 The Delegation Protocol

InterLink uses a request-response pattern for delegation:
1. **Discovery:** Agents announce their identity and requirements.
2. **Negotiation:** The Parent Agent evaluates the request against local policies.
3. **Issuance:** A signed `CapToken` is issued to the Child Agent.
4. **Invocation:** The Child Agent presents the `CapToken` when calling a tool.
5. **Verification:** The tool provider (or a sidecar) verifies the token signature and scope before execution.

### 2.3 Evidence Chain

Every InterLink-enabled action generates an **Evidence Block**. These blocks are linked using hash-chains to form an immutable record of the delegation lineage.

> "Delegation without evidence is an invitation to shadow agency. InterLink ensures that every 'handshake' between agents is cryptographically anchored to the system's root of trust." — *InterLink Design Philosophy*

## 3. Technical Stack

- **Core SDK:** Python 3.10+ (Async-first).
- **Serialization:** JSON-LD for semantic interoperability.
- **Cryptography:** PyNaCl / Cryptography (Ed25519 for identities).
- **Integrations:** 
    - **Vouchline:** For portable evidence bundles.
    - **PermitWeave:** For runtime policy enforcement.
    - **ToolAtlas:** For capability baseline verification.

## 4. Component Diagram

```mermaid
graph TD
    subgraph "Parent Environment"
        PA[Parent Agent]
        PE[Policy Engine]
    end

    subgraph "Child Environment"
        CA[Child Agent]
        SDK[InterLink SDK]
    end

    PA -->|1. Grant Capability| SDK
    SDK -->|2. Issue CapToken| CA
    CA -->|3. Tool Call + Token| Guard[InterLink Guard]
    Guard -->|4. Verify| PE
    PE -->|5. Authorized| Tool[Target Tool]
    Tool -->|6. Result + Evidence| EC[Evidence Chain]
    EC -->|7. Signed Artifact| VL[Vouchline Bundle]
```

## 5. Deployment & Integration

InterLink is designed to be deployed as a sidecar or integrated directly into agent frameworks (like LangGraph or AutoGen). It provides a unified interface for **Agent Reliability** across heterogeneous environments.
