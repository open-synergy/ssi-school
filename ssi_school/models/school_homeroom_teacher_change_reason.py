# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import models


class SchoolHomeroomTeacherChangeReason(models.Model):
    # pylint: disable=too-few-public-methods
    """
    Master data listing the reasons a homeroom teacher can be replaced,
    for example resignation, transfer or long leave. Every Homeroom
    Teacher Change document must reference exactly one reason, so the
    reasons stay a controlled list instead of free text.
    """

    _name = "school_homeroom_teacher_change_reason"
    _inherit = ["mixin.master_data"]
    _description = "Homeroom Teacher Change Reason"
