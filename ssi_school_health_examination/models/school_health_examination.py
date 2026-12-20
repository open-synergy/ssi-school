# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

from odoo.addons.ssi_decorator import ssi_decorator

from .school_health_aspect import BODY_MEASUREMENT_MODELS

# Fields that make up the content of an examination. They can only be
# written while the document is a draft.
CONTENT_FIELDS = ("date", "student_id", "note", "score_ids")

# Fields that only the system may write. They are readonly in the views,
# but readonly is not enforced by the server, so ``create`` and ``write``
# refuse them for everyone except the superuser.
PROTECTED_FIELDS = ("applied", "enrollment_id")


class SchoolHealthExamination(models.Model):
    """
    Represents the health examination of one student: a dated document
    that holds one score per assessed aspect (teeth, eyes, height, and
    so on). The document follows the approval workflow Draft -> Confirm
    -> Approve -> Done (+ Cancel from draft, confirm, reject, and done).
    When it turns done, every score linked to a body measurement adds one
    dated line to the matching measurement history (height, weight, head
    circumference) of the student's contact; cancelling a done document
    removes those lines again, unless a newer measurement exists. A
    document that has once been applied can never be deleted.
    """

    _name = "school_health_examination"
    _inherit = [
        "mixin.transaction_cancel",
        "mixin.transaction_done",
        "mixin.transaction_confirm",
    ]
    _description = "Student Health Examination"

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
        default=lambda r: fields.Date.context_today(r),
        required=True,
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="The date the examination was carried out. It becomes the "
        "date of the measurement lines added when the document is done.",
    )
    student_id = fields.Many2one(
        string="Student",
        comodel_name="school_student",
        required=True,
        ondelete="restrict",
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="The student who is examined.",
    )
    enrollment_id = fields.Many2one(
        string="Enrollment",
        comodel_name="school_enrollment",
        compute="_compute_enrollment_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The open enrollment of the student at the time the student "
        "was chosen. It does not follow later changes of the enrollment.",
    )
    academic_year_id = fields.Many2one(
        string="Academic Year",
        comodel_name="school_academic_year",
        related="enrollment_id.academic_year_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The academic year of the enrollment.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        related="enrollment_id.academic_term_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The academic term of the enrollment.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        related="enrollment_id.grade_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The grade of the enrollment.",
    )
    grade_class_id = fields.Many2one(
        string="Grade Class",
        comodel_name="school_grade_class",
        related="enrollment_id.grade_class_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The grade class of the enrollment.",
    )
    homeroom_id = fields.Many2one(
        string="Homeroom",
        comodel_name="school_homeroom",
        related="enrollment_id.homeroom_id",
        store=True,
        readonly=True,
        compute_sudo=True,
        help="The homeroom of the enrollment.",
    )
    note = fields.Text(
        string="Note",
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="Free remarks about the examination of this student.",
    )
    score_ids = fields.One2many(
        string="Scores",
        comodel_name="school_health_examination_score",
        inverse_name="examination_id",
        copy=True,
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
        help="The value scored on each assessed aspect.",
    )
    applied = fields.Boolean(
        string="Applied",
        readonly=True,
        copy=False,
        help="Set when the document has been done and added its "
        "measurements to the history. A document that has been applied "
        "can never be deleted.",
    )

    @api.depends("student_id")
    def _compute_enrollment_id(self):
        """Take the open enrollment of the chosen student.

        The enrollment is read from ``student_id.active_enrollment_id``
        and only re-read when the student changes, so the document keeps
        the enrollment it was prepared with.
        """
        for record in self:
            record.enrollment_id = record.student_id.active_enrollment_id

    @api.constrains("student_id", "enrollment_id")
    def _check_enrollment_exists(self):
        """Refuse a student without an active enrollment.

        Delegates to ``_check_enrollment_exists_condition``.

        :raises ValidationError: the student has no active enrollment.
        """
        for record in self.sudo():
            if not record._check_enrollment_exists_condition():
                error_message = (
                    _(
                        """
Context: Set health examination student
Database ID: %s
Problem: Student '%s' has no active enrollment
Solution: Select a student with an open enrollment
"""
                    )
                    % (record.id, record.student_id.display_name)
                )
                raise ValidationError(error_message)

    def _check_enrollment_exists_condition(self):
        """Return whether the document has an enrollment.

        Extension point of ``_check_enrollment_exists``.

        :return: ``True`` when ``enrollment_id`` is set.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return bool(self.enrollment_id)

    @api.model_create_multi
    def create(self, vals_list):
        """Create documents, refusing the fields reserved to the system.

        :param list vals_list: values of the documents to create.
        :return: the created documents.
        :raises UserError: ``applied`` or ``enrollment_id`` is given by a
            user that is not the superuser, in the values or through a
            ``default_<field>`` key of the context.
        """
        self._check_protected_vals(vals_list)
        if not self.env.su:
            defaults = [
                name
                for name in PROTECTED_FIELDS
                if "default_%s" % name in self.env.context
            ]
            if defaults:
                self._raise_protected_error(defaults)
        return super().create(vals_list)

    def _check_protected_vals(self, vals_list):
        """Refuse the fields reserved to the system.

        ``applied`` and ``enrollment_id`` can only be written by the
        superuser, which is how the workflow itself writes them. Setting
        ``applied`` back to false on a document that has been applied is
        refused for everyone, the superuser included.

        :param list vals_list: values about to be written.
        :raises UserError: a reserved field is written by a user that is
            not the superuser, or an applied document is un-applied.
        """
        for vals in vals_list:
            reserved = [name for name in PROTECTED_FIELDS if name in vals]
            if reserved and not self.env.su:
                self._raise_protected_error(reserved)
            if "applied" in vals and not vals["applied"]:
                if any(self.sudo().mapped("applied")):
                    self._raise_protected_error(["applied"])

    def _raise_protected_error(self, names):
        """Raise the error of a refused reserved field.

        :param list names: technical names of the refused fields.
        :raises UserError: always.
        """
        error_message = (
            _(
                """
