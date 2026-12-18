# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiSchoolHomeroomTeacherChange(HttpSavepointCase):
    """Tour tests for the ``school_homeroom_teacher_change`` instructions."""

    @classmethod
    def setUpClass(cls):
        """Create every Pre-Condition fixture required by the tours.

        Each tour gets its own isolated grade type, school, grade, grade
        class, academic year and term, plus an open Homeroom led by an
        old teacher, so that state-changing tours never interfere with
        each other's data. The Homeroom number is set manually to a
        unique literal that the tour uses to find the record.
        """
        super().setUpClass()
        cls.admin = cls.env.ref("base.user_admin")

        # Reason is required on the document: picked by 01-create.md and
        # pre-set on every fixture document created below.
        cls.change_reason = cls.env["school_homeroom_teacher_change_reason"].create(
            {
                "name": "TOUR HTC Reason",
                "code": "TOUR-HTC-REASON",
            }
        )

        # Config Pre-Condition shared by 10-cancel.md.
        cls.cancel_reason = cls.env["base.cancel_reason"].create(
            {
                "name": "TOUR HTC Cancel Reason",
                "code": "TOUR-HTC-CANCEL",
                "global_use": True,
            }
        )

        # 01-create.md -- no document is pre-created; the tour creates it.
        cls.data_create = cls._create_open_homeroom("CR", "Create")

        # 04-confirm.md -- Draft document to confirm.
        data_co = cls._create_open_homeroom("CO", "Confirm")
        cls.change_confirm = cls._create_change(data_co)

        # 05-approve.md -- Waiting for Approval document to approve.
        data_ap = cls._create_open_homeroom("AP", "Approve")
        cls.change_approve = cls._create_change(data_ap)
        cls.change_approve.with_user(cls.admin).action_confirm()

        # 10-cancel.md -- Waiting for Approval document to cancel.
        data_cn = cls._create_open_homeroom("CN", "Cancel")
        cls.change_cancel = cls._create_change(data_cn)
        cls.change_cancel.with_user(cls.admin).action_confirm()

    @classmethod
    def _create_teacher(cls, code, name):
        """Create one teacher with its own employee.

        :param code: unique teacher code.
        :param name: teacher name, also used by the tour markers.
        :return: the created ``school_teacher`` record.
        """
        employee = cls.env["hr.employee"].create({"name": "%s Employee" % name})
        return cls.env["school_teacher"].create(
            {"name": name, "code": code, "employee_id": employee.id}
        )

    @classmethod
    def _create_open_homeroom(cls, suffix, label):
        """Build one isolated Homeroom brought to the open state.

        :param suffix: short unique code suffix for this fixture set.
        :param label: action label used to build the tour markers.
        :return: dict with the created records, keyed by role.
        """
        grade_type = cls.env["school_grade_type"].create(
            {
                "name": "TOUR HTC Grade Type %s" % suffix,
                "code": "GTHT%s" % suffix,
                "sequence": 10,
            }
        )
        school = cls.env["school"].create(
            {
                "name": "TOUR HTC School %s" % suffix,
                "code": "SCHT%s" % suffix,
                "grade_type_id": grade_type.id,
            }
        )
        grade = cls.env["school_grade"].create(
            {
                "name": "TOUR HTC Grade %s" % suffix,
                "code": "GHT%s" % suffix,
                "sequence": 10,
                "type_id": grade_type.id,
            }
        )
        grade_class = cls.env["school_grade_class"].create(
            {
                "name": "TOUR HTC %s Class A" % label,
                "code": "CLHT%sA" % suffix,
                "school_id": school.id,
                "grade_id": grade.id,
                "capacity": 30,
            }
        )
        year = cls.env["school_academic_year"].create(
            {
                "name": "TOUR HTC Year %s" % suffix,
                "code": "AYHT%s" % suffix,
                "date_start": "2024-07-01",
                "date_end": "2025-06-30",
            }
        )
        term = cls.env["school_academic_term"].create(
            {
                "name": "TOUR HTC Term %s" % suffix,
                "code": "TMHT%s" % suffix,
                "date_start": "2024-07-01",
                "date_end": "2024-12-31",
                "year_id": year.id,
                "enrollment_state": "open",
            }
        )
        old_teacher = cls._create_teacher(
            "TOHT%sO" % suffix, "TOUR HTC %s Old Teacher" % label
        )
        new_teacher = cls._create_teacher(
            "TOHT%sN" % suffix, "TOUR HTC %s New Teacher" % label
        )
        homeroom = cls.env["school_homeroom"].create(
            {
                "name": "TOURHTC-%s-HR" % suffix,
                "date": "2024-07-01",
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "school_id": school.id,
                "grade_id": grade.id,
                "grade_class_id": grade_class.id,
                "teacher_id": old_teacher.id,
                "capacity": 30,
            }
        )
        homeroom.with_user(cls.admin).action_confirm()
        homeroom.invalidate_cache()
        homeroom.with_user(cls.admin).action_approve_approval()
        return {
            "homeroom": homeroom,
            "old_teacher": old_teacher,
            "new_teacher": new_teacher,
        }

    @classmethod
    def _create_change(cls, data):
        """Create a Draft teacher change document for ``data``.

        :param data: dict returned by ``_create_open_homeroom``.
        :return: the created ``school_homeroom_teacher_change`` record.
        """
        return cls.env["school_homeroom_teacher_change"].create(
            {
                "date": "2024-07-10",
                "homeroom_id": data["homeroom"].id,
                "new_teacher_id": data["new_teacher"].id,
                "date_effective": "2024-07-15",
                "reason_id": cls.change_reason.id,
                "user_id": cls.admin.id,
            }
        )

    def test_create(self):
        """Run the create tour for ``school_homeroom_teacher_change``.

        IK: docs/school_homeroom_teacher_change/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_school_homeroom_teacher_change_create",
            login="admin",
        )

    def test_confirm(self):
        """Run the confirm tour for ``school_homeroom_teacher_change``.

        IK: docs/school_homeroom_teacher_change/04-confirm.md
        """
        self.start_tour(
            "/web",
            "ssi_school_school_homeroom_teacher_change_confirm",
            login="admin",
        )

    def test_approve(self):
        """Run the approve tour for ``school_homeroom_teacher_change``.

        IK: docs/school_homeroom_teacher_change/05-approve.md
        """
        self.start_tour(
            "/web",
            "ssi_school_school_homeroom_teacher_change_approve",
            login="admin",
        )

    def test_cancel(self):
        """Run the cancel tour for ``school_homeroom_teacher_change``.

        IK: docs/school_homeroom_teacher_change/10-cancel.md
        """
        self.start_tour(
            "/web",
            "ssi_school_school_homeroom_teacher_change_cancel",
            login="admin",
        )
