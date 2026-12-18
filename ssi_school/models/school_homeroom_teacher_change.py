# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import date as datetime_date, timedelta

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolHomeroomTeacherChange(models.Model):
    """
    Represents a Homeroom Teacher Change transaction: replacing the
    homeroom teacher of a Homeroom that is already running (state open),
    for example in the middle of a semester. The change is a standalone,
    auditable document with a simplified approval workflow:
    Draft -> Confirm -> Approve -> Done (+ Cancel from draft/confirm/
    reject). On Done, the teacher of the Homeroom is replaced, the
    teacher history of the Homeroom is closed and extended with a new
    row, and the Homeroom chatter records the change. A Homeroom without
    a teacher may also receive its first teacher this way, in which case
    the old teacher is empty. Done is terminal: a replacement is undone
    by creating a second document.
    """

    _name = "school_homeroom_teacher_change"
    _inherit = [
        "mixin.transaction_cancel",
        "mixin.transaction_done",
        "mixin.transaction_confirm",
    ]
    _description = "Homeroom Teacher Change"

    # Multiple Approval Attribute
    _approval_from_state = "draft"
    _approval_to_state = "done"
    _approval_state = "confirm"
    _after_approved_method = "action_done"

    # Attributes related to add element on view automatically
    _automatically_insert_view_element = True
    _automatically_insert_done_policy_fields = False
    _automatically_insert_done_button = False

    _statusbar_visible_label = "draft,confirm,done"
    _policy_field_order = [
        "confirm_ok",
        "approve_ok",
        "reject_ok",
        "restart_approval_ok",
        "cancel_ok",
        "restart_ok",
        "manual_number_ok",
    ]
    _header_button_order = [
        "action_confirm",
        "action_approve_approval",
        "action_reject_approval",
        "%(ssi_transaction_cancel_mixin.base_select_cancel_reason_action)d",
        "action_restart",
    ]

    # Attributes related to add element on search view automatically
    _state_filter_order = [
        "dom_draft",
        "dom_confirm",
        "dom_reject",
        "dom_done",
        "dom_cancel",
    ]

    # Sequence attribute
    _create_sequence_state = "done"

    date = fields.Date(
        string="Date",
        default=lambda r: datetime_date.today(),
        required=True,
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="The date the teacher change document was created.",
    )
    homeroom_id = fields.Many2one(
        string="Homeroom",
        comodel_name="school_homeroom",
        required=True,
        domain="[('state', '=', 'open')]",
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help=(
            "The running Homeroom (state open) whose homeroom teacher "
            "will be replaced. A Homeroom without a teacher is allowed."
        ),
    )
    school_id = fields.Many2one(
        string="School",
        comodel_name="school",
        related="homeroom_id.school_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The school of the Homeroom.",
    )
    academic_year_id = fields.Many2one(
        string="Academic Year",
        comodel_name="school_academic_year",
        related="homeroom_id.academic_year_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The academic year of the Homeroom.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        related="homeroom_id.academic_term_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The academic term of the Homeroom.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        related="homeroom_id.grade_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The grade of the Homeroom.",
    )
    grade_class_id = fields.Many2one(
        string="Grade Class",
        comodel_name="school_grade_class",
        related="homeroom_id.grade_class_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The grade class of the Homeroom.",
    )
    old_teacher_id = fields.Many2one(
        string="Old Teacher",
        comodel_name="school_teacher",
        readonly=True,
        help=(
            "Snapshot of the homeroom teacher of the Homeroom when the "
            "document was created. Empty when the Homeroom had no "
            "teacher, which makes this document the first assignment."
        ),
    )
    new_teacher_id = fields.Many2one(
        string="New Teacher",
        comodel_name="school_teacher",
        required=True,
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="The teacher who becomes the homeroom teacher.",
    )
    date_effective = fields.Date(
        string="Effective Date",
        required=True,
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help=(
            "The first day the new teacher serves as homeroom teacher. "
            "It cannot be after today and cannot be before the start "
            "of the academic term of the Homeroom."
        ),
    )
    reason_id = fields.Many2one(
        string="Reason",
        comodel_name="school_homeroom_teacher_change_reason",
        required=True,
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="Why the homeroom teacher is replaced.",
    )
    notes = fields.Text(
        string="Notes",
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="Optional explanation for this teacher change.",
    )

    @api.onchange(
        "homeroom_id",
    )
    def onchange_old_teacher_id(self):
        self.old_teacher_id = False
        if self.homeroom_id:
            self.old_teacher_id = self.homeroom_id.teacher_id

    @api.model
    def create(self, values):
        """Snapshot the current teacher of the Homeroom on creation.

        ``old_teacher_id`` is readonly in the view, so it is filled here
        from ``homeroom_id.teacher_id`` whenever a ``homeroom_id`` is
        given, which keeps it stored even when no onchange ran.

        :param values: field values of the new document.
        :return: the created ``school_homeroom_teacher_change``.
        """
        values = self._prepare_old_teacher_values(values)
        return super().create(values)

    def write(self, values):
        """Refresh the teacher snapshot when the Homeroom changes.

        :param values: field values to write.
        :return: ``True`` as the parent ``write`` does.
        """
        values = self._prepare_old_teacher_values(values)
        return super().write(values)

    @api.model
    def _prepare_old_teacher_values(self, values):
        """Add ``old_teacher_id`` to values that carry a Homeroom.

        :param values: field values about to be created or written.
        :return: a copy of ``values``; when it contains ``homeroom_id``
            it also holds the current teacher of that Homeroom.
        """
        values = dict(values)
        if values.get("homeroom_id"):
            homeroom = self.env["school_homeroom"].browse(values["homeroom_id"])
            values["old_teacher_id"] = homeroom.sudo().teacher_id.id or False
        return values

    @api.constrains("new_teacher_id", "old_teacher_id")
    def _check_teacher_distinct(self):
        """Enforce that the change really replaces the teacher.

        Runs on every create or write touching ``new_teacher_id`` or
        ``old_teacher_id`` and delegates the test to
        ``_check_teacher_distinct_condition``.

        :raises ValidationError: the new teacher is the old teacher.
        """
        for record in self.sudo():
            if not record._check_teacher_distinct_condition():
                error_message = (
                    _(
                        """
Context: Set homeroom teacher change
Database ID: %s
Problem: New Teacher '%s' is already the homeroom teacher
Solution: Select a different teacher as the new homeroom teacher
"""
                    )
                    % (
                        record.id,
                        record.new_teacher_id.name,
                    )
                )
                raise ValidationError(error_message)

    def _check_teacher_distinct_condition(self):
        """Return whether the new teacher differs from the old one.

        Extension point of the ``_check_teacher_distinct`` constraint:
        override it to change the rule. An empty old teacher (first
        assignment) or an empty new teacher is always accepted.

        :return: ``True`` when the two teachers differ.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        if not self.old_teacher_id or not self.new_teacher_id:
            return True
        return self.old_teacher_id != self.new_teacher_id

    @api.constrains("date_effective", "homeroom_id", "state")
    def _check_date_effective(self):
        """Enforce a sensible effective date on a pending document.

        Runs on every create or write touching ``date_effective``,
        ``homeroom_id`` or ``state`` and delegates the test to
        ``_check_date_effective_condition``.

        :raises ValidationError: the effective date is after today,
            before the academic term start, or not after the start of
            the current teacher history row.
        """
        for record in self.sudo():
            if not record._check_date_effective_condition():
                error_message = (
                    _(
                        """