Context: Change health examination
Database ID: not applicable
Problem: Field(s) %s can only be set by the system
Solution: Use the document workflow instead of writing the field
"""
            )
            % (", ".join(names),)
        )
        raise UserError(error_message)

    def write(self, vals):
        """Write the document, keeping its content frozen outside draft.

        The date, student, note, and scores can only change while the
        document is a draft; the workflow itself only writes other
        fields, such as the state.

        :param dict vals: values to write.
        :return: result of the underlying ``write``.
        :raises UserError: a content field changes on a document that is
            not a draft, or a field reserved to the system is written.
        """
        self._check_protected_vals([vals])
        if set(CONTENT_FIELDS) & set(vals):
            for record in self.sudo():
                if record.state != "draft":
                    error_message = (
                        _(
                            """
Context: Change health examination
Database ID: %s
Problem: The content of an examination can only change in draft
Solution: Restart the document to change it
"""
                        )
                        % (record.id,)
                    )
                    raise UserError(error_message)
        return super().write(vals)

    def _check_state_unlink(self, force_unlink=False):
        """Keep every document that has ever been applied.

        :param bool force_unlink: skip the standard state check.
        :return: ``False`` when the document has been applied, even if
            ``force_unlink`` is set.
        """
        self.ensure_one()
        if self.applied:
            return False
        return super()._check_state_unlink(force_unlink)

    def action_load_aspects(self):
        """Add one score for every active aspect not scored yet.

        Only available in draft. Existing scores are left untouched, so
        values already filled in are kept.

        :return: ``True``.
        :raises UserError: the document is not a draft.
        """
        for record in self:
            record._check_load_aspects_state()
            vals = record._prepare_missing_score_vals()
            if vals:
                record.write({"score_ids": [(0, 0, item) for item in vals]})
        return True

    def _check_load_aspects_state(self):
        """Refuse to load aspects outside draft.

        :raises ValueError: ``self`` is not a single record.
        :raises UserError: the document is not a draft.
        """
        self.ensure_one()
        if self.state != "draft":
            error_message = (
                _(
                    """
