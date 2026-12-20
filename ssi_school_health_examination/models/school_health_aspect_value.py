# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SchoolHealthAspectValue(models.Model):
    """
    Represents one value a choice health aspect can be scored with,
    for example Good, Fair, or Poor. The values belong to a single
    aspect and are listed in the order of their sequence.
    """

    _name = "school_health_aspect_value"
    _description = "School Health Aspect Value"
    _order = "sequence, id"

    aspect_id = fields.Many2one(
        string="Aspect",
        comodel_name="school_health_aspect",
        required=True,
        ondelete="cascade",
        index=True,
        help="Aspect this value belongs to.",
    )
    name = fields.Char(
        string="Name",
        required=True,
        translate=True,
        help="Label of the value, shown when a student is scored.",
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
        help="Display order of the value. Lower values appear first.",
    )

    @api.constrains("aspect_id", "name")
    def _check_unique_name(self):
        """Refuse two values with the same name on one aspect.

        Delegates to ``_check_unique_name_condition``.

        :raises ValidationError: the name is already used on the aspect.
        """
        for record in self.sudo():
            if not record._check_unique_name_condition():
                error_message = (
                    _(
                        """
Context: Set health aspect value
Database ID: %s
Problem: Value '%s' already exists on the aspect
Solution: Use a different name for the value
"""
                    )
                    % (record.id, record.name)
                )
                raise ValidationError(error_message)

    def _check_unique_name_condition(self):
        """Return whether the name is unique within the aspect.

        Extension point of ``_check_unique_name``.

        :return: ``True`` when no other value of the aspect has the name.
        :raises ValueError: ``self`` is not a single record.
        """
        self.ensure_one()
        duplicate = self.search_count(
            [
                ("id", "!=", self.id),
                ("aspect_id", "=", self.aspect_id.id),
                ("name", "=", self.name),
            ]
        )
        return not duplicate
