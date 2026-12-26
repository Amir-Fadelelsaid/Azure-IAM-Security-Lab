"""Review normalized Azure RBAC assignment exports offline."""
import argparse
import json
import re

def audit(assignments):
    findings = []
    seen = set()
    for row in assignments:
        role = row["roleDefinitionName"].strip().casefold()
        scope = row["scope"].rstrip("/").casefold() or "/"
        principal = row["principalId"].casefold()
        key = (principal, role, scope)
        broad = scope == "/" or bool(re.fullmatch(r"/subscriptions/[^/]+|/providers/microsoft.management/managementgroups/[^/]+", scope))
        if broad and role in {"owner", "contributor", "user access administrator", "role based access control administrator"}:
            findings.append({"principal": principal, "role": role, "scope": scope, "finding": "broad-privileged-role"})
        if key in seen:
            findings.append({"principal": principal, "role": role, "scope": scope, "finding": "duplicate-assignment-record"})
        seen.add(key)
    return findings

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assignments")
    args = parser.parse_args()
    with open(args.assignments, encoding="utf-8") as source:
        print(json.dumps(audit(json.load(source)), indent=2))
