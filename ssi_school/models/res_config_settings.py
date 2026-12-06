# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    # No ``default_``/``group_``/``module_`` prefix on purpose: those
    # prefixes make res.config.settings demand ``default_model`` or
    # ``implied_group`` and the Settings form fails to open.
    teacher_job_family_ids = fields.Many2many(
        string="Teacher Job Families",
        comodel_name="hr.job_family",
        related="company_id.teacher_job_family_ids",
        readonly=False,
        help="Job families whose job positions are treated as teacher "
        "positions in the selected company.",
    )
