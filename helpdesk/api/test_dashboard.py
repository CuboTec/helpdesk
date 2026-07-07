from frappe import ValidationError
from frappe.tests.utils import FrappeTestCase

from helpdesk.api.dashboard import (
    build_dashboard_filter_clauses,
    get_conditions_from_filters,
    validate_dashboard_filters,
)


class TestDashboardSQLInjection(FrappeTestCase):
    def test_build_filter_clauses_uses_placeholders(self):
        malicious_team = "x' OR 1=1 --"
        malicious_agent = "admin' OR '1'='1"

        conds, params = build_dashboard_filter_clauses(malicious_team, malicious_agent)

        self.assertIn("%(team)s", conds)
        self.assertIn("%(agent)s", conds)
        self.assertNotIn(malicious_team, conds)
        self.assertNotIn(malicious_agent, conds)
        self.assertEqual(params["team"], malicious_team)
        self.assertEqual(params["agent"], malicious_agent)

    def test_validate_dashboard_filters_rejects_invalid_team(self):
        with self.assertRaises(ValidationError):
            validate_dashboard_filters(team="x' OR 1=1 --")

    def test_validate_dashboard_filters_rejects_invalid_agent(self):
        with self.assertRaises(ValidationError):
            validate_dashboard_filters(agent="admin' OR '1'='1")

    def test_get_conditions_from_filters_parameterized(self):
        malicious_team = "x' OR 1=1 --"
        conds, params = get_conditions_from_filters(
            {
                "from_date": "2024-01-01",
                "to_date": "2024-01-31",
                "team": malicious_team,
            }
        )

        self.assertIn("%(from_date)s", conds)
        self.assertIn("%(team)s", conds)
        self.assertNotIn(malicious_team, conds)
        self.assertEqual(params["team"], malicious_team)

    def test_validate_accepts_empty_filters(self):
        validate_dashboard_filters()
