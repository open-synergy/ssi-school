# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class HrJob(models.Model):
    _inherit = "hr.job"

    is_teacher = fields.Boolean(
        string="Is Teacher",
        compute="_compute_is_teacher",
        compute_sudo=True,
        store=True,
        readonly=True,
        help="Checked when the job family of this job position is one of "
        "the teacher job families configured on its company. It follows "
        "the current configuration and is never checked for a job "
        "position without a company or a job family level.",
    )

    @api.depends(
        "company_id",
        "company_id.teacher_job_family_ids",
        "job_family_level_id",
        "job_family_level_id.job_family_id",
    )
    def _compute_is_teacher(self):
        """Flag job positions whose job family is a teacher family.

        ``is_teacher`` is True when the job family of the job family
        level is listed in ``teacher_job_family_ids`` of the company of
        the job position. It stays False when the job position has no
        company or no job family level.
        """
        for job in self:
            result = False
            job_family = job.job_family_level_id.job_family_id
            if job.company_id and job_family:
                result = job_family in job.company_id.teacher_job_family_ids
            job.is_teacher = result
