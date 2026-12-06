# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    # Job families that identify teaching positions in this company.
    # Read by ``hr.job.is_teacher``.
    teacher_job_family_ids = fields.Many2many(
        string="Teacher Job Families",
        comodel_name="hr.job_family",
        relation="rel_company_2_teacher_job_family",
        column1="company_id",
        column2="job_family_id",
        help="Job families whose job positions are treated as teacher "
        "positions in this company. A job position is flagged as teacher "
        "when its job family level belongs to one of these job families.",
    )
