from frappe import ValidationError
from frappe.tests.utils import FrappeTestCase

from helpdesk.api.dashboard import validate_dashboard_filters


class TestDashboardSQLInjection(FrappeTestCase):
    def test_validate_dashboard_filters_rejects_invalid_team(self):
        with self.assertRaises(ValidationError):
            validate_dashboard_filters(team="x' OR 1=1 --")

    def test_validate_dashboard_filters_rejects_invalid_agent(self):
        with self.assertRaises(ValidationError):
            validate_dashboard_filters(agent="admin' OR '1'='1")

    def test_validate_accepts_empty_filters(self):
        validate_dashboard_filters()
