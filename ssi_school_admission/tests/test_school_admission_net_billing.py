# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from unittest.mock import patch

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged
from odoo.tools import float_compare, float_is_zero


@tagged("post_install", "-at_install")
class TestSchoolAdmissionNetBilling(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the net billing breakdown of the admission header.

    The scenarios exercise ``amount_deduction``, ``amount_net``,
    ``amount_deducted``, ``amount_deduction_pending``,
    ``amount_payment``, ``amount_other_credit``, and
    ``amount_outstanding`` on ``school_admission``: a bank payment,
    a credit from a general journal, a term without invoice, and a
    cancelled term with a paid invoice.
    """

    def test_admission_net_billing(self):
        """Run every net billing scenario against the fixtures."""
        self.run_yaml_scenario("test_data_admission_net_billing.yaml")

    def test_admission_term_billing(self):
        """Run the billing breakdown scenario per payment term."""
        self.run_yaml_scenario("test_data_admission_term_billing.yaml")

    def test_term_payment_in_foreign_currency(self):
        """Measure payments in the currency of the invoice.

        Pure Python: trigger P2 (L-04), the YAML assertion has no float
        tolerance for a converted amount.
        """
        self.run_yaml_scenario("test_data_admission_term_currency.yaml")
        term = self.env["school_admission_payment_term"].search(
            [("name", "=", "Admission Term A ADTB1")]
        )
        term.invalidate_cache()
        rounding = term.currency_id.rounding
        self.assertEqual(term.currency_id.name, "XTS")
        self.assertEqual(
            float_compare(
                term.amount_payment, term.amount_total, precision_rounding=rounding
            ),
            0,
        )
        self.assertTrue(
            float_is_zero(term.amount_other_credit, precision_rounding=rounding)
        )

    def test_header_sums_term_deduction_hooks(self):
        """Feed the header from the deduction hooks of the terms.

        Pure Python: trigger P6 (L-15), the extension hooks have to be
        patched to stand in for an extension module.
        """
        self.run_yaml_scenario("test_data_admission_term_hooks.yaml")
        terms = self.env["school_admission_payment_term"].search(
            [("name", "like", "ADTB1")]
        )
        self.assertEqual(len(terms), 2)
        admission = terms.mapped("admission_id")
        model_class = type(terms)
        with patch.object(
            model_class, "_get_amount_deduction", lambda self: 100.0
        ), patch.object(model_class, "_get_amount_deducted", lambda self: 40.0):
            for name in ("amount_deduction", "amount_deducted"):
                self.env.add_to_compute(terms._fields[name], terms)
                self.env.add_to_compute(admission._fields[name], admission)
            terms.flush()
            admission.flush()
        self.assertEqual(admission.amount_deduction, 200.0)
        self.assertEqual(admission.amount_deducted, 80.0)

    def test_header_has_no_deduction_hook(self):
        """Keep the deduction hooks on the payment term only.

        Pure Python: trigger P1 (L-01), the scenario language cannot
        tell whether a model has a method.
        """
        admission_model = self.env["school_admission"]
        self.assertFalse(hasattr(admission_model, "_get_amount_deduction"))
        self.assertFalse(hasattr(admission_model, "_get_amount_deducted"))
