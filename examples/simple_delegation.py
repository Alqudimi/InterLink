from interlink.sdk.agent import InterLinkAgent
from interlink.sdk.guard import InterLinkGuard
from interlink.utils.models import CapabilityScope
from rich.console import Console
from rich.table import Table

console = Console()

def main():
    console.print("[bold blue]InterLink: Secure Agent-to-Agent Delegation Demo[/bold blue]\n")

    # 1. Initialize Agents
    parent = InterLinkAgent("researcher-agent")
    child = InterLinkAgent("file-worker-agent")
    
    console.print(f"Initialized Parent Agent: [green]{parent.agent_id}[/green]")
    console.print(f"Initialized Child Agent: [green]{child.agent_id}[/green]\n")

    # 2. Define Capabilities
    # The child is allowed to READ files in the /data directory
    data_read_scope = CapabilityScope(
        resources=["/data/*"],
        actions=["read"],
        constraints={"max_size_mb": 10}
    )
    
    capabilities = {"file_system": data_read_scope}

    # 3. Parent delegates to Child
    console.print("Parent is delegating [bold]file_system:read[/bold] on [bold]/data/*[/bold] to Child...")
    token_str = parent.delegate(
        child_id=child.agent_id,
        capabilities=capabilities,
        ttl=300
    )
    console.print(f"Generated CapToken: [dim]{token_str[:50]}...[/dim]\n")

    # 4. Initialize Guard (representing the tool provider)
    # The guard needs the Parent's public key to verify tokens issued by the Parent
    guard = InterLinkGuard(parent.verify_key)

    # 5. Define a mock tool function
    def read_file_tool(path: str):
        return f"Content of {path}: [Mock Data]"

    # 6. Child tries to use the tool with the token
    console.print("Child Agent attempting to read [bold]/data/report.txt[/bold]...")
    try:
        result = guard.verify_and_execute(
            token_str=token_str,
            tool_name="file_system",
            action="read",
            resource="/data/report.txt",
            func=read_file_tool,
            path="/data/report.txt"
        )
        console.print(f"Result: [green]{result}[/green]\n")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]\n")

    # 7. Child tries to perform an unauthorized action (WRITE)
    console.print("Child Agent attempting to write to [bold]/data/malicious.sh[/bold]...")
    try:
        guard.verify_and_execute(
            token_str=token_str,
            tool_name="file_system",
            action="write",
            resource="/data/malicious.sh",
            func=lambda: "Written",
        )
    except Exception as e:
        console.print(f"Expected Error: [red]{e}[/red]\n")

    # 8. Show Evidence Chain
    console.print("[bold]Parent Agent Evidence Chain:[/bold]")
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Action")
    table.add_column("Params")
    table.add_column("Hash (Short)")

    for block in parent.evidence.chain:
        table.add_row(
            block.action,
            str(block.params),
            block.current_hash[:12]
        )
    
    console.print(table)
    
    if parent.evidence.verify_chain():
        console.print("\n[bold green]✓ Evidence chain integrity verified![/bold green]")

if __name__ == "__main__":
    main()
