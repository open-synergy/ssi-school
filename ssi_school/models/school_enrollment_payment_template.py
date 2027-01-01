# Copyright 2023 OpenSynergy Indonesia
# Copyright 2023 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolEnrollmentPaymentTemplate(
    models.Model
):  # pylint: disable=too-few-public-methods
    """
    A payment billing template for school enrollments.
    Stores standard billing structures that can be automatically applied to an
    enrollment. Templates can be general or specific based on a combination of
    academic term, school, and grade level. The template structure consists of
    one or more payment terms (term_ids), each containing product/fee detail lines.
    """

    _name = "school_enrollment_payment_template"
    _inherit = ["mixin.master_data"]
    _description = "School Enrollment Payment Template"

    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        required=False,
        help=(
            "The academic term this template is based on. "
            "Leave empty if applicable to all terms."
        ),
    )
    school_id = fields.Many2one(
        string="School",
        comodel_name="school",
        required=False,
        help=(
            "The school using this template. "
            "Leave empty if applicable to all schools."
        ),
    )
    grade_type_id = fields.Many2one(
        string="Grade Type",
        comodel_name="school_grade_type",
        related="school_id.grade_type_id",
        store=True,
        help=(
            "The education level type, automatically populated "
            "from the selected school."
        ),
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        required=False,
        help=(
            "The specific grade level targeted by this template. "
            "Will be reset if the school is changed."
        ),
    )
    is_default = fields.Boolean(
        string="Default",
        default=False,
        help=(
            "If enabled, this template is used automatically when a "
            "Homeroom generates enrollments matching its Academic "
            "Term/School/Grade scope."
        ),
    )
    journal_id = fields.Many2one(
        string="Receivable Journal",
        comodel_name="account.journal",
        required=False,
        help=(
            "Default receivable journal copied into the enrollment "
            "when this template is selected."
        ),
    )
    receivable_account_id = fields.Many2one(
        string="Receivable Account",
        comodel_name="account.account",
        required=False,
        help=(
            "Default receivable account copied into the enrollment "
            "when this template is selected."
        ),
    )
    customer_invoice_type_id = fields.Many2one(
        string="Customer Invoice Type",
        comodel_name="customer_invoice_type",
        required=True,
        ondelete="restrict",
        help=(
            "Customer invoice type used for every customer invoice "
            "generated from the payment terms of an enrollment that "
            "uses this template."
        ),
    )
    auto_confirm_customer_invoice = fields.Boolean(
        string="Auto Confirm Customer Invoice",
        default=False,
        help=(
            "If enabled, the customer invoice created from a payment "
            "term is immediately confirmed instead of being left in "
            "draft."
        ),
    )
    revenue_recognition = fields.Boolean(
        string="Revenue Recognition",
        default=False,
        help=(
            "If enabled, enrollments using this template post one "
            "journal entry when they reach Done, moving the amount of "
            "every invoiced payment term detail that carries a Final "
            "Account from its temporary account to that Final Account."
        ),
    )
    recognition_journal_id = fields.Many2one(
        string="Recognition Journal",
        comodel_name="account.journal",
        required=False,
        help=(
            "Default journal for the Revenue Recognition entry, copied "
            "into the enrollment when this template is selected."
        ),
    )
    term_ids = fields.One2many(
        string="Payment Terms",
        comodel_name="school_enrollment_payment_template.term",
        inverse_name="template_id",
        copy=True,
        help=(
            "List of payment periods in this template that "
            "will be applied to the enrollment."
        ),
    )
    product_selection_method = fields.Selection(
        default="domain",
        selection=[("manual", "Manual"), ("domain", "Domain"), ("code", "Python Code")],
        string="Product Selection Method",
        required=True,
        help=(
            "How the allowed products for this template's fee lines "
            "are determined: a manual list, a search domain, or Python code."
        ),
    )
    product_ids = fields.Many2many(
        comodel_name="product.product",
        relation="rel_enrollment_payment_template_2_product",
        column1="template_id",
        column2="product_id",
        string="Products",
        help="Manually selected products allowed on this template's fee lines.",
    )
    product_domain = fields.Text(
        default="[]",
        string="Product Domain",
        help="Search domain used to determine allowed products.",
    )
    product_python_code = fields.Text(
        default="result = []",
        string="Product Python Code",
        help="Python code that sets `result` to the allowed product recordset.",
    )

    @api.constrains("recognition_journal_id", "journal_id")
    def _check_recognition_journal_differs(self):
        """Keep the recognition journal apart from the invoice journal.

        The recognition move is numbered by its journal sequence, which
        collides with the numbers of the invoices posted in the same
        journal.

        :raises ValidationError: when both fields hold the same journal
        :return: None
        """
        for record in self:
            journal = record.recognition_journal_id
            if journal and journal == record.journal_id:
                error_message = (
                    _(
                        """
Context: Set payment template recognition journal
Database ID: %s
Problem: Recognition Journal '%s' is also the Receivable Journal
Solution: Select a Recognition Journal other than the Receivable Journal
"""
                    )
                    % (record.id, journal.name)
                )
                raise ValidationError(error_message)

    @api.onchange("school_id")
    def onchange_grade_id(self):
        self.grade_id = False