Context: Set homeroom teacher change effective date
Database ID: %s
Problem: Effective Date %s is after today, before the academic term
start, or not after the start of the current teacher period
Solution: Select an Effective Date that is not in the future, falls
inside the academic term, and follows the current teacher period
"""
                    )
                    % (
                        record.id,
                        record.date_effective,
                    )
                )
                raise ValidationError(error_message)

    def _check_date_effective_condition(self):
        """Return whether the effective date is acceptable.

        Extension point of the ``_check_date_effective`` constraint:
        override it to change the rule. Documents outside ``draft`` and
        ``confirm``, or still missing the date or the Homeroom, are
        always accepted. Otherwise the date must not be after today, must
        not precede the ``date_start`` of the academic term and, only if
        the Homeroom already has a current teacher history row, must be
        later than that row's ``date_start``.

        :return: ``True`` when the effective date is acceptable.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        if self.state not in ("draft", "confirm"):
            return True
        if not self.date_effective or not self.homeroom_id:
            return True
        if self.date_effective > fields.Date.context_today(self):
            return False
        term_start = self.homeroom_id.academic_term_id.date_start
        if term_start and self.date_effective < term_start:
            return False
        active_history = self._get_active_history()
        if active_history and self.date_effective <= active_history.date_start:
            return False
        return True

    def _get_active_history(self):
        """Return the current teacher history row of the Homeroom.

        :return: the ``school_homeroom_teacher_history`` row without an
            end date (latest start first), or an empty recordset.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return self.env["school_homeroom_teacher_history"].search(
            self._get_active_history_criteria(),
            order="date_start desc, id desc",
            limit=1,
        )

    def _get_active_history_criteria(self):
        """Return the domain locating the current history row.

        Extension point of ``_get_active_history``: override it to
        change what counts as the current row. Matches the rows of
        ``homeroom_id`` that have no ``date_end``.

        :return: search domain for ``school_homeroom_teacher_history``.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return [
            ("homeroom_id", "=", self.homeroom_id.id),
            ("date_end", "=", False),
        ]

    @api.constrains("state", "homeroom_id")
    def _check_single_active_change(self):
        """Enforce a single live change per Homeroom.

        Runs on every create or write touching ``state`` or
        ``homeroom_id`` and delegates the test to
        ``_check_single_active_change_condition``.

        :raises ValidationError: another draft or confirmed change
            already targets the same Homeroom.
        """
        for record in self.sudo():
            if not record._check_single_active_change_condition():
                error_message = (
                    _(
                        """
Context: Change homeroom teacher change state into %s
Database ID: %s
Problem: Another teacher change for Homeroom '%s' is already draft or
waiting for approval
Solution: Complete, reject, or cancel the other teacher change first
"""
                    )
                    % (
                        record.state,
                        record.id,
                        record.homeroom_id.name,
                    )
                )
                raise ValidationError(error_message)

    def _check_single_active_change_condition(self):
        """Return whether no rival change targets the Homeroom.

        Extension point of the ``_check_single_active_change``
        constraint: override it to change the rule. Documents outside
        ``draft`` and ``confirm``, or without a Homeroom, are always
        accepted; otherwise the search built by
        ``_get_single_active_change_criteria`` must come back empty.

        :return: ``True`` when no other change is pending.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        if self.state not in ("draft", "confirm") or not self.homeroom_id:
            return True
        duplicate = self.search(
            self._get_single_active_change_criteria(),
        )
        return not duplicate

    def _get_single_active_change_criteria(self):
        """Return the domain finding rival change documents.

        Extension point of ``_check_single_active_change_condition``:
        override it to change what counts as a rival. Matches the other
        documents (an ``id`` different from this one) of the same
        ``homeroom_id`` whose state is ``draft`` or ``confirm``.

        :return: search domain for ``school_homeroom_teacher_change``.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return [
            ("id", "!=", self.id),
            ("homeroom_id", "=", self.homeroom_id.id),
            ("state", "in", ["draft", "confirm"]),
        ]

    @api.constrains("state", "homeroom_id")
    def _check_homeroom_open(self):
        """Enforce that a pending change targets a running Homeroom.

        Runs on every create or write touching ``state`` or
        ``homeroom_id`` and delegates the test to
        ``_check_homeroom_open_condition``.

        :raises ValidationError: the Homeroom is not in state open.
        """
        for record in self.sudo():
            if not record._check_homeroom_open_condition():
                error_message = (
                    _(
                        """
Context: Set homeroom teacher change Homeroom
Database ID: %s
Problem: Homeroom '%s' is not open
Solution: Select a Homeroom that is open
"""
                    )
                    % (
                        record.id,
                        record.homeroom_id.name,
                    )
                )
                raise ValidationError(error_message)

    def _check_homeroom_open_condition(self):
        """Return whether the Homeroom is still running.

        Extension point of the ``_check_homeroom_open`` constraint:
        override it to change the rule. Documents outside ``draft`` and
        ``confirm``, or without a Homeroom, are always accepted; in
        those two states ``homeroom_id.state`` must be ``open``.

        :return: ``True`` when the state combination is valid.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        if self.state not in ("draft", "confirm") or not self.homeroom_id:
            return True
        return self.homeroom_id.state == "open"

    @ssi_decorator.pre_done_check()
    def _10_check_ready(self):
        """Validate the change right before it turns done.

        ``pre_done_check`` hook fired by ``action_done`` while the
        document is still in ``confirm``. It replays three guards
        against live data: the Homeroom must still be open, its teacher
        must still be the ``old_teacher_id`` snapshot (an empty teacher
        matches an empty snapshot), and the effective date must not lie
        in the future.

        :raises ValueError: ``self`` is not a single record.
        :raises UserError: the Homeroom is no longer open, its teacher
            changed since the document was created, or the effective
            date is in the future.
        """
        self.ensure_one()
        if self.homeroom_id.state != "open":
            error_message = (
                _(
                    """
