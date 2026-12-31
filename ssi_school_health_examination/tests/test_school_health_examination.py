# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase
from psycopg2 import IntegrityError

from odoo.tests import tagged
from odoo.tools import mute_logger


@tagged("post_install", "-at_install")
class TestSchoolHealthAspect(YamlTransactionCase):
    """Cover the ``school_health_aspect`` master data and its values."""

    def test_school_health_aspect(self):
        """Run the aspect master data scenarios."""
        self.run_yaml_scenario("test_data_school_health_aspect.yaml")


@tagged("post_install", "-at_install")
class TestSchoolHealthExamination(YamlTransactionCase):
    """Cover the workflow of ``school_health_examination``.

    Scenarios cover Load Aspects, the score constraints, confirm, approve,
    the measurement lines added when done, cancel with rollback, and the
    ban on deleting an applied document.
    """

    def test_school_health_examination(self):
        """Run the examination workflow scenarios."""
        self.run_yaml_scenario("test_data_school_health_examination.yaml")


@tagged("post_install", "-at_install")
class TestSchoolHealthExaminationAccess(YamlTransactionCase):
    """Cover the access rights around ``school_health_examination``."""

    def test_school_health_examination_access(self):
        """Run the homeroom, Student Health, and group scenarios."""
        self.run_yaml_scenario("test_data_school_health_examination_access.yaml")


@tagged("post_install", "-at_install")
class TestSchoolHealthMeasurementLock(YamlTransactionCase):
    """Cover the lock on the three body measurement histories."""

    def test_school_health_measurement_lock(self):
        """Run the measurement lock scenario."""
        self.run_yaml_scenario("test_data_school_health_measurement_lock.yaml")


