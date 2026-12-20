# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models

# Groups allowed to read the seven health histories of a contact: the
# Partner Health group and the read-only Homeroom Teacher group. The
# Homeroom Teacher group is narrowed to the own homeroom by the
# ``ir.rule`` records on the history models.
HEALTH_HISTORY_GROUPS = (
    "ssi_partner_health.partner_health_group,"
    "ssi_school_health.school_student_health_homeroom_teacher_group"
)


class ResPartner(models.Model):
    # Extension of ``res.partner``: links the contact back to its
    # students (used by the homeroom teacher rules) and widens the
    # groups of the seven health history fields.

    _inherit = "res.partner"

    school_student_ids = fields.One2many(
        string="Students",
        comodel_name="school_student",
        inverse_name="contact_id",
        help="Students whose personal data is held by this contact.",
    )
    height_ids = fields.One2many(
        groups=HEALTH_HISTORY_GROUPS,
    )
    weight_ids = fields.One2many(
        groups=HEALTH_HISTORY_GROUPS,
    )
    head_circumference_ids = fields.One2many(
        groups=HEALTH_HISTORY_GROUPS,
    )
    allergy_ids = fields.One2many(
        groups=HEALTH_HISTORY_GROUPS,
    )
    disease_history_ids = fields.One2many(
        groups=HEALTH_HISTORY_GROUPS,
    )
    medication_ids = fields.One2many(
        groups=HEALTH_HISTORY_GROUPS,
    )
    health_provider_ids = fields.One2many(
        groups=HEALTH_HISTORY_GROUPS,
    )
