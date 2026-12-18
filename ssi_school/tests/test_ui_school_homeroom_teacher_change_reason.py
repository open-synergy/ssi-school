# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolHomeroomTeacherChangeReason(HttpSavepointCase):
    """Tour tests for ``school_homeroom_teacher_change_reason``."""

    def test_create(self):
        """Run the create tour for the teacher change reason master.

        IK: docs/school_homeroom_teacher_change_reason/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_school_homeroom_teacher_change_reason_create",
            login="admin",
        )
