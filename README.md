# Azure IAM investigation · Authentication and storage access

A cloud user completed MFA and could see storage containers, but Azure denied access to the logs. The investigation separates three questions. Who signed in? Which resources could they see? What data could they read?

## Follow the evidence

| Stage | Evidence | Why it matters |
| --- | --- | --- |
| Establish identity | [Password reset](Iam%20Password%20reset.png) · [Authentication](IAM%20authenticate.png) · [Authenticator](Iam%20Authenticator%20added.png) · [Signed-in user](IAM%20logged%20in%20Azure%20with%20Cloud%20user.png) | Establish the identity used in the access test |
| Check scope | [Subscription](IAM%20Azure%20Subscription%20Overview.png) · [Resource group](IAM%20RG%20Security%20Lab%20resource%20group.png) · [Role assignments](IAM%20Role%20Assignment%20Page%20.png) | Review direct and inherited roles for the lab scope |
| Compare operations | [Containers](Iam%20containers.png) · [Denied request](IAM%20Logs%20dont%20have%20permission.png) | Distinguish resource visibility from reading log data |
| Review monitoring | [Log Analytics](IAM%20Log%20Analytics%20IAM%20Security%20LAB.png) · [Workspace](IAM%20Log%20Analytics%20work%20space%20completed.png) · [Defender connection](IAM%20Microsoft%20Defender%20Worspace%20connected.png) | Identify where to look for follow-up evidence |

## Interpretation

The role exercise compares Reader and Contributor. A management role alone does not establish permission to read blob contents using Microsoft Entra ID. The denial documents the outcome. The screenshot alone cannot isolate the cause.

## Repeatable access check

1. Record the test identity, target container, authentication method and UTC time.
2. Compare resource visibility with a read of one designated test blob using the same identity.
3. Check inherited role assignments and storage network rules. If a read is required, test Storage Blob Data Reader at the container scope in a sandbox.
4. Retry the same read after permissions propagate. Compare it with an out-of-scope container and remove the temporary assignment.

### Optional monitoring query

If Entra sign-in logs are routed to the workspace, replace the example identity and run this KQL. Correlate the timestamp with storage diagnostics to investigate the data request separately.

```kusto
SigninLogs
| where TimeGenerated >= ago(24h)
| where UserPrincipalName =~ "lab-user@example.com"
| project TimeGenerated, AppDisplayName, ResultType, AuthenticationRequirement, CorrelationId
| order by TimeGenerated desc
```

## Automated RBAC review

The [offline Python utility](rbac-audit/audit_rbac.py) reviews normalized role assignment records for selected privileged built-in role names at subscription, management group or root scope, and duplicate records. The [synthetic fixture](rbac-audit/example.json) requires no credentials.

```sh
python3 rbac-audit/audit_rbac.py rbac-audit/example.json
python3 -m unittest discover -s rbac-audit -v
```

[Seven regression tests](rbac-audit/test_audit_rbac.py) cover scope, role, duplicates and empty input. [Automated execution history](https://github.com/Amir-Fadelelsaid/Azure-IAM-Security-Lab/actions/workflows/rbac-audit.yml) records results.

For authorized live review, export role assignments with Azure CLI and normalize the roleDefinitionName, scope and principalId fields. Keep real exports private. This heuristic does not resolve custom roles, group membership, PIM, inherited access or effective permissions. Broad roles may be justified; findings require contextual review. Duplicate records may be export artifacts rather than duplicate Azure assignments.
