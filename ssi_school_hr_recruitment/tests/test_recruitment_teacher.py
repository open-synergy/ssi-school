# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestRecruitmentTeacher(YamlTransactionCase):  # pylint: disable=R0903
    """Cover the teacher and non teacher recruitment duration.

    The scenario checks the unique key of the duration rows and the
    duration picked by vacancies of teacher and non teacher jobs.
    """

    def test_recruitment_teacher(self):
        """Run the teacher and non teacher duration scenario."""
        self.run_yaml_scenario("test_data_recruitment_teacher.yaml")
