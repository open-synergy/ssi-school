# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolEnrollmentTermBilling(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the billing breakdown carried by the payment terms.

    The scenarios exercise the nine billing fields of
    ``school_enrollment_payment_term`` and the sums on the
    enrollment: partial bank payment, draft and cancelled invoices,
    a manual term, a cancelled enrollment, and an invoice in a
    foreign currency.
    """

    def test_enrollment_term_billing(self):
        """Run every term billing scenario against the fixtures."""
        self.run_yaml_scenario("test_data_enrollment_term_billing.yaml")
