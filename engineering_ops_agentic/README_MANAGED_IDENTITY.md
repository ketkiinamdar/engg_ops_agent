# Managed Identity update for agent_v3

## Changes
- `agent_v3.py` adds startup logging for manual CLI execution.
- `security/azure_credentials.py` uses `ManagedIdentityCredential` explicitly, with no developer-credential fallback.
- Live investigations authenticate before graph execution and fail closed if token acquisition fails.
- LangSmith records a child run named **Azure Managed Identity Authentication** with safe metadata only.
- The root investigation function is decorated with LangSmith `@traceable`.
- The shared credential is injected into Azure collector functions only when their signatures explicitly accept `credential` or `**kwargs`.

## Important integration boundary
Only `agent_v3.py` and `agentic_workflow.py` were provided. The collector modules (`clients/azure_monitor_client.py` and `clients/azure_finops_client.py`) were not provided. Therefore, this update verifies that the VM Managed Identity can obtain an Azure Resource Manager token and injects the credential where supported. It does not prove every collector uses that credential. Update those client modules to accept `credential` and pass it to their Azure SDK clients. Remove any independent developer-credential fallback if strict VM Managed Identity is required.

Azure DevOps, ServiceNow and SonarCloud are separate integrations; the VM Managed Identity does not automatically authenticate to them.

## VM setup
System-assigned identity: enable VM > Identity > System assigned and leave `AZURE_CLIENT_ID` unset.
User-assigned identity: set `AZURE_CLIENT_ID` to that identity's client ID.

Recommended environment:
```dotenv
DATA_MODE=live
EXECUTION_ENVIRONMENT=Azure VM
LOG_LEVEL=INFO
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=<store securely; do not commit>
LANGSMITH_PROJECT=engineering-operations-agent
```
LangSmith API key is separate from Azure Managed Identity. Store it in Key Vault or a protected environment file.

Install/confirm:
```bash
pip install azure-identity langsmith
```

## Expected log
```text
Starting Engineering Operations Agent; execution_mode=manual_cli
Azure Managed Identity authentication successful (identity_type=System Assigned, execution_environment=Azure VM)
```

## Security and validation
- The token itself is never logged or returned to LangSmith.
- Successful ARM token acquisition does not prove Log Analytics, Cost Management, Key Vault or Storage authorization. Test each collector against its actual resource.
- LangSmith may capture trace inputs/outputs/evidence. Apply your organization's data governance, redaction and retention requirements before sending production/customer information.
