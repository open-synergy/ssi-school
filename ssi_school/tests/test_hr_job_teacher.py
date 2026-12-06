# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestHrJobTeacher(YamlTransactionCase):  # pylint: disable=too-few-public-methods
    """Cover the teacher job family configuration and ``is_teacher``.

    The scenarios check that the Settings form stores the teacher job
    families on the company and that ``hr.job.is_teacher`` follows the
    configuration and the job family level of the job position.
    """

    def test_teacher_job_family(self):
        """Run the teacher job family and is_teacher scenarios."""
        self.run_yaml_scenario("test_data_hr_job_teacher.yaml")
