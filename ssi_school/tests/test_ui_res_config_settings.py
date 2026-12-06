# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiResConfigSettings(HttpSavepointCase):
    """Tour tests for the ``res.config.settings`` work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create the job family chosen in the Settings tour.

        Pre-Condition IK: at least one Job Family already exists.
        ``base.user_admin`` already belongs to the *Settings* group.
        """
        super().setUpClass()
        grade_category = cls.env["hr.job_grade_category"].create(
            {"name": "TOUR Teacher Grade Category", "code": "TOURTGC"}
        )
        grade = cls.env["hr.job_grade"].create(
            {
                "name": "TOUR Teacher Grade",
                "code": "TOURTG",
                "sequence": 10,
                "category_id": grade_category.id,
            }
        )
        cls.job_family = cls.env["hr.job_family"].create(
            {
                "name": "TOUR Teacher Family",
                "code": "TOURTF",
                "min_job_grade_id": grade.id,
                "max_job_grade_id": grade.id,
            }
        )

    def test_configure_teacher_job_families(self):
        """Run the settings tour for ``res.config.settings``.

        IK: docs/res_config_settings/01-configure-teacher-job-families.md
        """
        self.start_tour(
            "/web",
            "ssi_school_res_config_settings_configure_teacher_job_families",
            login="admin",
        )
