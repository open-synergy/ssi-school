# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolHomeroomHomeroomTeacherAccess(YamlTransactionCase):
    """Cover the Homeroom Teacher data ownership of the homeroom.

    The scenario checks that a homeroom teacher reads only the
    homerooms led by the teacher, cannot change them,
    and that the Company group implies the Homeroom Teacher group.
    """

    def test_school_homeroom_teacher_access(self):
        """Run the homeroom teacher access scenario."""
        self.run_yaml_scenario("test_data_school_homeroom_teacher_access.yaml")
