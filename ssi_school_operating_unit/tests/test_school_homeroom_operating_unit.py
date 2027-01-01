# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolHomeroomOperatingUnit(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Cover deriving the Homeroom ``operating_unit_id`` from the school."""

    def test_school_homeroom_operating_unit(self):
        """Run every Homeroom operating unit derivation scenario."""
        self.run_yaml_scenario("test_data_school_homeroom_operating_unit.yaml")
