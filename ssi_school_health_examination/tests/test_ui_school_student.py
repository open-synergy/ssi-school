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

        The student has an open enrollment and one draft health examination
        with one score and a note, which the tour opens from the Health tab.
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
        grade = cls.env["school_grade"].create(
            {
                "name": "TOUR SE Grade",
                "code": "TOURSEGR",
                "sequence": 10,
                "type_id": grade_type.id,
            }
        )
        grade_class = cls.env["school_grade_class"].create(
            {
                "name": "TOUR SE Class",
                "code": "TOURSECL",
                "school_id": school.id,
                "grade_id": grade.id,
                "capacity": 30,
            }
        )
        year = cls.env["school_academic_year"].create(
            {
                "name": "TOUR SE Year",
                "code": "TOURSEAY",
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
            }
        )
        term = cls.env["school_academic_term"].create(
            {
                "name": "TOUR SE Term",
                "code": "TOURSETM",
                "date_start": "2026-01-01",
                "date_end": "2026-06-30",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        enrollment = cls.env["school_enrollment"].create(
            {
                "date": "2026-01-01",
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "school_id": school.id,
                "grade_id": grade.id,
                "grade_class_id": grade_class.id,
                "student_id": cls.student.id,
                "currency_id": cls.env.company.currency_id.id,
            }
        )
        enrollment.write({"state": "open"})
        cls.env["school_health_examination"].create(
            {
                "date": "2026-02-01",
                "student_id": cls.student.id,
                "user_id": cls.env.ref("base.user_admin").id,
                "note": "TOUR SE Examination Note",
                "score_ids": [
                    (
                        0,
                        0,
                        {
                            "aspect_id": cls.env.ref(
                                "ssi_school_health_examination."
                                "school_health_aspect_teeth"
                            ).id,
                            "value_id": cls.env.ref(
                                "ssi_school_health_examination."
                                "school_health_aspect_teeth_good"
                            ).id,
                        },
                    )
                ],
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
