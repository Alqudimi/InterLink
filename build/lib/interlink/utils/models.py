from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field
import time

class CapabilityScope(BaseModel):
    """Granular scope for a tool capability."""
    resources: List[str] = Field(default_factory=list, description="List of allowed resource patterns (e.g., paths, URLs)")
    actions: List[str] = Field(default_factory=list, description="List of allowed actions (e.g., read, write, delete)")
    constraints: Dict[str, Any] = Field(default_factory=dict, description="Additional constraints (e.g., max_file_size)")

class CapTokenPayload(BaseModel):
    """The payload of a Capability Token."""
    iss: str = Field(..., description="Issuer Agent ID")
    sub: str = Field(..., description="Subject Agent ID")
    cap: Dict[str, CapabilityScope] = Field(..., description="Map of tool names to their scopes")
    iat: int = Field(default_factory=lambda: int(time.time()), description="Issued at timestamp")
    exp: int = Field(..., description="Expiration timestamp")
    jti: str = Field(..., description="Unique token identifier")
    metadata: Dict[str, Any] = Field(default_factory=dict)

class EvidenceBlock(BaseModel):
    """A single block in the evidence chain."""
    timestamp: float = Field(default_factory=time.time)
    agent_id: str
    action: str
    params: Dict[str, Any]
    token_id: Optional[str] = None
    parent_hash: str
    current_hash: str = ""
    signature: str = ""

class DelegationManifest(BaseModel):
    """Manifest for a delegation request or grant."""
    parent_id: str
    child_id: str
    requested_capabilities: Dict[str, CapabilityScope]
    granted_capabilities: Optional[Dict[str, CapabilityScope]] = None
    token: Optional[str] = None
