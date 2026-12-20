# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolStudentHealthExamination(HttpSavepointCase):
    """Tour test for the ``school_student`` Health tab delta."""

    @classmethod
    def setUpClass(cls):
        """Create the student opened by the edit tour.

        ``base.user_admin`` belongs to the ``Student Health`` group, so the
        Health tab is visible without an extra grant.
        """
        super().setUpClass()
        grade_type = cls.env["school_grade_type"].create(
            {"name": "TOUR SE Grade Type", "code": "TOURSEGT", "sequence": 10}
        )
        school = cls.env["school"].create(
            {
                "name": "TOUR SE SCHOOL",
                "code": "TOURSESCH",
                "grade_type_id": grade_type.id,
            }
        )
        contact = cls.env["res.partner"].create({"name": "TOUR STUDENT EXAM CONTACT"})
        cls.student = cls.env["school_student"].create(
            {
                "name": "TOUR STUDENT EXAM EDIT",
                "code": "/",
                "contact_id": contact.id,
                "school_id": school.id,
            }
        )

    def test_edit(self):
        """Run the Health tab delta tour for the edit form.

        IK: docs/school_student/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_student_edit",
            login="admin",
        )
