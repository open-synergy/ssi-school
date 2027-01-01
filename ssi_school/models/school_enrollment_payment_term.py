# Copyright 2023 OpenSynergy Indonesia
# Copyright 2023 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError

ADDENDUM_LOCK_ALLOWED_FIELDS = {
    "customer_invoice_id",
    "manually_control",
    "locked",
    "sequence",
    # "state" is a system-driven stored compute, never a user input on the
    # form, so allowing it here does not open a way for users to edit a
    # locked term. It has to be on the whitelist so that recomputing it --
    # e.g. from a migration script rebuilding stale rows via
    # ``env.add_to_compute`` -- does not trip on the addendum lock. The
    # gate below still rejects a mixed write such as
    # ``{"state": ..., "name": ...}``.
    "state",
}


class SchoolEnrollmentPaymentTerm(models.Model):
    """
    Represents an actual payment billing term on a specific enrollment.
    SchoolEnrollmentPaymentTerm is a realized instance of a template term applied
    to a specific enrollment. Each term can generate one customer invoice
    (customer_invoice_id) via action_create_invoice. The state is automatically
    computed: draft (enrollment in draft/confirm), uninvoiced (enrollment
    open/done, no customer invoice yet), invoiced (customer invoice created),
    paid (the linked customer invoice is fully paid), manual (manually
    controlled), cancelled (enrollment cancelled).
    Totals (amount_untaxed, amount_tax, amount_total) are computed from detail_ids.
    """

    _name = "school_enrollment_payment_term"
    _description = "School Enrollment Payment Term"
    _order = "sequence, id"

    @api.depends(
        "customer_invoice_id",
        "customer_invoice_id.state",
        "enrollment_id.state",
        "manually_control",
        "detail_ids.voided",
    )
    def _compute_state(self):
        """Derive the billing state from the enrollment and invoice.

        ``draft`` while the enrollment is in ``draft`` or ``confirm``.
        Once the enrollment is ``open`` or ``done`` the value becomes
        ``paid`` when ``customer_invoice_id`` is set and that invoice's
        own ``state`` is ``done``, ``invoiced`` when it is set but not
        yet ``done``, ``voided`` when ``_is_fully_voided`` is true,
        ``manual`` when ``manually_control`` is enabled, and
        ``uninvoiced`` otherwise. Any other enrollment state
        (cancelled, rejected) yields ``cancelled``.

        :return: None
        """
        for record in self:
            if record.enrollment_id.state in ["draft", "confirm"]:
                state = "draft"
            elif record.enrollment_id.state in ["open", "done"]:
                if record.customer_invoice_id:
                    if record.customer_invoice_id.state == "done":
                        state = "paid"
                    else:
                        state = "invoiced"
                elif record._is_fully_voided():  # pylint: disable=protected-access
                    state = "voided"
                elif record.manually_control:
                    state = "manual"
                else:
                    state = "uninvoiced"
            else:
                state = "cancelled"
            record.state = state

    @api.depends(
        "detail_ids",
        "detail_ids.voided",
        "detail_ids.price_subtotal",
        "detail_ids.price_tax",
        "detail_ids.price_total",
    )
    def _compute_total(self):
        """Sum the detail lines into the payment term totals.

        ``amount_untaxed``, ``amount_tax``, and ``amount_total`` are
        the sums of ``price_subtotal``, ``price_tax``, and
        ``price_total`` over the detail lines that are not
        ``voided``; a term without invoiceable detail lines totals
        zero.

        :return: None
        """
        for record in self:
            amount_untaxed = amount_tax = amount_total = 0.0
            for detail in record.detail_ids:
                if detail.voided:
                    continue
                amount_untaxed += detail.price_subtotal
                amount_tax += detail.price_tax
                amount_total += detail.price_total
            record.amount_untaxed = amount_untaxed
            record.amount_tax = amount_tax
            record.amount_total = amount_total

    @api.depends(
        "state",
        "currency_id",
        "amount_total",
        "amount_unrealized",
        "customer_invoice_id",
        "customer_invoice_id.state",
        "enrollment_id",
        (
            "customer_invoice_id.receivable_move_line_id."
            "matched_credit_ids.debit_amount_currency"
        ),
        (
            "customer_invoice_id.receivable_move_line_id."
            "matched_credit_ids.credit_move_id.journal_id.type"
        ),
    )
    def _compute_amount_deduction(self):
        """Compute the billing breakdown of the payment term.

        A ``cancelled`` or ``voided`` term is not counted and gets
        zero in every field. ``amount_paid`` is ``amount_total``
        minus ``amount_unrealized`` only when the customer invoice is
        ``open`` or ``done``, and zero otherwise. ``amount_deduction``
        and ``amount_deducted`` come from the
        ``_get_amount_deduction`` and ``_get_amount_deducted`` hooks.
        ``amount_payment`` sums, in the invoice currency, the
        reconciliations of the invoice receivable journal item whose
        paying journal type is one of ``_get_payment_journal_types``.
        A ``manual`` term is settled outside the system: it is fully
        paid, receives no payment, and its deduction counts as
        deducted. In every case ``amount_paid`` equals
        ``amount_deducted + amount_payment + amount_other_credit``
        and ``amount_outstanding`` equals
        ``amount_net - amount_payment - amount_other_credit``.
        Extension modules add dependencies by overriding this method
        with their own ``@api.depends`` and calling ``super()``.

        :return: None
        """
        for record in self:
            round_ = record._get_amount_rounder()
            total = paid = deduction = deducted = payment = 0.0
            if record.state not in ("cancelled", "voided"):
                total = record.amount_total
                deduction = round_(record._get_amount_deduction())
                if record.state == "manual":
                    paid = total
                    deducted = deduction
                else:
                    deducted = round_(record._get_amount_deducted())
                    invoice = record.customer_invoice_id
                    if invoice and invoice.state in ("open", "done"):
                        paid = round_(total - record.amount_unrealized)
                        payment = round_(record._get_amount_payment())
            residual = round_(total - paid)
            net = round_(total - deduction)
            pending = round_(deduction - deducted)
            record.amount_paid = paid
            record.amount_residual = residual
            record.amount_deduction = deduction
            record.amount_net = net
            record.amount_deducted = deducted
            record.amount_deduction_pending = pending
            record.amount_payment = payment
            record.amount_other_credit = round_(paid - deducted - payment)
            record.amount_outstanding = round_(residual - pending)

    def _get_amount_rounder(self):
        """Return the rounding function of the billing amounts.

        Falls back to the identity while the term has no currency,
        e.g. during an onchange on a new enrollment.

        :return: callable taking and returning a float
        """
        self.ensure_one()
        if self.currency_id:
            return self.currency_id.round
        return float

    def _get_amount_payment(self):
        """Return the payments reconciled to the term invoice.

        Sums ``debit_amount_currency`` -- the invoice currency, like
        ``amount_paid`` -- of the partial reconciliations of the
        invoice receivable journal item whose paying journal type is
        one of ``_get_payment_journal_types``.

        :return: Payments received on the term invoice.
        :rtype: float
        """
        self.ensure_one()
        journal_types = self._get_payment_journal_types()
        line = self.customer_invoice_id.receivable_move_line_id
        partials = line.matched_credit_ids.filtered(
            lambda partial: partial.credit_move_id.journal_id.type in journal_types
        )
        return sum(partials.mapped("debit_amount_currency"))

    def _get_amount_deduction(self):
        """Return the total effective deduction of the term.

        Extension hook, part of the public contract for other
        repositories. The base implementation returns ``0.0``;
        extension modules call ``super()`` and add their own
        deduction, both the part already deducted from the invoice
        and the part not yet deducted.

        :return: Total effective deduction.
        :rtype: float
        """
        self.ensure_one()
        return 0.0

    def _get_amount_deducted(self):
        """Return the deduction already reconciled to the invoice.

        Extension hook, part of the public contract for other
        repositories. The base implementation returns ``0.0``;
        extension modules call ``super()`` and add the deduction
        that is already reconciled to the invoice of this term.

        :return: Deduction already deducted from the invoice.
        :rtype: float
        """
        self.ensure_one()
        return 0.0

    def _get_payment_journal_types(self):
        """Return the journal types that count as real payments.

        Delegates to the enrollment, so the enrollment method stays
        the single override point.

        :return: Journal types whose reconciled credits are payments.
        :rtype: list
        """
        self.ensure_one()
        return self.enrollment_id._get_payment_journal_types()

    def _is_fully_voided(self):
        """Check whether this term has nothing left to invoice.

        Extension point: ``True`` when ``detail_ids`` is not empty
        and ``_get_invoiceable_detail`` returns nothing -- i.e. every
        detail line is ``voided``. A term without any detail line is
        never fully voided; it is simply empty. Modules that add
        another family of billing lines to this term (e.g. an
        extracurricular fee line) should override this single method
        instead of duplicating ``_compute_state`` or
        ``_create_invoice``.

        :return: bool
        """
        self.ensure_one()
        return bool(self.detail_ids) and not self._get_invoiceable_detail()

    def _get_invoiceable_detail(self):
        """Return the detail lines that still need to be invoiced.

        Extension point: filters out ``voided`` lines. Used by
        ``_create_invoice`` in place of ``self.detail_ids`` so a line
        whose amount has already moved to another term is never
        billed twice.

        :return: ``school_enrollment_payment_term_detail`` recordset
        """
        self.ensure_one()
        return self.detail_ids.filtered(lambda detail: not detail.voided)

    enrollment_id = fields.Many2one(
        string="Enrollment",
        comodel_name="school_enrollment",
        ondelete="cascade",
        help="The enrollment that owns this payment term.",
    )
    partner_id = fields.Many2one(
        string="Partner",
        comodel_name="res.partner",
        related="enrollment_id.student_id.contact_id",
        store=True,
        help=(
            "The student's contact partner, automatically "
            "populated from the enrollment."
        ),
    )
    name = fields.Char(
        string="Term",
        required=True,
        help=(
            "Name of the payment period, "
            "e.g. 'Registration Fee' or 'Monthly Tuition'."
        ),
    )
    sequence = fields.Integer(
        string="Sequence",
        required=True,
        default=5,
        help=(
            "Order of the payment period within the enrollment. "
            "Lower values appear first."
        ),
    )
    currency_id = fields.Many2one(
        string="Currency",
        comodel_name="res.currency",
        related="enrollment_id.currency_id",
        store=True,
        required=False,
        help="The billing currency, automatically taken from the enrollment.",
    )
    pricelist_id = fields.Many2one(
        string="Pricelist",
        comodel_name="product.pricelist",
        related="enrollment_id.pricelist_id",
        store=True,
        help="The pricelist used, automatically taken from the enrollment.",
    )
    detail_ids = fields.One2many(
        string="Detail",
        comodel_name="school_enrollment_payment_term_detail",
        inverse_name="term_id",
        copy=True,
        help="Product/fee detail lines within this payment period.",
    )
    amount_untaxed = fields.Monetary(
        string="Untaxed",
        compute="_compute_total",
        store=True,
        currency_field="currency_id",
        help=(
            "Total billing amount before tax, "
            "automatically computed from the detail lines."
        ),
    )
    amount_tax = fields.Monetary(
        string="Tax",
        compute="_compute_total",
        store=True,
        currency_field="currency_id",
        help="Total tax amount, automatically computed from the detail lines.",
    )
    amount_total = fields.Monetary(
        string="Total",
        compute="_compute_total",
        store=True,
        currency_field="currency_id",
        help=(
            "Total billing amount including tax, "
            "automatically computed from the detail lines."
        ),
    )
    customer_invoice_id = fields.Many2one(
        string="# Customer Invoice",
        comodel_name="customer_invoice",
        readonly=True,
        ondelete="restrict",
        help="The customer invoice linked to this payment period.",
    )
    amount_unrealized = fields.Monetary(
        string="Unrealized",
        related="customer_invoice_id.amount_residual",
        store=True,
        currency_field="currency_id",
        readonly=True,
        help=(
            "Portion of this term still outstanding on the linked "
            "customer invoice. Zero when the term has no customer "
            "invoice yet."
        ),
    )
    amount_paid = fields.Monetary(
        string="Settled",
        compute="_compute_amount_deduction",
        store=True,
        compute_sudo=True,
        currency_field="currency_id",
        help=(
            "Amount already realized on the invoice of this term. It "
            "includes every credit reconciled to it: payments received, "
            "deductions, and other credits. A manually controlled term "
            "counts as fully settled."
        ),
    )
    amount_residual = fields.Monetary(
        string="Residual",
        compute="_compute_amount_deduction",
        store=True,
        compute_sudo=True,
        currency_field="currency_id",
        help=(
            "Total minus Settled. It still includes the Deduction "
            "Pending that has not been deducted from the invoice yet."
        ),
    )
    amount_deduction = fields.Monetary(
        string="Total Deduction",
        compute="_compute_amount_deduction",
        store=True,
        compute_sudo=True,
        currency_field="currency_id",
        help=(
            "Total effective deduction of this term, both already and "
            "not yet deducted from the invoice. Filled by the extension "
            "modules through the ``_get_amount_deduction`` hook."
        ),
    )
    amount_net = fields.Monetary(
        string="Net Total",
        compute="_compute_amount_deduction",
        store=True,
        compute_sudo=True,
        currency_field="currency_id",
        help=(
            "Total minus Total Deduction: the amount the student is "
            "expected to bear."
        ),
    )
    amount_deducted = fields.Monetary(
        string="Deducted",
        compute="_compute_amount_deduction",
        store=True,
        compute_sudo=True,
        currency_field="currency_id",
        help=(
            "Part of the deduction already reconciled to the invoice of " "this term."
        ),
    )
    amount_deduction_pending = fields.Monetary(
        string="Deduction Pending",
        compute="_compute_amount_deduction",
        store=True,
        compute_sudo=True,
        currency_field="currency_id",
        help=(
            "Total Deduction minus Deducted: the deduction not yet "
            "deducted from the invoice."
        ),
    )
    amount_payment = fields.Monetary(
        string="Payments Received",
        compute="_compute_amount_deduction",
        store=True,
        compute_sudo=True,
        currency_field="currency_id",
        help=(
            "Amount reconciled to the invoice of this term from bank or "
            "cash journals, in the invoice currency."
        ),
    )
    amount_other_credit = fields.Monetary(
        string="Other Credits",
        compute="_compute_amount_deduction",
        store=True,
        compute_sudo=True,
        currency_field="currency_id",
        help=("Settled minus Deducted minus Payments Received. Normally " "zero."),
    )
    amount_outstanding = fields.Monetary(
        string="Outstanding",
        compute="_compute_amount_deduction",
        store=True,
        compute_sudo=True,
        currency_field="currency_id",
        help=(
            "Amount the student still has to pay: Residual minus "
            "Deduction Pending. A negative value means the student has "
            "overpaid."
        ),
    )
    date_invoice = fields.Date(
        string="Estimated Invoice Date",
        help="Estimated date for issuing the invoice for this billing period.",
    )
    date_due = fields.Date(
        string="Estimated Due Date",
        help="Estimated due date for payment of this billing period.",
    )
    state = fields.Selection(
        string="State",
        selection=[
            ("draft", "Draft"),
            ("uninvoiced", "Uninvoiced"),
            ("invoiced", "Invoiced"),
            ("paid", "Paid"),
            ("voided", "Voided"),
            ("manual", "Manually Controlled"),
            ("cancelled", "Cancelled"),
        ],
        compute="_compute_state",
        store=True,
        help=(
            "Billing status: "
            "Draft = enrollment still in draft/confirm, "
            "Uninvoiced = enrollment open/done but no customer invoice yet, "
            "Invoiced = customer invoice created, "
            "Paid = the linked customer invoice is fully paid, "
            "Voided = every detail line has had its amount moved to "
            "another payment term, "
            "Manually Controlled = managed manually, "
            "Cancelled = enrollment cancelled."
        ),
    )
    manually_control = fields.Boolean(
        string="Manually Controlled",
        default=False,
        help=(
            "If enabled, this billing term is managed manually "
            "and does not require a customer invoice."
        ),
    )
    enrollment_state = fields.Selection(
        string="Enrollment State",
        related="enrollment_id.state",
        store=True,
        help=(
            "Status of the owning enrollment, used to control "
            "term-level actions such as duplication."
        ),
    )
    force_delete_term_ok = fields.Boolean(
        string="Can Force Delete Term Invoice",
        related="enrollment_id.force_delete_term_ok",
        help=(
            "Whether the owning enrollment currently allows force "
            "deleting the customer invoice of this payment term."
        ),
    )
    locked = fields.Boolean(
        string="Locked",
        default=False,
        readonly=True,
        copy=False,
        help=(
            "Automatically set to True when the enrollment is opened. "
            "Locked payment terms can no longer be edited or deleted; "
            "changes go through a Payment Term Amendment or Transfer "
            "document."
        ),
    )

    def _check_addendum_lock(self, vals):
        """Reject writes on a locked payment term.

        Guard called from ``write``. The write passes when the context
        carries ``bypass_addendum_lock``, or when every key of ``vals``
        belongs to ``ADDENDUM_LOCK_ALLOWED_FIELDS``
        (``customer_invoice_id``, ``manually_control``, ``locked``,
        ``sequence``) -- the bookkeeping fields that stay writable even
        after locking. Otherwise a locked term may not be changed; the
        change has to go through a Payment Term Amendment or Transfer
        document.

        :param vals: write values whose keys are checked against the
            allowed field set
        :raises UserError: when a locked term is written with a field
            outside the allowed set
        :return: None
        """
        if self.env.context.get("bypass_addendum_lock"):
            return
        if set(vals.keys()) <= ADDENDUM_LOCK_ALLOWED_FIELDS:
            return
        for record in self:
            if record.locked:
                error_message = (
                    _(
                        """
Context: Update payment term
Database ID: %s
Problem: Payment term '%s' is locked and cannot be modified
Solution: Use a Payment Term Amendment or Transfer document instead of editing this one
"""
                    )
                    % (record.id, record.name)
                )
                raise UserError(error_message)

    def _check_addendum_lock_unlink(self):
        """Reject deletion of a locked payment term.

        Guard called from ``unlink``. Deletion only passes when the
        context carries ``bypass_addendum_lock``; a locked term is
        permanent because it may already be reflected in a customer
        invoice, so a correction has to go through a Payment Term
        Amendment or Transfer document.

        :raises UserError: when a locked term is deleted
        :return: None
        """
        if self.env.context.get("bypass_addendum_lock"):
            return
        for record in self:
            if record.locked:
                error_message = (
                    _(
                        """
Context: Delete payment term
Database ID: %s
Problem: Payment term '%s' is locked and cannot be deleted
Solution: Locked payment terms are permanent; use a Payment Term Amendment or Transfer document
"""
                    )
                    % (record.id, record.name)
                )
                raise UserError(error_message)

    def action_create_invoice(self):
        """Create the customer invoice of the selected payment terms.

        Triggered by the Create Invoice button on the payment term
        line. For every selected record, runs ``_create_invoice`` in
        ``sudo``, which creates one ``customer_invoice`` document with
        one line per detail and links it to the term. The term then
        shows as ``invoiced``.

        :return: None
        """
        for record in self.sudo():
            record._create_invoice()  # pylint: disable=protected-access

    def action_delete_invoice(self):
        """Delete the customer invoice of the selected payment terms.

        Triggered by the Delete Invoice button. For every selected
        record, runs ``_delete_invoice`` in ``sudo``, which detaches
        the detail lines and the term and then deletes the document --
        possible only while that document is still draft.

        :raises UserError: when the customer invoice is no longer draft
        :return: None
        """
        for record in self.sudo():
            record._delete_invoice()  # pylint: disable=protected-access

    def action_force_delete_invoice(self):
        """Force delete the customer invoice of the selected terms.

        Triggered by the Force Delete Invoice button. For every selected
        record the policy is checked *before* switching to ``sudo``,
        then ``_force_delete_invoice`` runs in ``sudo``.

        :raises UserError: when the policy is not granted, or by any
            check of ``_force_delete_invoice``
        :return: None
        """
        for record in self:
            record._check_force_delete_invoice_policy()
            record.sudo()._force_delete_invoice()

    def action_disconnect_invoice(self):
        """Detach the customer invoice from the selected terms.

        Triggered by the Disconnect Invoice button. For every selected
        record, runs ``_disconnect_invoice`` in ``sudo``, which clears
        ``customer_invoice_id`` so the term falls back to
        ``uninvoiced`` while the ``customer_invoice`` document itself
        is kept.

        :return: None
        """
        for record in self.sudo():
            record._disconnect_invoice()  # pylint: disable=protected-access

    def action_mark_as_manual(self):
        """Mark the selected payment terms as manually controlled.

        Triggered by the Mark as Manual button. For every selected
        record, runs ``_mark_as_manual`` in ``sudo``, which enables
        ``manually_control`` so the term is settled outside Odoo and
        shows as ``manual`` instead of ``uninvoiced``.

        :return: None
        """
        for record in self.sudo():
            record._mark_as_manual()  # pylint: disable=protected-access

    def action_unmark_as_manual(self):
        """Return the selected payment terms to invoice control.

        Triggered by the Unmark as Manual button. For every selected
        record, runs ``_unmark_as_manual`` in ``sudo``, which disables
        ``manually_control`` so the term shows as ``uninvoiced`` again
        and can be invoiced.

        :return: None
        """
        for record in self.sudo():
            record._unmark_as_manual()  # pylint: disable=protected-access

    def action_open_duplicate_wizard(self):
        """Open the duplicate wizard for this payment term.

        Triggered by the Duplicate button on the payment term line.
        Builds the wizard action through ``_open_duplicate_wizard`` in
        ``sudo``; when several records are selected only the action of
        the last one is returned.

        :return: dict window action of the duplicate wizard
        """
        for record in self.sudo():
            result = record._open_duplicate_wizard()
        return result

    def _open_duplicate_wizard(self):
        """Build the window action of the duplicate wizard.

        Reads the
        ``ssi_school.school_enrollment_payment_term_action_duplicate``
        action and injects a context whose ``active_id`` points at this
        term, so the wizard knows which term to copy.

        :return: dict window action of the duplicate wizard
        """
        self.ensure_one()
        waction = self.env.ref(
            "ssi_school.school_enrollment_payment_term_action_duplicate"
        ).read()[0]
        waction.update({"context": {"active_id": self.id}})
        return waction

    def _mark_as_manual(self):
        """Enable manual control on this payment term.

        Writes ``manually_control`` to ``True``, which moves the
        computed ``state`` to ``manual`` so the term is no longer
        expected to produce a customer invoice.

        :return: None
        """
        self.ensure_one()
        self.write({"manually_control": True})

    def _unmark_as_manual(self):
        """Disable manual control on this payment term.

        Writes ``manually_control`` to ``False``, which moves the
        computed ``state`` back to ``uninvoiced`` so the term is
        expected to produce a customer invoice again.

        :return: None
        """
        self.ensure_one()
        self.write({"manually_control": False})

    def _create_invoice(self):
        """Create the ``customer_invoice`` document for this term.

        Rejects a term that is fully voided -- the same predicate
        that drives ``state == "voided"``, so the two can never
        disagree. Otherwise creates the header first, then one
        ``customer_invoice.line`` per invoiceable detail line (see
        ``_get_invoiceable_detail``), writing the resulting line back
        onto the detail it originates from, and finally links the
        document to this term. Taxes are not computed here:
        ``customer_invoice`` recomputes them itself on pre-confirm.
        When the enrollment has ``auto_confirm_customer_invoice``
        enabled, the new document is confirmed right away.

        :raises UserError: when every detail line of this term is
            ``voided``
        :return: None
        """
        self.ensure_one()
        if self._is_fully_voided():  # pylint: disable=protected-access
            error_message = (
                _(
                    """
Context: Create customer invoice from payment term
Database ID: %s
Problem: Payment term '%s' has no invoiceable detail line -- every line was voided
Solution: Nothing to invoice; the amount was already billed on the term it moved to
"""
                )
                % (self.id, self.name)
            )
            raise UserError(error_message)
        line_model = self.env["customer_invoice.line"]
        invoice = self.env["customer_invoice"].create(self._prepare_invoice_data())
        for (
            detail
        ) in self._get_invoiceable_detail():  # pylint: disable=protected-access
            # pylint: disable=protected-access
            line_data = detail._prepare_invoice_line()
            line_data["customer_invoice_id"] = invoice.id
            line = line_model.create(line_data)
            detail.write({"customer_invoice_line_id": line.id})
        self.write({"customer_invoice_id": invoice.id})
        if self.enrollment_id.auto_confirm_customer_invoice:
            invoice.action_confirm()

    def _check_force_delete_invoice_policy(self):
        """Reject a force delete when the policy is not granted.

        :raises UserError: when ``force_delete_term_ok`` is false
        :return: None
        """
        self.ensure_one()
        if not self.force_delete_term_ok:
            error_message = (
                _(
                    """
Context: Force delete customer invoice of payment term
Database ID: %s
Problem: You are not allowed to force delete the invoice of payment term '%s'
Solution: Check the force delete term policy prerequisite
"""
                )
                % (self.id, self.name)
            )
            raise UserError(error_message)

    def _clear_invoice_links_for_force_delete(self):
        """Clear the invoice line link of every child row of this term.

        Cross-module hook (contract K2) used only by the force delete
        flow; ``_delete_invoice`` never calls it. Empties
        ``customer_invoice_line_id`` of each ``detail_ids`` row. A glue
        module holding other child rows (for example extracurricular
        details) overrides it to clear its own rows, then calls
        ``super()``.

        :return: None
        """
        self.ensure_one()
        self.detail_ids.write({"customer_invoice_line_id": False})

    def _force_delete_invoice(self):
        """Delete the customer invoice of this term whatever its state.

        Runs in one transaction; any failure rolls everything back.
        Validates the term and the invoice (``_check_force_delete_allowed``),
        and for a non-draft invoice undoes the reconciliation of its
        receivable line, cancels and restarts it (policy bypassed) and
        resets its number. Then it clears the child row links, detaches
        the term, deletes the invoice and posts a note on the enrollment
        chatter.

        :raises UserError: when the term is neither invoiced nor paid,
            has no invoice, or the invoice is blocked by a guard
        :return: None
        """
        self.ensure_one()
        invoice = self.customer_invoice_id
        if self.state not in ("invoiced", "paid") or not invoice:
            error_message = (
                _(
                    """
Context: Force delete customer invoice of payment term
Database ID: %s
Problem: Payment term '%s' is not invoiced or paid, or has no customer invoice
Solution: Only a term that holds a customer invoice can have it force deleted
"""
                )
                % (self.id, self.name)
            )
            raise UserError(error_message)
        invoice._check_force_delete_allowed()  # pylint: disable=protected-access
        number = invoice.display_name
        amount_total = invoice.amount_total
        invoice_state = invoice.state
        if invoice_state != "draft":
            receivable_line = invoice.receivable_move_line_id
            if receivable_line:
                receivable_line.remove_move_reconcile()
            invoice = invoice.with_context(bypass_policy_check=True)
            invoice.action_cancel()
            invoice.action_restart()
            invoice._reset_document_number()  # pylint: disable=protected-access
        self._clear_invoice_links_for_force_delete()
        self.write({"customer_invoice_id": False})
        invoice.unlink()
        self.enrollment_id.message_post(
            body=_(
                "Customer invoice %(number)s (total %(amount)s, state "
                "%(state)s) of payment term %(term)s was force deleted by "
                "%(user)s."
            )
            % {
                "number": number,
                "amount": amount_total,
                "state": invoice_state,
                "term": self.name,
                "user": self.env.user.name,
            },
            message_type="notification",
            subtype_xmlid="mail.mt_note",
        )

    def _disconnect_invoice(self):
        """Detach the customer invoice from this term without deleting it.

        Only ``customer_invoice_id`` is cleared, so the term falls back to
        the uninvoiced state while the ``customer_invoice`` document itself
        is kept.

        :return: None
        """
        self.ensure_one()
        self.write({"customer_invoice_id": False})

    def _prepare_invoice_data(self):
        """Build the ``customer_invoice`` header values for this term.

        Extension point: override in a glue module (Operating Unit, for
        instance) to add extra header values without touching
        ``_create_invoice``. Detail lines are deliberately excluded --
        they are created one by one by ``_create_invoice`` so that each
        line can be written back to its originating detail.

        :return: dict of ``customer_invoice`` values
        """
        self.ensure_one()
        enrollment = self.enrollment_id
        date = self.date_invoice or fields.Date.today()
        return {
            "type_id": enrollment.customer_invoice_type_id.id,
            "partner_id": enrollment.student_id.contact_id.id,
            "currency_id": enrollment.currency_id.id,
            "pricelist_id": enrollment.pricelist_id.id,
            "journal_id": enrollment.receivable_journal_id.id,
            "receivable_account_id": enrollment.receivable_account_id.id,
            "date": date,
            "date_due": self.date_due or date,
            "customer_document_number": enrollment.name,
        }

    def _delete_invoice(self):
        """Delete the customer invoice document created from this term.

        Only a document still in ``draft`` may be deleted. Every detail
        line is unlinked from its ``customer_invoice.line`` first, then the
        term is detached, and finally the document is deleted (its lines
        are removed by cascade).

        :raises UserError: when the customer invoice is no longer draft
        :return: None
        """
        self.ensure_one()
        invoice = self.customer_invoice_id
        if invoice.state != "draft":
            error_message = (
                _(
                    """
Context: Delete customer invoice of payment term
Database ID: %s
Problem: Customer invoice '%s' is not draft anymore and cannot be deleted
Solution: Use Disconnect Invoice to detach it from the payment term instead
"""
                )
                % (self.id, invoice.display_name)
            )
            raise UserError(error_message)
        self.detail_ids.write({"customer_invoice_line_id": False})
        self.write({"customer_invoice_id": False})
        invoice.unlink()

    @api.model
    def create(self, vals):
        """Refresh the enrollment payment summary after creation.

        Overridden so that a term created outside the enrollment form
        -- by the payment template computation or the duplicate wizard
        -- still triggers ``_recompute_product_summaries`` on its
        enrollment, keeping ``product_summary_ids`` in step with the
        payment terms.

        :param vals: values of the payment term to create
        :return: created ``school_enrollment_payment_term`` record
        """
        result = super().create(vals)
        if result.enrollment_id:
            enrollment = result.enrollment_id
            enrollment._recompute_product_summaries()  # pylint: disable=protected-access
        return result

    def write(self, vals):
        """Enforce the addendum lock and refresh the payment summary.

        Overridden to run ``_check_addendum_lock`` before the write, so
        locked terms cannot be modified, and to recompute
        ``product_summary_ids`` on every touched enrollment afterwards.

        :param vals: values to write
        :raises UserError: when a locked term is written with a field
            outside ``ADDENDUM_LOCK_ALLOWED_FIELDS``
        :return: ``True``
        """
        self._check_addendum_lock(vals)
        result = super().write(vals)
        self.mapped(
            "enrollment_id"
        )._recompute_product_summaries()  # pylint: disable=protected-access
        return result

    def unlink(self):
        """Enforce the addendum lock and refresh the payment summary.

        Overridden to run ``_check_addendum_lock_unlink`` before the
        deletion, so locked terms cannot be removed, and to recompute
        ``product_summary_ids`` on the enrollments collected before the
        records disappear.

        :raises UserError: when a locked term is deleted
        :return: ``True``
        """
        self._check_addendum_lock_unlink()
        enrollments = self.mapped("enrollment_id")
        result = super().unlink()
        enrollments._recompute_product_summaries()  # pylint: disable=protected-access
        return result
