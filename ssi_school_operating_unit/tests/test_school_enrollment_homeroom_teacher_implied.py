# Copyright 2025 OpenSynergy Indonesia
# Copyright 2025 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolEnrollmentHomeroomTeacherImplied(
    YamlTransactionCase
):  # pylint: disable=too-few-public-methods
    """Test the implied chain of enrollment data ownership groups."""

    def test_school_enrollment_homeroom_teacher_implied(self):
        """Run the Homeroom Teacher implied chain scenario.

        The Operating Unit group must imply the Homeroom Teacher group,
        and the Company group must reach it transitively.
        """
        self.run_yaml_scenario(
            "test_data_school_enrollment_homeroom_teacher_implied.yaml"
        )
