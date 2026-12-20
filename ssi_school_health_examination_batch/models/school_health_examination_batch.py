# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import clean_context

from odoo.addons.ssi_decorator import ssi_decorator


class SchoolHealthExaminationBatch(models.Model):
    """
    Represents the health examination of a whole homeroom: one dated
    document that creates one examination per student with an open
    enrollment in the homeroom. The batch follows the same approval
    workflow as a single examination (Draft -> Confirm -> Approve ->
    Done, with Reject and Cancel) and is approved once for the homeroom.
    The examinations of the students stay ordinary documents holding the
    scores; the batch drives them through the workflow, so approving the
    batch settles every student at once. A single student can still be
    cancelled alone, without touching the others.
    """

    _name = "school_health_examination_batch"
    _inherit = [
        "mixin.transaction_cancel",
        "mixin.transaction_done",
        "mixin.transaction_confirm",
    ]
    _description = "Student Health Examination Batch"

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
        "generate_examinations_ok",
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
        default=lambda r: fields.Date.context_today(r),
        required=True,
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="The date the examinations were carried out. It is copied to "
        "the draft examinations of the batch whenever it changes.",
    )
    homeroom_id = fields.Many2one(
        string="Homeroom",
        comodel_name="school_homeroom",
        required=True,
        ondelete="restrict",
        domain=[("state", "=", "open")],
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="The homeroom whose students are examined. It cannot be "
        "changed once the batch has examinations.",
    )
    academic_year_id = fields.Many2one(
        string="Academic Year",
        comodel_name="school_academic_year",
        related="homeroom_id.academic_year_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The academic year of the homeroom.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        related="homeroom_id.academic_term_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The academic term of the homeroom.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        related="homeroom_id.grade_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The grade of the homeroom.",
    )
    grade_class_id = fields.Many2one(
        string="Grade Class",
        comodel_name="school_grade_class",
        related="homeroom_id.grade_class_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The grade class of the homeroom.",
    )
    examination_ids = fields.One2many(
        string="Examinations",
        comodel_name="school_health_examination",
        inverse_name="batch_id",
        copy=False,
        help="The examinations of the students of the homeroom.",
    )
    examination_count = fields.Integer(
        string="Examination Count",
        compute="_compute_examination_count",
        help="Number of examinations of the batch, whatever their state.",
    )
    generate_examinations_ok = fields.Boolean(
        string="Can Generate Examinations",
        compute="_compute_policy",
        compute_sudo=True,
        help="Generate examinations policy\n\n"
        "* If active user can see and execute 'Generate Examinations' "
        "button",
    )

    @api.depends("examination_ids")
    def _compute_examination_count(self):
        """Count the examinations of the batch."""
        for record in self:
            record.examination_count = len(record.examination_ids)

    @api.model
    def _get_policy_field(self):
        res = super()._get_policy_field()
        policy_field = [
            "generate_examinations_ok",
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

    @api.model_create_multi
    def create(self, vals_list):
        """Create batches, refusing a state other than draft.

        The state only moves through the workflow actions, which run as
        superuser. A user cannot start a batch in another state, whether
        through the values, a ``default_state`` context key, or a user
        default (``ir.default``).

        :param list vals_list: values of the batches to create.
        :return: the created batches.
        :raises UserError: a user that is not the superuser gives or
            ends with a state other than draft.
        """
        if not self.env.su:
            given = [vals.get("state") for vals in vals_list]
            given.append(self.env.context.get("default_state"))
            if any(state and state != "draft" for state in given):
                self._raise_state_locked()
        records = super().create(vals_list)
        if not self.env.su and any(rec.state != "draft" for rec in records.sudo()):
            self._raise_state_locked()
        return records

    def _raise_state_locked(self):
        """Raise the error of a direct write of the state.

        :raises UserError: always.
        """
        error_message = _(
            """
Context: Change health examination batch
Database ID: not applicable
Problem: The state of a batch only changes through its workflow actions
Solution: Use the Confirm, Approve, Reject, Cancel or Restart button
"""
        )
        raise UserError(error_message)

    def _raise_locked_outside_draft(self, names):
        """Raise the error of a change of a field outside draft.

        :param list names: technical names of the refused fields.
        :raises UserError: always.
        """
        error_message = (
            _(
                """
Context: Change health examination batch
Database ID: not applicable
Problem: Field(s) %s can only change while the batch is draft
Solution: Restart the batch first, or create a new batch
"""
            )
            % (", ".join(names),)
        )
        raise UserError(error_message)

    def write(self, vals):
        """Write the batch, keeping its homeroom and dates consistent.

        The state only moves through the workflow actions, which run as
        superuser. The date and the homeroom only change while the batch
        is draft. The homeroom cannot change once the batch has
        examinations. A new date is copied to the draft examinations of
        the batch.

        :param dict vals: values to write.
        :return: result of the underlying ``write``.
        :raises UserError: a user that is not the superuser writes the
            state, or the date or the homeroom of a batch that is not
            draft, or the homeroom changes on a batch that already has
            examinations.
        """
        if not self.env.su:
            if "state" in vals:
                self._raise_state_locked()
            locked = [name for name in ("date", "homeroom_id") if name in vals]
            if locked and any(rec.state != "draft" for rec in self.sudo()):
                self._raise_locked_outside_draft(locked)
        if "homeroom_id" in vals:
            for record in self.sudo():
                if (
                    record.examination_ids
                    and record.homeroom_id.id != vals["homeroom_id"]
                ):
                    record._raise_homeroom_locked()
        result = super().write(vals)
        if "date" in vals:
            for record in self.sudo():
                record._sync_examination_date()
        return result

    def _raise_homeroom_locked(self):
        """Raise the error of a homeroom change after generation.

        :raises ValueError: ``self`` is not a single record.
        :raises UserError: always.
        """
        self.ensure_one()
        error_message = (
            _(
                """
Context: Change health examination batch
Database ID: %s
Problem: The homeroom cannot change once examinations exist
Solution: Remove the examinations first, or create a new batch
"""
            )
            % (self.id,)
        )
        raise UserError(error_message)

    def _sync_examination_date(self):
        """Copy the date of the batch to its draft examinations.

        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        drafts = self.sudo().examination_ids.filtered(lambda r: r.state == "draft")
        if drafts:
            drafts.write({"date": self.date})

    def unlink(self):
        """Delete batches, refusing the ones that have examinations.

        :return: result of the underlying ``unlink``.
        :raises UserError: a batch still has examinations.
        """
        for record in self.sudo():
            if record.examination_ids:
                error_message = (
                    _(
                        """
Context: Delete health examination batch
Database ID: %s
Problem: The batch still has examinations
Solution: Delete its examinations first
"""
                    )
                    % (record.id,)
                )
                raise UserError(error_message)
        return super().unlink()

    def action_generate_examinations(self):
        """Create the missing examinations of the batch.

        One draft examination is created for every student with an open
        enrollment in the homeroom who has no examination in this batch
        yet, whatever its state, so running it again only adds the
        missing students and never touches the values already filled in.

        :return: ``True``.
        :raises odoo.exceptions.AccessError: the user cannot write the
            batch.
        :raises UserError: generation is not allowed for a record.
        """
        self.check_access_rights("write")
        self.check_access_rule("write")
        for record in self:
            record._check_generate_policy()
            record._check_generate_state()
            record._generate_examinations()
        return True

    def _check_generate_policy(self):
        """Check the generate policy of the active user.

        :raises ValueError: ``self`` is not a single record.
        :raises UserError: the policy does not grant the action.
        """
        self.ensure_one()
        if self.env.context.get("bypass_policy_check", False):
            return
        if not self.generate_examinations_ok:
            error_message = (
                _(
                    """
Context: Generate health examinations
Database ID: %s
Problem: Document is not allowed to generate examinations
Solution: Check generate examinations policy prerequisite
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    def _check_generate_state(self):
        """Refuse to generate examinations outside draft.

        :raises ValueError: ``self`` is not a single record.
        :raises UserError: the batch is not a draft.
        """
        self.ensure_one()
        if self.state != "draft":
            error_message = (
                _(
                    """
Context: Generate health examinations
Database ID: %s
Problem: Examinations can only be generated in draft
Solution: Restart the batch first
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    def _get_missing_enrollments(self):
        """Return the open enrollments that have no examination yet.

        Extension point of ``action_generate_examinations``. The
        enrollments are read as superuser, because the batch user has no
        right on the enrollment master data.

        :return: recordset of ``school_enrollment``.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        enrollments = (
            self.env["school_enrollment"]
            .sudo()
            .search(
                [
                    ("homeroom_id", "=", self.homeroom_id.id),
                    ("state", "=", "open"),
                ]
            )
        )
        done_students = self.sudo().examination_ids.mapped("student_id")
        return enrollments.filtered(lambda r: r.student_id not in done_students)

    def _prepare_examination_vals(self, enrollment):
        """Build the values of the examination of one student.

        Extension point of ``action_generate_examinations``.

        :param enrollment: the open enrollment of the student.
        :return: dict of values for ``school_health_examination``.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return {
            "batch_id": self.id,
            "batch_cancelled": False,
            "applied": False,
            "date": self.date,
            "student_id": enrollment.student_id.id,
            "enrollment_id": enrollment.id,
            "company_id": self.company_id.id,
            "user_id": self.user_id.id,
        }

    def _generate_examinations(self):
        """Create and prepare the missing examinations of the batch.

        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        Examination = (
            self.env["school_health_examination"]
            .sudo()
            .with_context(clean_context(self.env.context))
        )
        for enrollment in self._get_missing_enrollments():
            examination = Examination.create(self._prepare_examination_vals(enrollment))
            examination.action_load_aspects()

    def _get_active_examinations(self):
        """Return the examinations that are not cancelled.

        :return: recordset of ``school_health_examination`` (superuser).
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return self.sudo().examination_ids.filtered(lambda r: r.state != "cancel")

    def _get_student_names(self, examinations):
        """Return the names of the students of some examinations.

        :param examinations: recordset of ``school_health_examination``.
        :return: names joined by a comma, in the order of the records.
        """
        return ", ".join(examinations.mapped("student_id.display_name"))

    @ssi_decorator.pre_confirm_check()
    def _10_check_examinations_ready(self):
        """Refuse to confirm a batch whose examinations are not ready.

        ``pre_confirm_check`` hook fired by ``action_confirm``. The batch
        needs at least one examination that is not cancelled, and every
        one of them must pass the confirm checks of an examination (a
        value is filled in, one value per body measurement). All the
        failing students are named at once.

        :raises ValueError: ``self`` is not a single record.
        :raises UserError: no examination exists, or some are not ready.
        """
        self.ensure_one()
        examinations = self._get_active_examinations()
        if not examinations:
            error_message = (
                _(
                    """
Context: Confirm health examination batch
Database ID: %s
Problem: The batch has no examination to confirm
Solution: Generate the examinations first
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)
        failed = self.env["school_health_examination"]
        for examination in examinations.filtered(lambda r: r.state == "draft"):
            try:
                examination._10_check_has_value()
                examination._20_check_single_value_per_measurement()
            except UserError:
                failed |= examination
        if failed:
            error_message = (
                _(
                    """
Context: Confirm health examination batch
Database ID: %s
Problem: These students have no usable value: %s
Solution: Fill in the values, or remove the students not examined
"""
                )
                % (self.id, self._get_student_names(failed))
            )
            raise UserError(error_message)

    @ssi_decorator.post_confirm_action()
    def _10_confirm_examinations(self):
        """Confirm the draft examinations of the batch.

        ``post_confirm_action`` hook fired by ``action_confirm``. The date
        of the batch is copied to the examinations first. Approval is
        asked of the batch only, so the examinations create none.

        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        drafts = self.sudo().examination_ids.filtered(lambda r: r.state == "draft")
        if not drafts:
            return
        drafts.write({"date": self.date})
        drafts.with_context(bypass_policy_check=True).action_confirm()

    @ssi_decorator.pre_done_check()
    def _10_check_done_after_approval(self):
        """Refuse to finish a batch that did not go through approval.

        ``pre_done_check`` hook fired by ``action_done``. The batch has no
        finish button, so ``action_done`` is only legitimate as the
        automatic step after the last approval; a direct call is refused
        here because the finish policy does not apply.

        :raises ValueError: ``self`` is not a single record.
        :raises UserError: the batch is not confirmed, has no approval
            line, or is not fully approved.
        """
        self.ensure_one()
        if (
            self.state != "confirm"
            or not self.approval_ids
            or not self._check_all_approve()
        ):
            error_message = (
                _(
                    """
Context: Finish health examination batch
Database ID: %s
Problem: The batch can only be finished after all its approvals
Solution: Confirm the batch and have it approved
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    @ssi_decorator.post_done_action()
    def _10_done_examinations(self):
        """Finish the examinations of the batch.

        ``post_done_action`` hook fired by ``action_done``, not the
        approve hook: the approve hook fires at every approval level,
        while the batch is only done after the last one. Examinations
        waiting for approval are finished; the cancelled ones are left.
        When one examination cannot be finished the whole transaction is
        refused, naming the students.

        :raises ValueError: ``self`` is not a single record.
        :raises UserError: an examination is neither done nor cancelled
            after the forwarding.
        """
        self.ensure_one()
        examinations = self.sudo().examination_ids
        waiting = examinations.filtered(lambda r: r.state == "confirm")
        if waiting:
            waiting.with_context(bypass_policy_check=True).action_done()
        not_done = examinations.filtered(lambda r: r.state not in ("done", "cancel"))
        if not_done:
            error_message = (
                _(
                    """
Context: Finish health examination batch
Database ID: %s
Problem: These students could not be finished: %s
Solution: Check the examinations of these students
"""
                )
                % (self.id, self._get_student_names(not_done))
            )
            raise UserError(error_message)

    @ssi_decorator.post_reject_action()
    def _10_reject_examinations(self):
        """Reject the examinations waiting for approval.

        ``post_reject_action`` hook fired by ``action_reject_approval``.
        It only acts when the batch really is rejected, because the
        action does nothing when the user has no pending approval.

        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        if self.state != "reject":
            return
        waiting = self.sudo().examination_ids.filtered(lambda r: r.state == "confirm")
        if waiting:
            waiting.write({"state": "reject"})

    @ssi_decorator.pre_cancel_check()
    def _10_check_examinations_untouched(self):
        """Refuse to cancel a done batch when a measurement changed.

        ``pre_cancel_check`` hook fired by ``action_cancel``. Every done
        examination applies its own check; the whole batch is refused,
        naming all the students concerned, and the other students can
        still be cancelled one by one.

        :raises ValueError: ``self`` is not a single record.
        :raises UserError: a measurement of some students has changed.
        """
        self.ensure_one()
        if self.state != "done":
            return
        failed = self.env["school_health_examination"]
        done = self.sudo().examination_ids.filtered(lambda r: r.state == "done")
        for examination in done:
            try:
                examination._10_check_measurements_untouched()
            except UserError:
                failed |= examination
        if failed:
            error_message = (
                _(
                    """
Context: Cancel health examination batch
Database ID: %s
Problem: The measurement of these students has changed: %s
Solution: Cancel is refused; add a new examination to correct it
"""
                )
                % (self.id, self._get_student_names(failed))
            )
            raise UserError(error_message)

    @ssi_decorator.post_cancel_action()
    def _10_cancel_examinations(self):
        """Cancel the examinations that are not cancelled yet.

        ``post_cancel_action`` hook fired by ``action_cancel``. The
        cancel reason of the batch is passed on, and the examinations
        are flagged as cancelled by the batch so that a restart revives
        them, unlike the ones cancelled alone.

        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        examinations = self._get_active_examinations()
        if not examinations:
            return
        examinations.write({"batch_cancelled": True})
        examinations.with_context(bypass_policy_check=True).action_cancel(
            self.cancel_reason_id
        )

    @ssi_decorator.post_restart_action()
    def _10_restart_examinations(self):
        """Restart the examinations that went with the batch.

        ``post_restart_action`` hook fired by ``action_restart``. The
        rejected examinations and the ones cancelled by the batch go back
        to draft; the ones cancelled alone stay cancelled.

        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        examinations = self.sudo().examination_ids.filtered(
            lambda r: r.state == "reject" or (r.state == "cancel" and r.batch_cancelled)
        )
        if not examinations:
            return
        examinations.with_context(bypass_policy_check=True).action_restart()
        examinations.write({"batch_cancelled": False})

    @ssi_decorator.insert_on_form_view()
    def _insert_form_element(self, view_arch):
        if self._automatically_insert_view_element:
            view_arch = self._reconfigure_statusbar_visible(view_arch)
        return view_arch
