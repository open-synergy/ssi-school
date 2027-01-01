# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolHomeroomTeacherHistory(models.Model):
    # pylint: disable=too-few-public-methods
    """
    Detail record of a Homeroom: one row per period in which a teacher
    served as the homeroom teacher. Rows are written by code only, when
    the Homeroom is opened and when a Homeroom Teacher Change document is
    done, so the sequence of teachers of a Homeroom stays contiguous and
    auditable. The row without an end date is the current teacher.
    """

    _name = "school_homeroom_teacher_history"
    _description = "Homeroom Teacher History"
    _order = "homeroom_id, date_start, id"
    _rec_name = "teacher_id"

    homeroom_id = fields.Many2one(
        string="Homeroom",
        comodel_name="school_homeroom",
        required=True,
        ondelete="cascade",
        index=True,
        help="The Homeroom this history row belongs to.",
    )
    teacher_id = fields.Many2one(
        string="Teacher",
        comodel_name="school_teacher",
        required=True,
        ondelete="restrict",
        help="The teacher who served as homeroom teacher in this period.",
    )
    date_start = fields.Date(
        string="Date Start",
        required=True,
        help="The first day the teacher served as homeroom teacher.",
    )
    date_end = fields.Date(
        string="Date End",
        help=(
            "The last day the teacher served as homeroom teacher. Empty "
            "while the teacher is still the current homeroom teacher."
        ),
    )
    change_id = fields.Many2one(
        string="Change",
        comodel_name="school_homeroom_teacher_change",
        ondelete="restrict",
        help=(
            "The Homeroom Teacher Change document that started this "
            "period. Empty for the row created when the Homeroom was "
            "opened."
        ),
    )
