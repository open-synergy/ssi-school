# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolStudent(models.Model):
    """
    Exposes the health data of the linked contact (res.partner) on the
    student record, so that school staff can read and maintain it without
    leaving the student form. No health data is stored on the student
    itself: every field below is related to the contact, which remains the
    single source of truth.
    """

    _name = "school_student"
    _inherit = ["school_student"]

    height_ids = fields.One2many(
        string="Heights",
        related="contact_id.height_ids",
        related_sudo=False,
        readonly=False,
        help="Height measurement history of the student, "
        "managed through the linked contact.",
    )
    weight_ids = fields.One2many(
        string="Weights",
        related="contact_id.weight_ids",
        related_sudo=False,
        readonly=False,
        help="Weight measurement history of the student, "
        "managed through the linked contact.",
    )
    head_circumference_ids = fields.One2many(
        string="Head Circumferences",
        related="contact_id.head_circumference_ids",
        related_sudo=False,
        readonly=False,
        help="Head circumference measurement history of the student, "
        "managed through the linked contact.",
    )
    allergy_ids = fields.One2many(
        string="Allergies",
        related="contact_id.allergy_ids",
        related_sudo=False,
        readonly=False,
        help="Allergies recorded for the student, "
        "managed through the linked contact.",
    )
    disease_history_ids = fields.One2many(
        string="Disease History",
        related="contact_id.disease_history_ids",
        related_sudo=False,
        readonly=False,
        help="Disease history recorded for the student, "
        "managed through the linked contact.",
    )
    medication_ids = fields.One2many(
        string="Medications",
        related="contact_id.medication_ids",
        related_sudo=False,
        readonly=False,
        help="Medications recorded for the student, "
        "managed through the linked contact.",
    )
    health_provider_ids = fields.One2many(
        string="Health Providers",
        related="contact_id.health_provider_ids",
        related_sudo=False,
        readonly=False,
        help="Health care providers recorded for the student, "
        "managed through the linked contact.",
    )
    height = fields.Float(
        string="Height (cm)",
        related="contact_id.height",
        store=True,
        readonly=True,
        help="Latest recorded height (cm) of the student, taken from the "
        "contact. Read-only: change it by adding a height measurement.",
    )
    weight = fields.Float(
        string="Weight (kg)",
        related="contact_id.weight",
        store=True,
        readonly=True,
        help="Latest recorded weight (kg) of the student, taken from the "
        "contact. Read-only: change it by adding a weight measurement.",
    )
    head_circumference = fields.Float(
        string="Head Circumference (cm)",
        related="contact_id.head_circumference",
        store=True,
        readonly=True,
        help="Latest recorded head circumference (cm) of the student, taken "
        "from the contact. Read-only: change it by adding a head "
        "circumference measurement.",
    )
    family_doctor_id = fields.Many2one(
        string="Family Doctor",
        comodel_name="res.partner",
        related="contact_id.family_doctor_id",
        store=True,
        readonly=True,
        help="Family doctor of the student, taken from the contact. "
        "Read-only: change it by adding or reordering a health "
        "provider.",
    )
    health_facility_id = fields.Many2one(
        string="Health Facility",
        comodel_name="res.partner",
        related="contact_id.health_facility_id",
        store=True,
        readonly=True,
        help="Health facility of the student, taken from the contact. "
        "Read-only: change it by adding or reordering a health "
        "provider.",
    )
    # Blood type is health data as well: restrict the two related fields
    # declared by ssi_school to the Student Health group. Only ``groups``
    # is added, every other attribute is inherited.
    blood_type = fields.Selection(
        groups="ssi_school_health.school_student_health_group",
    )
    blood_type_rhesus = fields.Selection(
        groups="ssi_school_health.school_student_health_group",
    )
