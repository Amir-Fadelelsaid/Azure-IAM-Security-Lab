import unittest
from audit_rbac import audit

def row(role="Owner", scope="/subscriptions/example", principal="synthetic-user"):
    return {"roleDefinitionName": role, "scope": scope, "principalId": principal}

class RBACTests(unittest.TestCase):
    def test_owner(self):
        self.assertEqual(audit([row()])[0]["finding"], "broad-privileged-role")
    def test_reader(self):
        self.assertEqual(audit([row("Reader")]), [])
    def test_resource_group(self):
        self.assertEqual(audit([row(scope="/subscriptions/example/resourceGroups/lab")]), [])
    def test_management_group(self):
        self.assertEqual(len(audit([row("User Access Administrator", "/providers/Microsoft.Management/managementGroups/example")])), 1)
    def test_duplicate(self):
        self.assertEqual(audit([row("Reader"), row("reader")])[0]["finding"], "duplicate-assignment-record")
    def test_distinct_principals(self):
        self.assertEqual(audit([row("Reader"), row("Reader", principal="other")]), [])
    def test_empty(self):
        self.assertEqual(audit([]), [])

if __name__ == "__main__":
    unittest.main(verbosity=2)
