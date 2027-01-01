# Copyright 2025 OpenSynergy Indonesia
# Copyright 2025 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolOperatingUnit(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover operating unit support on the school models."""

    def test_school_operating_unit(self):
        """Run every school operating unit scenario."""
        self.run_yaml_scenario("test_data_school_operating_unit.yaml")
