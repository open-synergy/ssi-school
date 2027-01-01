# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolAdmissionFeeAnalysis(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the ``school_admission_fee_analysis`` reporting view."""

    def test_admission_fee_analysis(self):
        """Run every admission fee analysis scenario against the YAML."""
        self.run_yaml_scenario("test_data_admission_fee_analysis.yaml")

    def test_name_search_by_term_name(self):
        """Search ``school_admission_fee_analysis`` records by name.

        Pure Python: trigger P1 (L-01), ``action: call`` discards the
        value returned by ``name_search``.
        """
        self.run_yaml_scenario("test_data_admission_fee_analysis.yaml")
        model = self.env["school_admission_fee_analysis"]
        found = model.name_search("Term AFA1")
        self.assertTrue(found)
        self.assertIn("Term AFA1", found[0][1])
        self.assertEqual(model.name_search("NO SUCH RECORD 531"), [])
