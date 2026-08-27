import time
from typing import List, Dict, Any, Optional
from interlink.utils.models import EvidenceBlock
from interlink.core.crypto import compute_hash, sign_data
from nacl.signing import SigningKey

class EvidenceChain:
    def __init__(self, agent_id: str, signing_key: SigningKey):
        self.agent_id = agent_id
        self.signing_key = signing_key
        self.chain: List[EvidenceBlock] = []
        self._initialize_genesis()

    def _initialize_genesis(self):
        """Create the genesis block for the chain."""
        genesis = EvidenceBlock(
            agent_id=self.agent_id,
            action="GENESIS",
            params={},
            parent_hash="0" * 64
        )
        self._seal_block(genesis)
        self.chain.append(genesis)

    def _seal_block(self, block: EvidenceBlock):
        """Compute hash and signature for a block."""
        # We compute hash without the signature field
        block_data = block.model_dump(exclude={"signature", "current_hash"})
        block.current_hash = compute_hash(block_data)
        block.signature = sign_data(block.model_dump(exclude={"signature"}), self.signing_key)

    def add_event(self, action: str, params: Dict[str, Any], token_id: Optional[str] = None) -> EvidenceBlock:
        """Add a new event to the chain."""
        parent_hash = self.chain[-1].current_hash
        block = EvidenceBlock(
            agent_id=self.agent_id,
            action=action,
            params=params,
            token_id=token_id,
            parent_hash=parent_hash
        )
        self._seal_block(block)
        self.chain.append(block)
        return block

    def verify_chain(self) -> bool:
        """Verify the integrity of the entire chain."""
        for i in range(1, len(self.chain)):
            prev = self.chain[i-1]
            curr = self.chain[i]
            
            # Check parent hash link
            if curr.parent_hash != prev.current_hash:
                return False
            
            # Check block hash
            block_data = curr.model_dump(exclude={"signature", "current_hash"})
            if curr.current_hash != compute_hash(block_data):
                return False
                
        return True

    def export_bundle(self) -> List[Dict[str, Any]]:
        """Export the chain as a list of dictionaries."""
        return [block.model_dump() for block in self.chain]