Context: Complete homeroom teacher change
Database ID: %s
Problem: Homeroom '%s' is no longer open
Solution: Cancel this document; the Homeroom must stay open until the
change is completed
"""
                )
                % (
                    self.id,
                    self.homeroom_id.name,
                )
            )
            raise UserError(error_message)
        if self.homeroom_id.teacher_id != self.old_teacher_id:
            error_message = (
                _(
                    """
Context: Complete homeroom teacher change
Database ID: %s
Problem: Homeroom teacher has changed since this document was created
Solution: Cancel this document and create a new one for the current
homeroom teacher
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)
        if self.date_effective > fields.Date.context_today(self):
            error_message = (
                _(
                    """
Context: Complete homeroom teacher change
Database ID: %s
Problem: Effective Date %s is in the future
Solution: Complete this document on or after the Effective Date
"""
                )
                % (
                    self.id,
                    self.date_effective,
                )
            )
            raise UserError(error_message)

    @ssi_decorator.post_done_action()
    def _20_apply_teacher_change(self):
        """Replace the teacher of the Homeroom and record the history.

        ``post_done_action`` hook fired by ``action_done`` once the
        document reached ``done``. It writes
        ``_prepare_homeroom_teacher_vals`` on the Homeroom as superuser
        (the field is only readonly in the view), closes the current
        teacher history row one day before the effective date when there
        is one, creates the new row from
        ``_prepare_teacher_history_vals`` and posts a chatter message on
        the Homeroom.

        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        homeroom = self.homeroom_id.sudo()
        active_history = self._get_active_history().sudo()
        homeroom.write(self._prepare_homeroom_teacher_vals())
        if active_history:
            active_history.write(
                {"date_end": self.date_effective - timedelta(days=1)},
            )
        self.env["school_homeroom_teacher_history"].sudo().create(
            self._prepare_teacher_history_vals()
        )
        homeroom.message_post(
            body=_(
                "Homeroom teacher changed from %(old)s to %(new)s, "
                "effective %(date)s (document %(doc)s)."
            )
            % {
                "old": self.old_teacher_id.name or "-",
                "new": self.new_teacher_id.name,
                "date": self.date_effective,
                "doc": self.name,
            }
        )

    def _prepare_homeroom_teacher_vals(self):
        """Build the values written on the Homeroom.

        Extension point of ``_20_apply_teacher_change``: override it to
        carry more fields over to the Homeroom.

        :return: dictionary of values for ``school_homeroom.write``.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return {
            "teacher_id": self.new_teacher_id.id,
        }

    def _prepare_teacher_history_vals(self):
        """Build the values of the new teacher history row.

        Extension point of ``_20_apply_teacher_change``: override it to
        store more data on the history row.

        :return: dictionary of values for
            ``school_homeroom_teacher_history.create``.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return {
            "homeroom_id": self.homeroom_id.id,
            "teacher_id": self.new_teacher_id.id,
            "date_start": self.date_effective,
            "change_id": self.id,
        }

    @api.model
    def _get_policy_field(self):
        res = super()._get_policy_field()
        policy_field = [
            "confirm_ok",
            "approve_ok",
            "reject_ok",
            "restart_ok",
            "restart_approval_ok",
            "done_ok",
            "cancel_ok",
            "manual_number_ok",
        ]
        res += policy_field
        return res

    @ssi_decorator.insert_on_form_view()
    def _insert_form_element(self, view_arch):
        if self._automatically_insert_view_element:
            view_arch = self._reconfigure_statusbar_visible(view_arch)
        return view_arch
