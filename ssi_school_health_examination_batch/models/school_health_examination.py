# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

from odoo.addons.ssi_decorator import ssi_decorator

# Fields only the batch (through the superuser) may write. They are
# readonly in the views, but readonly is not enforced by the server.
BATCH_FIELDS = ("batch_id", "batch_cancelled")

# Fields of an examination that belong to the batch once it has one.
BATCH_LOCKED_FIELDS = ("date", "student_id", "state")

# Policy fields hidden on an examination of a batch, because the
# workflow of such an examination is driven from the batch.
BATCH_LOCKED_POLICY_FIELDS = (
    "confirm_ok",
    "approve_ok",
    "reject_ok",
    "restart_approval_ok",
    "restart_ok",
    "done_ok",
    "manual_number_ok",
)


class SchoolHealthExamination(models.Model):
    _inherit = "school_health_examination"

    batch_id = fields.Many2one(
        string="Examination Batch",
        comodel_name="school_health_examination_batch",
        readonly=True,
        copy=False,
        ondelete="restrict",
        help="The batch that created this examination. The workflow of "
        "an examination of a batch is driven from the batch; only the "
        "cancel stays available on the examination.",
    )
    in_batch = fields.Boolean(
        string="In Batch",
        compute="_compute_in_batch",
        compute_sudo=True,
        help="True when the examination belongs to a batch. It is "
        "readable by every user of the examination, so that the form "
        "can lock fields without showing the batch itself.",
    )
    batch_cancelled = fields.Boolean(
        string="Cancelled By Batch",
        readonly=True,
        copy=False,
        help="Set when the batch cancelled this examination, so that a "
        "restart of the batch revives it. An examination cancelled alone "
        "is not revived.",
    )

    @api.depends("batch_id")
    def _compute_in_batch(self):
        """Flag the examinations that belong to a batch."""
        for record in self:
            record.in_batch = bool(record.batch_id)

    @api.constrains("batch_id", "student_id")
    def _check_student_unique_in_batch(self):
        """Refuse two examinations of one student in the same batch.

        Whatever the state of the examinations, so the generation never
        creates a second one for a student that was cancelled alone.

        :raises ValidationError: the student already has an examination
            in the batch.
        """
        for record in self.sudo().filtered("batch_id"):
            duplicate = self.search_count(
                [
                    ("batch_id", "=", record.batch_id.id),
                    ("student_id", "=", record.student_id.id),
                    ("id", "!=", record.id),
                ]
            )
            if duplicate:
                error_message = (
                    _(
                        """
Context: Set health examination batch
Database ID: %s
Problem: Student '%s' already has an examination in this batch
Solution: Use the existing examination of the student
"""
                    )
                    % (record.id, record.student_id.display_name)
                )
                raise ValidationError(error_message)

    @api.depends("policy_template_id", "batch_id")
    def _compute_policy(self):
        """Hide the workflow policies of an examination of a batch.

        The batch drives these actions, so the buttons that belong to
        them are not offered on the examination. The cancel stays.
        """
        super()._compute_policy()
        for record in self.filtered("batch_id"):
            for name in BATCH_LOCKED_POLICY_FIELDS:
                record[name] = False

    @api.model_create_multi
    def create(self, vals_list):
        """Create examinations, keeping the batch fields to the system.

        :param list vals_list: values of the examinations to create.
        :return: the created examinations.
        :raises UserError: a batch field is given by a user that is not
            the superuser, in the values or through a ``default_<field>``
            key of the context.
        """
        self._check_batch_vals(vals_list)
        if not self.env.su:
            defaults = [
                name for name in BATCH_FIELDS if self.env.context.get("default_" + name)
            ]
            if defaults:
                self._raise_batch_fields_error(defaults)
        records = super().create(vals_list)
        if not self.env.su:
            # A user default (ir.default) can fill the batch fields
            # without being in the values or the context.
            reserved = [
                name for name in BATCH_FIELDS if any(records.sudo().mapped(name))
            ]
            if reserved:
                self._raise_batch_fields_error(reserved)
        return records

    def write(self, vals):
        """Write the examination, keeping the batch fields to the system.

        The date, the student, and the state of an examination of a batch
        only change through the batch.

        :param dict vals: values to write.
        :return: result of the underlying ``write``.
        :raises UserError: a batch field is written by a user that is not
            the superuser, or a locked field of an examination of a batch
            is.
        """
        self._check_batch_vals([vals])
        if not self.env.su:
            locked = [name for name in BATCH_LOCKED_FIELDS if name in vals]
            if locked and self.sudo().filtered("batch_id"):
                self._raise_batch_fields_error(locked)
        return super().write(vals)

    def _check_batch_vals(self, vals_list):
        """Refuse the batch fields for a user that is not the superuser.

        :param list vals_list: values about to be written.
        :raises UserError: a batch field is written.
        """
        if self.env.su:
            return
        for vals in vals_list:
            reserved = [name for name in BATCH_FIELDS if name in vals]
            if reserved:
                self._raise_batch_fields_error(reserved)

    def _raise_batch_fields_error(self, names):
        """Raise the error of a refused batch field.

        :param list names: technical names of the refused fields.
        :raises UserError: always.
        """
        error_message = (
            _(
                """
Context: Change health examination
Database ID: not applicable
Problem: Field(s) %s are driven by the examination batch
Solution: Use the examination batch instead of writing the field
"""
            )
            % (", ".join(names),)
        )
        raise UserError(error_message)

    def _check_batch_lock(self, action_label):
        """Refuse a direct action on an examination of a batch.

        The gate is the superuser environment, not a context key: the
        batch drives the examinations as superuser, while every action a
        user can click runs in the user's own environment, and a context
        key could be forged by any caller.

        :param str action_label: label of the action, for the message.
        :raises UserError: an examination of the batch is acted upon by
            a user that is not the superuser.
        """
        if self.env.su:
            return
        for record in self.sudo().filtered("batch_id"):
            error_message = (
                _(
                    """
Context: Health examination action '%s'
Database ID: %s
Problem: This examination belongs to batch '%s' and cannot be processed alone
Solution: Process the batch instead, or cancel this examination alone
"""
                )
                % (action_label, record.id, record.batch_id.display_name)
            )
            raise UserError(error_message)

    def action_confirm(self):
        """Confirm the examinations, unless they belong to a batch.

        :return: result of the underlying ``action_confirm``.
        :raises UserError: an examination belongs to a batch.
        """
        self._check_batch_lock(_("Confirm"))
        return super().action_confirm()

    def action_approve_approval(self):
        """Approve the examinations, unless they belong to a batch.

        :return: result of the underlying ``action_approve_approval``.
        :raises UserError: an examination belongs to a batch.
        """
        self._check_batch_lock(_("Approve"))
        return super().action_approve_approval()

    def action_reject_approval(self):
        """Reject the examinations, unless they belong to a batch.

        :return: result of the underlying ``action_reject_approval``.
        :raises UserError: an examination belongs to a batch.
        """
        self._check_batch_lock(_("Reject"))
        return super().action_reject_approval()

    def action_reload_approval_template(self):
        """Restart the approval, unless the examinations are in a batch.

        :return: result of the underlying method.
        :raises UserError: an examination belongs to a batch.
        """
        self._check_batch_lock(_("Restart Approval Process"))
        return super().action_reload_approval_template()

    def action_reload_approval(self):
        """Reload the approval lines, unless examinations are in a batch.

        :return: result of the underlying method.
        :raises UserError: an examination belongs to a batch.
        """
        self._check_batch_lock(_("Reload Approval"))
        return super().action_reload_approval()

    def action_done(self):
        """Finish the examinations, unless they belong to a batch.

        :return: result of the underlying ``action_done``.
        :raises UserError: an examination belongs to a batch.
        """
        self._check_batch_lock(_("Finish"))
        return super().action_done()

    def action_restart(self):
        """Restart the examinations, unless they belong to a batch.

        :return: result of the underlying ``action_restart``.
        :raises UserError: an examination belongs to a batch.
        """
        self._check_batch_lock(_("Restart"))
        return super().action_restart()

    def action_reset_document_number(self):
        """Reset the number, unless the examinations are in a batch.

        :return: result of the underlying method.
        :raises UserError: an examination belongs to a batch.
        """
        self._check_batch_lock(_("Reset Document Number"))
        return super().action_reset_document_number()

    def unlink(self):
        """Delete examinations, keeping the ones of a running batch.

        An examination of a batch can only be deleted while both the
        examination and its batch are drafts.

        :return: result of the underlying ``unlink``.
        :raises UserError: the examination or its batch is not a draft.
        """
        if not self.env.su:
            for record in self.sudo().filtered("batch_id"):
                if record.state != "draft" or record.batch_id.state != "draft":
                    record._raise_batch_unlink_error()
        return super().unlink()

    def _raise_batch_unlink_error(self):
        """Raise the error of a refused delete.

        :raises ValueError: ``self`` is not a single record.
        :raises UserError: always.
        """
        self.ensure_one()
        error_message = (
            _(
                """
Context: Delete health examination
Database ID: %s
Problem: An examination of a batch can only be deleted while the batch
and the examination are drafts
Solution: Cancel the examination instead
"""
            )
            % (self.id,)
        )
        raise UserError(error_message)

    def action_request_approval(self):
        """Ask approval for the examinations that are not in a batch.

        The approval of an examination of a batch is asked of the batch
        only, so such an examination gets no approval line of its own.

        :return: result of the underlying method.
        """
        alone = self.filtered(lambda r: not r.batch_id)
        return super(SchoolHealthExamination, alone).action_request_approval()

    @ssi_decorator.pre_done_check()
    def _10_check_done_after_approval(self):
        """Let the batch finish its examinations.

        ``pre_done_check`` hook fired by ``action_done``, replacing the
        hook of the base module that has the same name. An examination
        of a batch has no approval of its own: it must be waiting for
        approval and its batch must already be done. Every other
        examination keeps the rule of the base module.

        :raises ValueError: ``self`` is not a single record.
        :raises UserError: the examination of a batch is not confirmed,
            or its batch is not done.
        """
        self.ensure_one()
        if not self.batch_id:
            return super()._10_check_done_after_approval()
        if self.state != "confirm" or self.batch_id.state != "done":
            error_message = (
                _(
                    """
Context: Finish health examination
Database ID: %s
Problem: The examination can only be finished by its finished batch
Solution: Approve the batch instead
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)
