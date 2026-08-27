from typing import Dict, Any, Optional, List
from interlink.core.crypto import generate_keypair
from interlink.core.token import CapToken
from interlink.core.evidence import EvidenceChain
from interlink.utils.models import CapabilityScope
from nacl.signing import SigningKey, VerifyKey

class InterLinkAgent:
    def __init__(self, agent_id: str, signing_key: Optional[SigningKey] = None):
        self.agent_id = agent_id
        if signing_key:
            self.signing_key = signing_key
            self.verify_key = signing_key.verify_key
        else:
            self.signing_key, self.verify_key = generate_keypair()
            
        self.evidence = EvidenceChain(agent_id, self.signing_key)
        self.active_tokens: Dict[str, CapToken] = {}

    def delegate(
        self,
        child_id: str,
        capabilities: Dict[str, CapabilityScope],
        ttl: int = 3600,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """Delegate capabilities to a child agent and return the signed token string."""
        token = CapToken.create(
            issuer_id=self.agent_id,
            subject_id=child_id,
            capabilities=capabilities,
            ttl=ttl,
            metadata=metadata
        )
        token_str = token.sign(self.signing_key)
        
        # Record delegation in evidence chain
        self.evidence.add_event(
            action="DELEGATE",
            params={
                "child_id": child_id,
                "capabilities": {k: v.model_dump() for k, v in capabilities.items()},
                "token_id": token.payload.jti
            }
        )
        
        return token_str

    def record_action(self, action: str, params: Dict[str, Any], token_id: Optional[str] = None):
        """Record an action in the agent's evidence chain."""
        self.evidence.add_event(action, params, token_id)

    def get_public_key(self) -> str:
        """Return the base64 encoded public key."""
        import base64
        return base64.b64encode(self.verify_key.encode()).decode('utf-8')
