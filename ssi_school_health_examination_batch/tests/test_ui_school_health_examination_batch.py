# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


class UiBatchFixtureMixin(object):
    """Fixture builders shared by the examination batch tour tests."""

    @classmethod
    def _build_school(cls, suffix):
        """Build an isolated school hierarchy with an open term.

        :param suffix: short unique code for the fixture set.
        :return: dict with the school hierarchy records.
        """
        env = cls.env
        grade_type = env["school_grade_type"].create(
            {
                "name": "TOUR HEB GT %s" % suffix,
                "code": "TOURHEBGT%s" % suffix,
                "sequence": 10,
            }
        )
        school = env["school"].create(
            {
                "name": "TOUR HEB School %s" % suffix,
                "code": "TOURHEBSC%s" % suffix,
                "grade_type_id": grade_type.id,
            }
        )
        grade = env["school_grade"].create(
            {
                "name": "TOUR HEB Grade %s" % suffix,
                "code": "TOURHEBGR%s" % suffix,
                "sequence": 10,
                "type_id": grade_type.id,
            }
        )
        grade_class = env["school_grade_class"].create(
            {
                "name": "TOUR HEB Class %s" % suffix,
                "code": "TOURHEBCL%s" % suffix,
                "school_id": school.id,
                "grade_id": grade.id,
                "capacity": 30,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "TOUR HEB Year %s" % suffix,
                "code": "TOURHEBAY%s" % suffix,
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
            }
        )
        term = env["school_academic_term"].create(
            {
                "name": "TOUR HEB Term %s" % suffix,
                "code": "TOURHEBTM%s" % suffix,
                "date_start": "2026-01-01",
                "date_end": "2026-06-30",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        return {
            "school": school,
            "grade": grade,
            "grade_class": grade_class,
            "year": year,
            "term": term,
        }

    @classmethod
    def _build_homeroom(cls, suffix):
        """Build an open homeroom named ``TOURHEB-<suffix>``.

        :param suffix: short unique code for the fixture set.
        :return: the open ``school_homeroom``.
        """
        data = cls._build_school(suffix)
        homeroom = cls.env["school_homeroom"].create(
            {
                "date": "2026-01-01",
                "academic_year_id": data["year"].id,
                "academic_term_id": data["term"].id,
                "school_id": data["school"].id,
                "grade_id": data["grade"].id,
                "grade_class_id": data["grade_class"].id,
                "capacity": 30,
            }
        )
        homeroom.write({"name": "TOURHEB-%s" % suffix})
        homeroom.with_user(cls.admin).action_confirm()
        homeroom.invalidate_cache()
        homeroom.with_user(cls.admin).action_approve_approval()
        homeroom.invalidate_cache()
        # A silent approve leaves the homeroom in confirm and empties the
        # dropdown of the batch form: fail here, at the source.
        if homeroom.state != "open":
            raise AssertionError(
                "Homeroom %s is %s, not open" % (homeroom.name, homeroom.state)
            )
        return homeroom

    @classmethod
    def _add_student(cls, homeroom, name):
        """Add a student with an open enrollment in the homeroom.

        :param homeroom: the open ``school_homeroom``.
        :param name: name of the student, unique in the fixture set.
        :return: the created ``school_student``.
        """
        env = cls.env
        contact = env["res.partner"].create({"name": "%s Contact" % name})
        student = env["school_student"].create(
            {
                "name": name,
                "code": "TOURHEB-%s" % name.replace(" ", "")[-24:],
                "contact_id": contact.id,
                "school_id": homeroom.school_id.id,
            }
        )
        enrollment = env["school_enrollment"].create(
            {
                "date": "2026-01-01",
                "academic_year_id": homeroom.academic_year_id.id,
                "academic_term_id": homeroom.academic_term_id.id,
                "school_id": homeroom.school_id.id,
                "grade_id": homeroom.grade_id.id,
                "grade_class_id": homeroom.grade_class_id.id,
                "homeroom_id": homeroom.id,
                "student_id": student.id,
                "currency_id": env.company.currency_id.id,
            }
        )
        enrollment.write({"state": "open"})
        return student

    @classmethod
    def _build_batch(cls, suffix, student_labels=(), generate=False, valued=False):
        """Build a draft batch on a fresh open homeroom.

        :param suffix: short unique code, also the homeroom suffix.
        :param student_labels: names of the students of the homeroom.
        :param generate: generate the examinations of the batch.
        :param valued: fill one choice value on every examination, so
            that the batch can be confirmed.
        :return: the draft ``school_health_examination_batch``.
        """
        homeroom = cls._build_homeroom(suffix)
        for label in student_labels:
            cls._add_student(homeroom, label)
        batch = cls.env["school_health_examination_batch"].create(
            {
                "date": "2026-02-01",
                "homeroom_id": homeroom.id,
                "user_id": cls.admin.id,
            }
        )
        if generate or valued:
            batch.with_user(cls.admin).action_generate_examinations()
        if valued:
            for exam in batch.examination_ids:
                exam.with_user(cls.admin).score_ids.filtered(
                    lambda s: s.aspect_id == cls.aspect_teeth
                ).write({"value_id": cls.value_teeth_good.id})
        return batch

    @classmethod
    def _confirmed_batch(cls, suffix, label):
        """Build a batch that is waiting for approval.

        :param suffix: short unique code.
        :param label: marker of the student name.
        :return: the confirmed batch.
        """
        batch = cls._build_batch(suffix, ["TOUR HEB %s Student 1" % label], valued=True)
        batch.with_user(cls.admin).action_confirm()
        return batch

    @classmethod
    def _setup_common(cls):
        """Create the records shared by every tour fixture."""
        cls.admin = cls.env.ref("base.user_admin")
        cls.aspect_teeth = cls.env.ref(
            "ssi_school_health_examination.school_health_aspect_teeth"
        )
        cls.value_teeth_good = cls.env.ref(
            "ssi_school_health_examination.school_health_aspect_teeth_good"
        )
        cls.cancel_reason = cls.env["base.cancel_reason"].create(
            {
                "name": "TOUR HEB Cancel Reason",
                "code": "TOUR-HEB-CANCEL",
                "global_use": True,
            }
        )


@tagged("post_install", "-at_install")
class TestUiSchoolHealthExaminationBatch(UiBatchFixtureMixin, HttpSavepointCase):
    """Tour tests for the ``school_health_examination_batch`` work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create every Pre-Condition fixture required by the tours.

        Each tour gets its own isolated school hierarchy and homeroom,
        named ``TOURHEB-<code>``, so that state-changing tours never
        interfere with each other's data. ``base.user_admin`` belongs to
        the Validator and the All Data groups of the batch.
        """
        super().setUpClass()
        cls._setup_common()

        # 01-create.md -- an open homeroom without any batch.
        cls._build_homeroom("CR")

        # 02-edit.md -- a Draft batch whose students are not examined yet.
        cls._build_batch("ED", ["TOUR HEB Edit Student 1"])

        # 03-delete.md -- a Draft batch without examination.
        cls._build_batch("DL")

        # 04-confirm.md -- a Draft batch with a value on every examination.
        cls._build_batch("CO", ["TOUR HEB Confirm Student 1"], valued=True)

        # 05-approve.md, 06-reject.md, 10-cancel.md -- Waiting for Approval.
        cls._confirmed_batch("AP", "Approve")
        cls._confirmed_batch("RJ", "Reject")
        cls._confirmed_batch("CN", "Cancel")

        # 12-restart.md -- a Cancelled batch.
        batch = cls._confirmed_batch("RS", "Restart")
        batch.invalidate_cache()
        batch.with_user(cls.admin).action_cancel(cls.cancel_reason)

        # 13-reset-number.md -- a Draft batch with a manual document number.
        batch = cls._build_batch("RN")
        batch.write({"name": "TOUR-HEB-MANUAL-001"})

        # 14-restart-approval.md -- Waiting for Approval whose approval
        # process is stalled (no approval template, no approval record).
        batch = cls._confirmed_batch("RA", "Restart Approval")
        batch.sudo().approval_ids.unlink()
        batch.sudo().write({"approval_template_id": False})

        # 15-print.md -- any state; Config Pre-Condition: a report type.
        cls._build_batch("PR")
        report = cls.env["ir.actions.report"].create(
            {
                "name": "TOUR Health Examination Batch Report",
                "model": "school_health_examination_batch",
                "report_type": "qweb-pdf",
                "report_name": "ssi_school_health_examination_batch.tour_report",
            }
        )
        cls.env["print_document_type"].create(
            {
                "name": "TOUR HEB Print Type",
                "model_id": cls.env["ir.model"]._get_id(
                    "school_health_examination_batch"
                ),
                "report_ids": [(6, 0, [report.id])],
            }
        )

        # 16-reload-template-policy.md -- any state.
        cls._build_batch("RT")

        # 17-generate-examinations.md -- a Draft batch whose homeroom has
        # two students and no examination yet.
        cls._build_batch(
            "GN",
            ["TOUR HEB Generate Student 1", "TOUR HEB Generate Student 2"],
        )

    def test_create(self):
        """Run the create tour for ``school_health_examination_batch``.

        IK: docs/school_health_examination_batch/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_"
            "school_health_examination_batch_create",
            login="admin",
        )

    def test_edit(self):
        """Run the edit tour for ``school_health_examination_batch``.

        IK: docs/school_health_examination_batch/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_school_health_examination_batch_edit",
            login="admin",
        )

    def test_delete(self):
        """Run the delete tour for ``school_health_examination_batch``.

        IK: docs/school_health_examination_batch/03-delete.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_"
            "school_health_examination_batch_delete",
            login="admin",
        )

    def test_confirm(self):
        """Run the confirm tour for ``school_health_examination_batch``.

        IK: docs/school_health_examination_batch/04-confirm.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_"
            "school_health_examination_batch_confirm",
            login="admin",
        )

    def test_approve(self):
        """Run the approve tour for ``school_health_examination_batch``.

        IK: docs/school_health_examination_batch/05-approve.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_"
            "school_health_examination_batch_approve",
            login="admin",
        )

    def test_reject(self):
        """Run the reject tour for ``school_health_examination_batch``.

        IK: docs/school_health_examination_batch/06-reject.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_"
            "school_health_examination_batch_reject",
            login="admin",
        )

    def test_cancel(self):
        """Run the cancel tour for ``school_health_examination_batch``.

        IK: docs/school_health_examination_batch/10-cancel.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_"
            "school_health_examination_batch_cancel",
            login="admin",
        )

    def test_restart(self):
        """Run the restart tour for ``school_health_examination_batch``.

        IK: docs/school_health_examination_batch/12-restart.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_"
            "school_health_examination_batch_restart",
            login="admin",
        )

    def test_reset_number(self):
        """Run the reset document number tour.

        IK: docs/school_health_examination_batch/13-reset-number.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_"
            "school_health_examination_batch_reset_number",
            login="admin",
        )

    def test_restart_approval(self):
        """Run the restart approval process tour.

        IK: docs/school_health_examination_batch/14-restart-approval.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_"
            "school_health_examination_batch_restart_approval",
            login="admin",
        )

    def test_print(self):
        """Run the print tour; it stops once the wizard is displayed.

        The report itself is not generated: the tour only proves that the
        wizard opens and closes, as a download has no completion signal.

        IK: docs/school_health_examination_batch/15-print.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_school_health_examination_batch_print",
            login="admin",
        )

    def test_reload_template_policy(self):
        """Run the reload template policy tour.

        IK: docs/school_health_examination_batch/16-reload-template-policy.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_"
            "school_health_examination_batch_reload_template_policy",
            login="admin",
        )

    def test_generate_examinations(self):
        """Run the generate examinations tour.

        IK: docs/school_health_examination_batch/17-generate-examinations.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_"
            "school_health_examination_batch_generate_examinations",
            login="admin",
        )
