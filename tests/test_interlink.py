import pytest
import time
from interlink.sdk.agent import InterLinkAgent
from interlink.sdk.guard import InterLinkGuard
from interlink.utils.models import CapabilityScope
from interlink.core.token import CapToken

def test_agent_initialization():
    agent = InterLinkAgent("test-agent")
    assert agent.agent_id == "test-agent"
    assert agent.signing_key is not None
    assert agent.evidence.verify_chain()

def test_token_delegation_and_verification():
    parent = InterLinkAgent("parent")
    child = InterLinkAgent("child")
    
    scope = CapabilityScope(resources=["/tmp/*"], actions=["read"])
    token_str = parent.delegate(child.agent_id, {"fs": scope})
    
    guard = InterLinkGuard(parent.verify_key)
    
    # Authorized action
    result = guard.verify_and_execute(
        token_str, "fs", "read", "/tmp/file.txt", lambda x: x, "/tmp/file.txt"
    )
    assert result == "/tmp/file.txt"
    
    # Unauthorized action
    with pytest.raises(PermissionError):
        guard.verify_and_execute(
            token_str, "fs", "write", "/tmp/file.txt", lambda x: x, "/tmp/file.txt"
        )

def test_token_expiration():
    parent = InterLinkAgent("parent")
    child = InterLinkAgent("child")
    
    scope = CapabilityScope(resources=["*"], actions=["*"])
    # Token valid for only 1 second
    token_str = parent.delegate(child.agent_id, {"any": scope}, ttl=1)
    
    guard = InterLinkGuard(parent.verify_key)
    
    # Wait for expiration
    time.sleep(2)
    
    with pytest.raises(PermissionError) as excinfo:
        guard.verify_and_execute(
            token_str, "any", "do", "something", lambda: "ok"
        )
    assert "expired" in str(excinfo.value)

def test_evidence_chain_integrity():
    agent = InterLinkAgent("auditor")
    agent.record_action("START", {"task": "audit"})
    agent.record_action("STEP", {"index": 1})
    agent.record_action("END", {"status": "success"})
    
    assert len(agent.evidence.chain) == 4 # Genesis + 3 events
    assert agent.evidence.verify_chain()
    
    # Tamper with the chain
    agent.evidence.chain[1].params["task"] = "hacked"
    assert not agent.evidence.verify_chain()
