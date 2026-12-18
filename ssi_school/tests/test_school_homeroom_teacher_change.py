# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolHomeroomTeacherChange(YamlTransactionCase):
    """Cover the Homeroom Teacher Change document and its reason master.

    The scenarios check the creation rules, the single live document per
    homeroom, the completion that updates the homeroom teacher and its
    history, the stale teacher guard and the first assignment.
    """

    def test_school_homeroom_teacher_change(self):
        """Run the homeroom teacher change scenarios."""
        self.run_yaml_scenario("test_data_school_homeroom_teacher_change.yaml")
