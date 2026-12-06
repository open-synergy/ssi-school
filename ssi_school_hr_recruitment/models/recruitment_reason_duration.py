# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class RecruitmentReasonDuration(models.Model):
    # Adds the teacher flag to the duration key, so a teacher and a
    # non teacher row can share the same reason category and job grade.
    _inherit = "recruitment_reason_duration"

    is_teacher = fields.Boolean(
        string="Teacher",
        default=False,
        help="Check to apply this duration to vacancies of teacher job "
        "positions. Leave unchecked to apply it to the other vacancies.",
    )

    def _get_duplicate_reason_duration_criteria(self):
        """Add the teacher flag to the key of the duration row.

        :return: search domain
        :rtype: list
        """
        self.ensure_one()
        result = super()._get_duplicate_reason_duration_criteria()
        result.append(("is_teacher", "=", self.is_teacher))
        return result

    @api.constrains("reason_category_id", "job_grade_id", "is_teacher")
    def _check_duplicate_reason_duration(self):
        """Run the duplicate check again when the teacher flag changes.

        The domain comes from ``_get_duplicate_reason_duration_criteria``.
        """
        super()._check_duplicate_reason_duration()
