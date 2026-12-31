# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class SchoolHealthExaminationScore(models.Model):
    """
    Represents the value scored on one aspect of a student health
    examination: either one of the values of a choice aspect, or a
    number for a numeric aspect. A score can only be created, changed,
    or deleted while its examination is a draft.
    """

    _name = "school_health_examination_score"
    _description = "Student Health Examination Score"
    _rec_name = "aspect_id"
    _order = "id"

    examination_id = fields.Many2one(
        string="Examination",
        comodel_name="school_health_examination",
        required=True,
        ondelete="cascade",
        index=True,
        help="Examination this score belongs to.",
    )
    aspect_id = fields.Many2one(
        string="Aspect",
        comodel_name="school_health_aspect",
        required=True,
        ondelete="restrict",
        help="Aspect that is scored.",
    )
    value_type = fields.Selection(
        string="Value Type",
        related="aspect_id.value_type",
        readonly=True,
        help="How the aspect is scored: a choice or a number.",
    )
    body_measurement = fields.Selection(
        string="Body Measurement",
        related="aspect_id.body_measurement",
        readonly=True,
        help="Measurement history that receives the number when the "
        "examination is done.",
    )
    uom_label = fields.Char(
        string="Unit Label",
        related="aspect_id.uom_label",
        readonly=True,
        help="Unit of the number, for example cm or kg.",
    )
    value_id = fields.Many2one(
        string="Value",
        comodel_name="school_health_aspect_value",
        domain="[('aspect_id', '=', aspect_id)]",
        ondelete="restrict",
        help="Value picked for a choice aspect.",
    )
    value_numeric = fields.Float(
        string="Number",
        help="Number entered for a numeric aspect. Zero means the aspect "
        "was not measured.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Create scores, only on draft examinations.

        The examination is checked after the creation, so that one given
        through a context default is checked as well.

        :param list vals_list: values of the scores to create.
        :return: the created scores.
        :raises UserError: an examination is not a draft.
        """
        records = super().create(vals_list)
        self._check_examination_draft(records.sudo().mapped("examination_id"))
        return records

    def write(self, vals):
        """Write scores, only on draft examinations.

        Both the examination the scores belong to and the one they move
        to are checked.

        :param dict vals: values to write.
        :return: result of the underlying ``write``.
        :raises UserError: an examination is not a draft.
        """
        examinations = self.sudo().mapped("examination_id")
        if vals.get("examination_id"):
            examinations |= (
                self.env["school_health_examination"]
                .sudo()
                .browse(vals["examination_id"])
            )
        self._check_examination_draft(examinations)
        return super().write(vals)

    def unlink(self):
        """Delete scores, only on draft examinations.

        :return: result of the underlying ``unlink``.
        :raises UserError: an examination is not a draft.
        """
        self._check_examination_draft(self.sudo().mapped("examination_id"))
        return super().unlink()

    @api.model
    def _check_examination_draft(self, examinations):
        """Refuse a score change on an examination outside draft.

        :param examinations: examinations the change touches.
        :raises UserError: one of them is not a draft.
        """
        for examination in examinations:
            if examination.state != "draft":
                error_message = (
                    _(
                        """
Context: Change health examination score
Database ID: %s
Problem: Scores can only change while the examination is a draft
Solution: Restart the document to change its scores
"""
                    )
                    % (examination.id,)
                )
                raise UserError(error_message)

    @api.constrains("examination_id", "aspect_id")
    def _check_unique_aspect(self):
        """Refuse two scores for the same aspect on one examination.

        Delegates to ``_check_unique_aspect_condition``.

        :raises ValidationError: the aspect is already scored.
        """
        for record in self.sudo():
            if not record._check_unique_aspect_condition():
                error_message = (
                    _(
                        """
Context: Set health examination score
Database ID: %s
Problem: Aspect '%s' is already scored on this examination
Solution: Keep a single score per aspect
"""
                    )
                    % (record.id, record.aspect_id.name)
                )
                raise ValidationError(error_message)

    def _check_unique_aspect_condition(self):
        """Return whether the aspect is scored once on the examination.

        Extension point of ``_check_unique_aspect``.

        :return: ``True`` when no other score of the examination has the
            same aspect.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        duplicate = self.search_count(
            [
                ("id", "!=", self.id),
                ("examination_id", "=", self.examination_id.id),
                ("aspect_id", "=", self.aspect_id.id),
            ]
        )
        return not duplicate

    @api.constrains("aspect_id", "value_id")
    def _check_value_of_aspect(self):
        """Refuse a value that belongs to another aspect.

        Delegates to ``_check_value_of_aspect_condition``.

        :raises ValidationError: the value belongs to another aspect.
        """
        for record in self.sudo():
            if not record._check_value_of_aspect_condition():
                error_message = (
                    _(
                        """
Context: Set health examination score
Database ID: %s
Problem: Value '%s' does not belong to aspect '%s'
Solution: Pick a value of the scored aspect
"""
                    )
                    % (record.id, record.value_id.name, record.aspect_id.name)
                )
                raise ValidationError(error_message)

    def _check_value_of_aspect_condition(self):
        """Return whether the value belongs to the scored aspect.

        Extension point of ``_check_value_of_aspect``.

        :return: ``True`` without a value, or when its aspect matches.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return not self.value_id or self.value_id.aspect_id == self.aspect_id

    @api.constrains("aspect_id", "value_id", "value_numeric")
    def _check_value_matches_type(self):
        """Refuse a value that does not suit the aspect value type.

        Delegates to ``_check_value_matches_type_condition``.

        :raises ValidationError: a choice aspect holds a number, or a
            numeric aspect holds a choice value.
        """
        for record in self.sudo():
            if not record._check_value_matches_type_condition():
                error_message = (
                    _(
                        """
Context: Set health examination score
Database ID: %s
Problem: The value does not suit the value type of aspect '%s'
Solution: Use a choice value for a choice aspect, and a number for a
numeric aspect
"""
                    )
                    % (record.id, record.aspect_id.name)
                )
                raise ValidationError(error_message)

    def _check_value_matches_type_condition(self):
        """Return whether the filled value suits the aspect type.

        Extension point of ``_check_value_matches_type``.

        :return: ``True`` when a choice aspect has no number and a
            numeric aspect has no choice value.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        if self.value_type == "choice":
            return not self.value_numeric
        return not self.value_id

    @api.constrains("value_numeric")
    def _check_value_numeric_positive(self):
        """Refuse a negative number.

        Delegates to ``_check_value_numeric_positive_condition``.

        :raises ValidationError: the number is below zero.
        """
        for record in self.sudo():
            if not record._check_value_numeric_positive_condition():
                error_message = (
                    _(
                        """
Context: Set health examination score
Database ID: %s
Problem: The number of aspect '%s' is negative
Solution: Enter zero or a positive number
"""
                    )
                    % (record.id, record.aspect_id.name)
                )
                raise ValidationError(error_message)

    def _check_value_numeric_positive_condition(self):
        """Return whether the number is not negative.

        Extension point of ``_check_value_numeric_positive``.

        :return: ``True`` when ``value_numeric`` is zero or more.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return self.value_numeric >= 0.0
