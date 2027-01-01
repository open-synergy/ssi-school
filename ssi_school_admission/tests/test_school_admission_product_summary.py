# Copyright 2024 OpenSynergy Indonesia
# Copyright 2024 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolAdmissionProductSummary(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover the aggregated product summary of ``school_admission``."""

    def test_admission_product_summary(self):
        """Run the admission product summary scenario."""
        self.run_yaml_scenario("test_data_admission_product_summary.yaml")

    def test_name_search_by_product(self):
        """Search ``school_admission_product_summary`` records by name.

        Pure Python: trigger P1 (L-01), ``action: call`` discards the
        value returned by ``name_search``.
        """
        self.run_yaml_scenario("test_data_admission_product_summary.yaml")
        model = self.env["school_admission_product_summary"]
        found = model.name_search("Admission Fee APS1")
        self.assertTrue(found)
        self.assertIn("Admission Fee APS1", found[0][1])
        self.assertEqual(model.name_search("NO SUCH RECORD 531"), [])
