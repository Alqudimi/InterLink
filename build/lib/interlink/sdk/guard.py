from typing import Any, Callable, Dict, Optional
from interlink.core.token import CapToken
from nacl.signing import VerifyKey

class InterLinkGuard:
    def __init__(self, verify_key: VerifyKey):
        self.verify_key = verify_key

    def verify_and_execute(
        self,
        token_str: str,
        tool_name: str,
        action: str,
        resource: str,
        func: Callable[..., Any],
        *args,
        **kwargs
    ) -> Any:
        """Verify the token and execute the tool if authorized."""
        try:
            token = CapToken.decode(token_str, self.verify_key)
            
            if not token.has_capability(tool_name, action, resource):
                raise PermissionError(
                    f"Agent {token.payload.sub} is not authorized for {action} on {resource} via {tool_name}"
                )
            
            # Execute the tool
            result = func(*args, **kwargs)
            return result
            
        except Exception as e:
            raise PermissionError(f"Authorization failed: {str(e)}")

def require_capability(guard: InterLinkGuard, tool_name: str, action: str):
    """Decorator to enforce capability checks on tool functions."""
    def decorator(func: Callable):
        def wrapper(token_str: str, resource: str, *args, **kwargs):
            return guard.verify_and_execute(
                token_str, tool_name, action, resource, func, resource, *args, **kwargs
            )
        return wrapper
    return decorator
