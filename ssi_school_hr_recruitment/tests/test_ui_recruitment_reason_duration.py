# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiRecruitmentReasonDuration(HttpSavepointCase):
    """UI tour test suite for the teacher flag of the durations."""

    @classmethod
    def setUpClass(cls):
        """Prepare the reason category picked by the create tour.

        The configurator group is granted to ``base.user_admin`` by
        ``ssi_hr_recruitment``, so admin can open the menu.
        """
        super().setUpClass()
        cls.env["recruitment_reason_category"].create(
            {"name": "TOUR SRR CREATE", "code": "TOURSRRC"}
        )

    def test_create(self):
        """Run the create tour.

        IK: docs/recruitment_reason_duration/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_hr_recruitment_recruitment_reason_duration_create",
            login="admin",
        )
