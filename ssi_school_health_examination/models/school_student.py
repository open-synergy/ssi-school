# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolStudent(models.Model):
    # Extension of ``school_student``: lists the health examinations of
    # the student and gives other modules a way to read the latest one.

    _name = "school_student"
    _inherit = ["school_student"]

    health_examination_ids = fields.One2many(
        string="Health Examinations",
        comodel_name="school_health_examination",
        inverse_name="student_id",
        readonly=True,
        groups="ssi_school_health_examination.school_health_examination_viewer_group,"
        "ssi_school_health.school_student_health_homeroom_teacher_group",
        help="Health examinations of the student. Read-only: examinations "
        "are created from the Student Health Examinations menu.",
    )

    def _get_health_examination(self, academic_term):
        """Return the latest done health examination in an academic term.

        Contract for other modules: the done examination of the student
        in ``academic_term`` with the newest date (the highest id on the
        same date). The search runs with the caller's access rights.

        :param academic_term: ``school_academic_term`` record.
        :return: one ``school_health_examination``, or an empty recordset
            when the student has no done examination in the term.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return self.env["school_health_examination"].search(
            [
                ("student_id", "=", self.id),
                ("academic_term_id", "=", academic_term.id),
                ("state", "=", "done"),
            ],
            order="date desc, id desc",
            limit=1,
        )
