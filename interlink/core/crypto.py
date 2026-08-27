import hashlib
import json
import base64
from typing import Any, Dict
from nacl.signing import SigningKey, VerifyKey
from nacl.exceptions import BadSignatureError

def generate_keypair():
    """Generate a new Ed25519 keypair."""
    signing_key = SigningKey.generate()
    verify_key = signing_key.verify_key
    return signing_key, verify_key

def sign_data(data: Dict[str, Any], signing_key: SigningKey) -> str:
    """Sign a dictionary of data and return the base64 signature."""
    serialized = json.dumps(data, sort_keys=True).encode('utf-8')
    signed = signing_key.sign(serialized)
    return base64.b64encode(signed.signature).decode('utf-8')

def verify_signature(data: Dict[str, Any], signature: str, verify_key: VerifyKey) -> bool:
    """Verify the signature of a data dictionary."""
    try:
        serialized = json.dumps(data, sort_keys=True).encode('utf-8')
        sig_bytes = base64.b64decode(signature)
        verify_key.verify(serialized, sig_bytes)
        return True
    except (BadSignatureError, Exception):
        return False

def compute_hash(data: Any) -> str:
    """Compute the SHA-256 hash of any JSON-serializable data."""
    serialized = json.dumps(data, sort_keys=True).encode('utf-8')
    return hashlib.sha256(serialized).hexdigest()