@tagged("post_install", "-at_install")
class TestSchoolHealthExaminationContract(YamlTransactionCase):
    """Cover the Python-only contracts of the health examination.

    These are ``school_student._get_health_examination`` and the name
    search of ``school_health_examination_score``.
    """

    def setUp(self):
        """Create a student with an open enrollment and three terms."""
        super().setUp()
        env = self.env
        grade_type = env["school_grade_type"].create(
            {"name": "PY Exam Grade Type", "code": "PYEGT", "sequence": 10}
        )
        school = env["school"].create(
            {"name": "PY Exam School", "code": "PYESC", "grade_type_id": grade_type.id}
        )
        grade = env["school_grade"].create(
            {
                "name": "PY Exam Grade",
                "code": "PYEGR",
                "sequence": 10,
                "type_id": grade_type.id,
            }
        )
        grade_class = env["school_grade_class"].create(
            {
                "name": "PY Exam Class",
                "code": "PYECL",
                "school_id": school.id,
                "grade_id": grade.id,
                "capacity": 30,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "PY Exam Year",
                "code": "PYEAY",
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
            }
        )
        next_year = env["school_academic_year"].create(
            {
                "name": "PY Exam Year 2",
                "code": "PYEAY2",
                "date_start": "2027-01-01",
                "date_end": "2027-12-31",
            }
        )
        self.term = env["school_academic_term"].create(
            {
                "name": "PY Exam Term 1",
                "code": "PYETM1",
                "date_start": "2026-01-01",
                "date_end": "2026-06-30",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        self.other_term = env["school_academic_term"].create(
            {
                "name": "PY Exam Term 2",
                "code": "PYETM2",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        self.empty_term = env["school_academic_term"].create(
            {
                "name": "PY Exam Term 3",
                "code": "PYETM3",
                "date_start": "2027-01-01",
                "date_end": "2027-06-30",
                "year_id": next_year.id,
                "enrollment_state": "open",
            }
        )
        contact = env["res.partner"].create({"name": "PY Exam Contact"})
        self.student = env["school_student"].create(
            {
                "name": "PY Exam Student",
                "code": "PYEST",
                "contact_id": contact.id,
                "school_id": school.id,
            }
        )
        enrollment_vals = {
            "date": "2026-01-01",
            "academic_year_id": year.id,
            "school_id": school.id,
            "grade_id": grade.id,
            "grade_class_id": grade_class.id,
            "student_id": self.student.id,
            "currency_id": env.company.currency_id.id,
        }
        self.enrollment = env["school_enrollment"].create(
            dict(enrollment_vals, academic_term_id=self.term.id)
        )
        self.enrollment.write({"state": "open"})
        self.other_enrollment = env["school_enrollment"].create(
            dict(enrollment_vals, academic_term_id=self.other_term.id)
        )

    def _examination(self, date, state, enrollment=None):
        """Create an examination of the student in the given state."""
        record = self.env["school_health_examination"].create(
            {"date": date, "student_id": self.student.id}
        )
        if enrollment:
            record.write({"enrollment_id": enrollment.id})
        if state != "draft":
            record.write({"state": state})
        return record

    def test_get_health_examination(self):
        """Return the newest done examination of the term, or nothing.

        Python only: the method returns a recordset (P1, L-01).
        """
        old_done = self._examination("2026-01-10", "done")
        new_done = self._examination("2026-03-10", "done")
        self._examination("2026-04-10", "cancel")
        self._examination("2026-05-10", "draft")
        other_done = self._examination("2026-06-10", "done", self.other_enrollment)
        self.assertEqual(
            self.student._get_health_examination(self.term),
            new_done,
            "The newest done examination of the term must win",
        )
        self.assertNotEqual(self.student._get_health_examination(self.term), old_done)
        self.assertEqual(
            self.student._get_health_examination(self.other_term),
            other_done,
            "Examinations of another term must not leak into the term",
        )
        self.assertFalse(
            self.student._get_health_examination(self.empty_term),
            "A term without a done examination must return nothing",
        )

    def test_score_name_search(self):
        """Find a score by a part of the name of its aspect.

        Python only: ``name_search`` returns a value (P1, L-01).
        """
        aspect = self.env.ref(
            "ssi_school_health_examination.school_health_aspect_teeth"
        )
        record = self.env["school_health_examination"].create(
            {
                "date": "2026-02-01",
                "student_id": self.student.id,
                "score_ids": [(0, 0, {"aspect_id": aspect.id})],
            }
        )
        model = self.env["school_health_examination_score"]
        args = [("examination_id", "=", record.id)]
        self.assertEqual(
            model.name_search("eet", args=args),
            [(record.score_ids.id, aspect.display_name)],
            "A part of the aspect name must find the score",
        )
        self.assertFalse(
            model.name_search("no such aspect", args=args),
            "A text that matches no aspect must find nothing",
        )

    def test_get_health_examination_same_date(self):
        """Break a date tie with the highest id.

        Python only: the method returns a recordset (P1, L-01).
        """
        self._examination("2026-03-10", "done")
        second = self._examination("2026-03-10", "done")
        self.assertEqual(self.student._get_health_examination(self.term), second)

    @mute_logger("odoo.sql_db")
    def test_value_in_use_cannot_be_deleted(self):
        """Refuse to delete an aspect value that a score still uses.

        Pure Python: trigger P5, because ``psycopg2.IntegrityError`` of an
        ``ondelete="restrict"`` foreign key is outside the error types
        ``expect_error`` understands (L-22). ``mute_logger`` silences the
        PostgreSQL ERROR line that the log check of the CI would reject.
        """
        value = self.env.ref(
            "ssi_school_health_examination.school_health_aspect_teeth_good"
        )
        aspect = self.env.ref(
            "ssi_school_health_examination.school_health_aspect_teeth"
        )
        record = self.env["school_health_examination"].create(
            {
                "date": "2026-02-01",
                "student_id": self.student.id,
                "score_ids": [(0, 0, {"aspect_id": aspect.id, "value_id": value.id})],
            }
        )
        with self.assertRaises(IntegrityError), self.cr.savepoint():
            value.unlink()
        self.assertEqual(
            record.score_ids.value_id,
            value,
            "The score must keep the value that could not be deleted",
        )
