# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class RecruitmentVacancy(models.Model):
    # Classifies the vacancy as teacher or non teacher, and makes the
    # duration row follow that classification.
    _inherit = "recruitment_vacancy"

    @api.depends(
        "company_id",
        "company_id.teacher_job_family_ids",
        "job_id",
        "job_id.job_family_level_id",
        "job_id.job_family_level_id.job_family_id",
    )
    def _compute_is_teacher(self):
        """Flag the vacancies whose job family is a teacher family.

        The job family of the job position is compared with the teacher
        job families of the company of the vacancy. The vacancy stays
        False when the job position has no job family level.
        """
        for record in self:
            result = False
            job_family = record.job_id.job_family_level_id.job_family_id
            if job_family:
                result = job_family in record.company_id.teacher_job_family_ids
            record.is_teacher = result

    is_teacher = fields.Boolean(
        string="Teacher",
        compute="_compute_is_teacher",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="Checked when the job family of the job position is one of "
        "the teacher job families configured on the company of this "
        "vacancy.",
    )

    def _get_reason_duration_criteria(self):
        """Match only the duration rows with the same teacher flag.

        :return: search domain on ``recruitment_reason_duration``
        :rtype: list
        """
        self.ensure_one()
        result = super()._get_reason_duration_criteria()
        result.append(("is_teacher", "=", self.is_teacher))
        return result

    @api.depends("is_teacher")
    def _compute_reason_duration_id(self):
        """Pick the duration row again when the teacher flag changes.

        The selection and the freezing outside the draft state stay in
        ``ssi_hr_recruitment``.
        """
        super()._compute_reason_duration_id()
