# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolHealthExamination(HttpSavepointCase):
    """Tour tests for the ``school_health_examination`` work instructions."""

    @classmethod
    def setUpClass(cls):
        """Create every Pre-Condition fixture required by the tours.

        Each tour gets its own isolated grade type, school, grade, class,
        academic year and term, student, and open enrollment, so that
        state-changing tours never interfere with each other's data.
        ``base.user_admin`` belongs to the Validator group of the document,
        so the confirm, approve, cancel, and restart policies compute True.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")
        cls.aspect_teeth = cls.env.ref(
            "ssi_school_health_examination.school_health_aspect_teeth"
        )
        cls.value_teeth_good = cls.env.ref(
            "ssi_school_health_examination.school_health_aspect_teeth_good"
        )
        cls.cancel_reason = cls.env["base.cancel_reason"].create(
            {
                "name": "TOUR HE Cancel Reason",
                "code": "TOUR-HE-CANCEL",
                "global_use": True,
            }
        )

        # 01-create.md -- only a student with an open enrollment.
        cls._create_open_enrollment("CR", "Create")

        # 02-edit.md, 03-delete.md, 04-confirm.md -- Draft records.
        cls.exam_edit = cls._create_examination("ED", "Edit")
        cls.exam_delete = cls._create_examination("DL", "Delete")
        cls.exam_confirm = cls._create_examination("CO", "Confirm")

        # 05-approve.md, 06-reject.md, 10-cancel.md -- Waiting for Approval.
        for suffix, label in (("AP", "Approve"), ("RJ", "Reject"), ("CN", "Cancel")):
            record = cls._create_examination(suffix, label)
            record.with_user(cls.admin).action_confirm()

        # 12-restart.md -- Cancelled record.
        cls.exam_restart = cls._create_examination("RS", "Restart")
        cls.exam_restart.with_user(cls.admin).action_confirm()
        cls.exam_restart.with_user(cls.admin).action_cancel(cls.cancel_reason)

        # 13-reset-number.md -- Draft record with a manually-set document
        # number (the "name" field is editable in Draft status).
        cls.exam_reset = cls._create_examination("RN", "Reset Number")
        cls.exam_reset.write({"name": "TOUR-HE-MANUAL-001"})

        # 14-restart-approval.md -- Waiting for Approval whose approval
        # process is stalled (no approval template, no approval record).
        cls.exam_restart_approval = cls._create_examination("RA", "Restart Approval")
        cls.exam_restart_approval.with_user(cls.admin).action_confirm()
        cls.exam_restart_approval.sudo().approval_ids.unlink()
        cls.exam_restart_approval.sudo().write({"approval_template_id": False})

        # 15-print.md -- any state; Config Pre-Condition: a report type.
        cls.exam_print = cls._create_examination("PR", "Print")
        report = cls.env["ir.actions.report"].create(
            {
                "name": "TOUR Health Examination Report",
                "model": "school_health_examination",
                "report_type": "qweb-pdf",
                "report_name": "ssi_school_health_examination.tour_exam_report",
            }
        )
        cls.env["print_document_type"].create(
            {
                "name": "TOUR HE Print Type",
                "model_id": cls.env["ir.model"]._get_id("school_health_examination"),
                "report_ids": [(6, 0, [report.id])],
            }
        )

        # 16-reload-template-policy.md -- any state.
        cls.exam_reload = cls._create_examination("RT", "Reload Policy")

        # 17-load-aspects.md -- Draft record without any score.
        cls.exam_load = cls._create_examination("LA", "Load Aspects", scored=False)

    @classmethod
    def _create_open_enrollment(cls, suffix, label):
        """Build one isolated school hierarchy with an open enrollment.

        :param suffix: short unique code suffix for this fixture set.
        :param label: action label used to build the marker names that the
            tour JavaScript searches for (``TOUR HE <label> Student``).
        :return: the created ``school_student``.
        """
        env = cls.env
        grade_type = env["school_grade_type"].create(
            {
                "name": "TOUR HE GT %s" % suffix,
                "code": "TOURHEGT%s" % suffix,
                "sequence": 10,
            }
        )
        school = env["school"].create(
            {
                "name": "TOUR HE School %s" % suffix,
                "code": "TOURHESC%s" % suffix,
                "grade_type_id": grade_type.id,
            }
        )
        grade = env["school_grade"].create(
            {
                "name": "TOUR HE Grade %s" % suffix,
                "code": "TOURHEGR%s" % suffix,
                "sequence": 10,
                "type_id": grade_type.id,
            }
        )
        grade_class = env["school_grade_class"].create(
            {
                "name": "TOUR HE Class %s" % suffix,
                "code": "TOURHECL%s" % suffix,
                "school_id": school.id,
                "grade_id": grade.id,
                "capacity": 30,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "TOUR HE Year %s" % suffix,
                "code": "TOURHEAY%s" % suffix,
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
            }
        )
        term = env["school_academic_term"].create(
            {
                "name": "TOUR HE Term %s" % label,
                "code": "TOURHETM%s" % suffix,
                "date_start": "2026-01-01",
                "date_end": "2026-06-30",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        student_name = "TOUR HE %s Student" % label
        contact = env["res.partner"].create({"name": "%s Contact" % student_name})
        student = env["school_student"].create(
            {
                "name": student_name,
                "code": "TOURHEST%s" % suffix,
                "contact_id": contact.id,
                "school_id": school.id,
            }
        )
        enrollment = env["school_enrollment"].create(
            {
                "date": "2026-01-01",
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "school_id": school.id,
                "grade_id": grade.id,
                "grade_class_id": grade_class.id,
                "student_id": student.id,
                "currency_id": env.company.currency_id.id,
            }
        )
        enrollment.write({"state": "open"})
        return student

    @classmethod
    def _create_examination(cls, suffix, label, scored=True):
        """Create a Draft examination for a fresh student.

        :param suffix: short unique code suffix for the fixture set.
        :param label: marker label, see ``_create_open_enrollment``.
        :param scored: add one filled choice score so the document can be
            confirmed.
        :return: the created ``school_health_examination``.
        """
        student = cls._create_open_enrollment(suffix, label)
        vals = {"date": "2026-02-01", "student_id": student.id}
        if scored:
            vals["score_ids"] = [
                (
                    0,
                    0,
                    {
                        "aspect_id": cls.aspect_teeth.id,
                        "value_id": cls.value_teeth_good.id,
                    },
                )
            ]
        return cls.env["school_health_examination"].create(vals)

    def test_create(self):
        """Run the create tour for ``school_health_examination``.

        IK: docs/school_health_examination/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_examination_create",
            login="admin",
        )

    def test_edit(self):
        """Run the edit tour for ``school_health_examination``.

        IK: docs/school_health_examination/02-edit.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_examination_edit",
            login="admin",
        )

    def test_delete(self):
        """Run the delete tour for ``school_health_examination``.

        IK: docs/school_health_examination/03-delete.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_examination_delete",
            login="admin",
        )

    def test_confirm(self):
        """Run the confirm tour for ``school_health_examination``.

        IK: docs/school_health_examination/04-confirm.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_examination_confirm",
            login="admin",
        )

    def test_approve(self):
        """Run the approve tour for ``school_health_examination``.

        IK: docs/school_health_examination/05-approve.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_examination_approve",
            login="admin",
        )

    def test_reject(self):
        """Run the reject tour for ``school_health_examination``.

        IK: docs/school_health_examination/06-reject.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_examination_reject",
            login="admin",
        )

    def test_cancel(self):
        """Run the cancel tour for ``school_health_examination``.

        IK: docs/school_health_examination/10-cancel.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_examination_cancel",
            login="admin",
        )

    def test_restart(self):
        """Run the restart tour for ``school_health_examination``.

        IK: docs/school_health_examination/12-restart.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_examination_restart",
            login="admin",
        )

    def test_restart_approval(self):
        """Run the restart approval process tour.

        IK: docs/school_health_examination/14-restart-approval.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_examination_restart_approval",
            login="admin",
        )

    def test_load_aspects(self):
        """Run the load aspects tour for ``school_health_examination``.

        IK: docs/school_health_examination/17-load-aspects.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_examination_load_aspects",
            login="admin",
        )

    def test_reset_number(self):
        """Run the reset document number tour.

        IK: docs/school_health_examination/13-reset-number.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_examination_reset_number",
            login="admin",
        )

    def test_reload_template_policy(self):
        """Run the reload template policy tour.

        IK: docs/school_health_examination/16-reload-template-policy.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_examination_reload_template_policy",
            login="admin",
        )

    def test_print(self):
        """Open the Print wizard, then close it, without printing.

        IK: docs/school_health_examination/15-print.md

        Boundary: the tour only proves the ``Select Report To Print``
        wizard opens, because the resulting report action is an
        ``ir.actions.act_url`` download with no DOM finished signal.
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_school_health_examination_print",
            login="admin",
        )
