import uuid
import time
import base64
from typing import Dict, Any, Optional
from interlink.utils.models import CapTokenPayload, CapabilityScope
from interlink.core.crypto import sign_data, verify_signature
from nacl.signing import SigningKey, VerifyKey

class CapToken:
    def __init__(self, payload: CapTokenPayload, signature: Optional[str] = None):
        self.payload = payload
        self.signature = signature

    @classmethod
    def create(
        cls,
        issuer_id: str,
        subject_id: str,
        capabilities: Dict[str, CapabilityScope],
        ttl: int = 3600,
        metadata: Optional[Dict[str, Any]] = None
    ) -> "CapToken":
        """Create a new CapToken instance."""
        now = int(time.time())
        payload = CapTokenPayload(
            iss=issuer_id,
            sub=subject_id,
            cap=capabilities,
            iat=now,
            exp=now + ttl,
            jti=str(uuid.uuid4()),
            metadata=metadata or {}
        )
        return cls(payload=payload)

    def sign(self, signing_key: SigningKey) -> str:
        """Sign the token and return the encoded string."""
        self.signature = sign_data(self.payload.model_dump(), signing_key)
        return self.encode()

    def encode(self) -> str:
        """Encode the token as a string (payload.signature)."""
        if not self.signature:
            raise ValueError("Token must be signed before encoding")
        
        payload_json = self.payload.model_dump_json()
        payload_b64 = base64_encode(payload_json)
        return f"{payload_b64}.{self.signature}"

    @classmethod
    def decode(cls, token_str: str, verify_key: VerifyKey) -> "CapToken":
        """Decode and verify a token string."""
        try:
            parts = token_str.split('.')
            if len(parts) != 2:
                raise ValueError("Invalid token format")
            
            payload_b64, signature = parts
            payload_json = base64_decode(payload_b64)
            payload = CapTokenPayload.model_validate_json(payload_json)
            
            if not verify_signature(payload.model_dump(), signature, verify_key):
                raise ValueError("Invalid token signature")
            
            if payload.exp < time.time():
                raise ValueError("Token has expired")
            
            return cls(payload=payload, signature=signature)
        except Exception as e:
            raise ValueError(f"Token verification failed: {str(e)}")

    def has_capability(self, tool_name: str, action: str, resource: str) -> bool:
        """Check if the token grants a specific capability."""
        if tool_name not in self.payload.cap:
            return False
        
        scope = self.payload.cap[tool_name]
        
        # Check action
        if action not in scope.actions and "*" not in scope.actions:
            return False
        
        # Check resource (simple pattern matching)
        if "*" in scope.resources:
            return True
            
        for res_pattern in scope.resources:
            if resource.startswith(res_pattern.replace("*", "")):
                return True
                
        return False

def base64_encode(data: str) -> str:
    return base64.b64encode(data.encode('utf-8')).decode('utf-8')

def base64_decode(data: str) -> str:
    import base64
    return base64.b64decode(data.encode('utf-8')).decode('utf-8')
