# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

BODY_MEASUREMENT_MODELS = {
    "height": "partner.height",
    "weight": "partner.weight",
    "head_circumference": "partner.head_circumference",
}


class SchoolHealthAspect(models.Model):
    """
    Represents one aspect assessed in a student health examination,
    such as teeth, eyes, or height. An aspect is either a choice aspect,
    scored by picking one of its predefined values (for example Good,
    Fair, Poor), or a numeric aspect, scored by a number. A numeric
    aspect may be linked to a body measurement (height, weight, or head
    circumference): the number then becomes a line of the matching
    measurement history of the student when the examination is done.
    """

    _name = "school_health_aspect"
    _inherit = ["mixin.master_data"]
    _description = "School Health Aspect"
    _order = "sequence, id"

    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Display order of the aspect. Lower values appear first.",
    )
    value_type = fields.Selection(
        string="Value Type",
        selection=[
            ("choice", "Choice"),
            ("numeric", "Numeric"),
        ],
        required=True,
        default="choice",
        help="How the aspect is scored. Choice: pick one of the values "
        "listed on the aspect. Numeric: enter a number.",
    )
    uom_label = fields.Char(
        string="Unit Label",
        help="Unit shown next to a numeric value, for example cm or kg.",
    )
    value_ids = fields.One2many(
        string="Values",
        comodel_name="school_health_aspect_value",
        inverse_name="aspect_id",
        copy=True,
        help="Values a choice aspect can be scored with.",
    )
    body_measurement = fields.Selection(
        string="Body Measurement",
        selection=[
            ("height", "Height (cm)"),
            ("weight", "Weight (kg)"),
            ("head_circumference", "Head Circumference (cm)"),
        ],
        help="Measurement history that receives the number scored on this "
        "aspect when the examination is done. Only for numeric aspects, "
        "and at most one active aspect per measurement.",
    )

    @api.constrains("value_type", "value_ids")
    def _check_numeric_without_values(self):
        """Refuse values on a numeric aspect.

        Delegates to ``_check_numeric_without_values_condition``.

        :raises ValidationError: a numeric aspect has values.
        """
        for record in self.sudo():
            if not record._check_numeric_without_values_condition():
                error_message = (
                    _(
                        """
Context: Set health aspect value type
Database ID: %s
Problem: Numeric aspect '%s' has values
Solution: Remove the values or set the value type to Choice
"""
                    )
                    % (record.id, record.name)
                )
                raise ValidationError(error_message)

    def _check_numeric_without_values_condition(self):
        """Return whether the aspect values match its value type.

        Extension point of ``_check_numeric_without_values``.

        :return: ``False`` for a numeric aspect that holds values.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return not (self.value_type == "numeric" and self.value_ids)

    @api.constrains("value_type", "body_measurement")
    def _check_body_measurement_numeric(self):
        """Restrict the body measurement link to numeric aspects.

        Delegates to ``_check_body_measurement_numeric_condition``.

        :raises ValidationError: a choice aspect has a body measurement.
        """
        for record in self.sudo():
            if not record._check_body_measurement_numeric_condition():
                error_message = (
                    _(
                        """
Context: Set health aspect body measurement
Database ID: %s
Problem: Choice aspect '%s' is linked to a body measurement
Solution: Clear the body measurement or set the value type to Numeric
"""
                    )
                    % (record.id, record.name)
                )
                raise ValidationError(error_message)

    def _check_body_measurement_numeric_condition(self):
        """Return whether the body measurement suits the value type.

        Extension point of ``_check_body_measurement_numeric``.

        :return: ``False`` for a choice aspect with a body measurement.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        return not (self.body_measurement and self.value_type != "numeric")

    @api.constrains("body_measurement", "active")
    def _check_single_active_body_measurement(self):
        """Allow one active aspect per body measurement.

        Delegates to ``_check_single_active_body_measurement_condition``.

        :raises ValidationError: another active aspect feeds the same
            measurement history.
        """
        for record in self.sudo():
            if not record._check_single_active_body_measurement_condition():
                error_message = (
                    _(
                        """
Context: Set health aspect body measurement
Database ID: %s
Problem: Another active aspect already feeds the measurement of '%s'
Solution: Archive the other aspect or clear the body measurement
"""
                    )
                    % (record.id, record.name)
                )
                raise ValidationError(error_message)

    def _check_single_active_body_measurement_condition(self):
        """Return whether no rival aspect feeds the same measurement.

        Inactive aspects and aspects without a body measurement are
        always accepted. Extension point of
        ``_check_single_active_body_measurement``.

        :return: ``True`` when no other active aspect shares the
            measurement.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        if not self.active or not self.body_measurement:
            return True
        duplicate = self.search_count(
            [
                ("id", "!=", self.id),
                ("active", "=", True),
                ("body_measurement", "=", self.body_measurement),
            ]
        )
        return not duplicate