Context: Load health aspects
Database ID: %s
Problem: Aspects can only be loaded in draft
Solution: Restart the document first
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    def _prepare_missing_score_vals(self):
        """Build the values of the scores that are still missing.

        Extension point of ``action_load_aspects``: one entry per active
        aspect that has no score on this document, in aspect order.

        :return: list of ``school_health_examination_score`` values.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        scored = self.score_ids.mapped("aspect_id")
        aspects = self.env["school_health_aspect"].search(
            [("id", "not in", scored.ids)]
        )
        return [{"aspect_id": aspect.id} for aspect in aspects]

    def _get_filled_scores(self):
        """Return the scores that hold a value.

        A choice score is filled when it has a value; a numeric score is
        filled when its number is greater than zero, because zero means
        the aspect was not measured.

        :return: recordset of ``school_health_examination_score``.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return self.score_ids.filtered(lambda r: r.value_id or r.value_numeric > 0.0)

    @ssi_decorator.pre_confirm_check()
    def _10_check_has_value(self):
        """Refuse to confirm an examination without any value.

        ``pre_confirm_check`` hook fired by ``action_confirm`` while the
        document is still a draft.

        :raises ValueError: ``self`` is not a single record.
        :raises ValidationError: no score has a value.
        """
        self.ensure_one()
        if not self._get_filled_scores():
            error_message = (
                _(
                    """
Context: Confirm health examination
Database ID: %s
Problem: No value is filled in for student '%s'
Solution: Fill in at least one value before confirming
"""
                )
                % (self.id, self.student_id.display_name)
            )
            raise ValidationError(error_message)

    @ssi_decorator.pre_confirm_check()
    def _20_check_single_value_per_measurement(self):
        """Refuse two filled scores for the same body measurement.

        ``pre_confirm_check`` hook fired by ``action_confirm``. Exactly
        one line may be added per measurement, so at most one filled
        score may feed each of height, weight, and head circumference.

        :raises ValueError: ``self`` is not a single record.
        :raises ValidationError: a measurement is fed by several scores.
        """
        self.ensure_one()
        seen = set()
        for score in self._get_filled_scores():
            measurement = score.body_measurement
            if not measurement:
                continue
            if measurement in seen:
                error_message = (
                    _(
                        """
Context: Confirm health examination
Database ID: %s
Problem: More than one value is filled in for the measurement '%s' of
student '%s'
Solution: Keep a single value per measurement
"""
                    )
                    % (self.id, measurement, self.student_id.display_name)
                )
                raise ValidationError(error_message)
            seen.add(measurement)

    @ssi_decorator.pre_done_check()
    def _10_check_done_after_approval(self):
        """Refuse to finish a document that did not go through approval.

        ``pre_done_check`` hook fired by ``action_done``. The document
        has no finish button, so ``action_done`` is only legitimate as
        the automatic step after the last approval; it is also reachable
        by direct call, where the finish policy does not apply. The
        document must be waiting for approval and every approval line
        must be approved, which also refuses a second call on a document
        that is already done.

        :raises ValueError: ``self`` is not a single record.
        :raises UserError: the document is not confirmed, has no
            approval line, or is not fully approved.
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
Context: Finish health examination
Database ID: %s
Problem: The document can only be finished after all its approvals
Solution: Confirm the document and have it approved
"""
                )
                % (self.id,)
            )
            raise UserError(error_message)

    @ssi_decorator.post_done_action()
    def _20_apply_measurements(self):
        """Add the measurements of the document to the history.

        ``post_done_action`` hook fired by ``action_done``. For every
        score linked to a body measurement and greater than zero, one
        line is created as superuser, because the measurement models are
        locked against direct entry. The document is then flagged as
        applied.

        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        for score in self.score_ids:
            model = BODY_MEASUREMENT_MODELS.get(score.body_measurement)
            if model and score.value_numeric > 0.0:
                self.env[model].sudo().create(self._prepare_measurement_vals(score))
        self.sudo().write({"applied": True})

    def _prepare_measurement_vals(self, score):
        """Build the values of one measurement line.

        Extension point of ``_20_apply_measurements``.

        :param score: the ``school_health_examination_score`` applied.
        :return: dict of values for the measurement model.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return {
            "date": self.date,
            "partner_id": self.student_id.contact_id.id,
            "value": score.value_numeric,
            "health_examination_score_id": score.id,
        }

    def _get_applied_measurements(self):
        """Return the measurement lines created by this document.

        :return: list of recordsets (superuser environment), one per
            measurement model.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return [
            self.env[model]
            .sudo()
            .search([("health_examination_score_id", "in", self.score_ids.ids)])
            for model in BODY_MEASUREMENT_MODELS.values()
        ]

    @ssi_decorator.pre_cancel_check()
    def _10_check_measurements_untouched(self):
        """Refuse to cancel a done document whose lines changed.

        ``pre_cancel_check`` hook fired by ``action_cancel`` before the
        state changes. Only a done document is checked. The lines it
        created are kept, and the cancel refused, when a newer line of
        the same measurement exists on the contact (a larger id with the
        same or a later date), or when the date or value of a line no
        longer equals the document.

        :raises ValueError: ``self`` is not a single record.
        :raises UserError: a created line has been overtaken or changed.
        """
        self.ensure_one()
        if self.state != "done":
            return
        for lines in self._get_applied_measurements():
            for line in lines:
                if not self._check_measurement_line_untouched(line, lines):
                    error_message = (
                        _(
                            """
Context: Cancel health examination
Database ID: %s
Problem: The measurement of student '%s' has changed since this
examination was done
Solution: Cancel is refused; add a new examination to correct it
"""
                        )
                        % (self.id, self.student_id.display_name)
                    )
                    raise UserError(error_message)

    def _check_measurement_line_untouched(self, line, own_lines):
        """Return whether a created line can still be taken back.

        Extension point of ``_10_check_measurements_untouched``.

        :param line: the measurement line created by this document.
        :param own_lines: all lines of the same model created by this
            document, which never count as newer lines.
        :return: ``True`` when nothing newer exists on the contact and
            the line still equals the document.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        score = line.health_examination_score_id
        if line.date != self.date or line.value != score.value_numeric:
            return False
        newer = line.search_count(
            [
                ("partner_id", "=", line.partner_id.id),
                ("id", ">", line.id),
                ("id", "not in", own_lines.ids),
                ("date", ">=", line.date),
            ]
        )
        return not newer

    @ssi_decorator.post_cancel_action()
    def _20_remove_measurements(self):
        """Remove the measurement lines created by this document.

        ``post_cancel_action`` hook fired by ``action_cancel``. A
        document cancelled from any other state than done has created no
        line, so nothing is removed. The lines are deleted as superuser.

        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        for lines in self._get_applied_measurements():
            lines.unlink()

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
