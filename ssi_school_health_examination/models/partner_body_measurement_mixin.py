# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class PartnerBodyMeasurementMixin(models.AbstractModel):
    # Extension of ``partner.body_measurement.mixin``: links a
    # measurement line back to the health examination score that
    # created it, and locks height, weight, and head circumference
    # against direct entry. Only code running as superuser (the done
    # and cancel hooks of the examination) can create, change, or
    # delete a line, for every user and every contact.

    _inherit = "partner.body_measurement.mixin"

    health_examination_score_id = fields.Many2one(
        string="Health Examination Score",
        comodel_name="school_health_examination_score",
        readonly=True,
        copy=False,
        ondelete="restrict",
        help="The health examination score that created this line. Empty "
        "for a line recorded before the examination existed.",
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Refuse to create a measurement line directly.

        :param list vals_list: values of the lines to create.
        :return: the created lines.
        :raises UserError: the caller is not running as superuser.
        """
        self._check_measurement_unlocked()
        return super().create(vals_list)

    def write(self, vals):
        """Refuse to change a measurement line directly.

        :param dict vals: values to write.
        :return: result of the underlying ``write``.
        :raises UserError: the caller is not running as superuser.
        """
        self._check_measurement_unlocked()
        return super().write(vals)

    def unlink(self):
        """Refuse to delete a measurement line directly.

        :return: result of the underlying ``unlink``.
        :raises UserError: the caller is not running as superuser.
        """
        self._check_measurement_unlocked()
        return super().unlink()

    def _check_measurement_unlocked(self):
        """Allow measurement changes only in superuser mode.

        Superuser mode is the one path the health examination uses. A
        context flag is not accepted, because the context can be sent
        by a client.

        :raises UserError: the environment is not superuser.
        """
        if self.env.su:
            return
        error_message = _(
            """
Context: Change body measurement
Database ID: not applicable
Problem: Height, weight, and head circumference can only be changed
through a health examination
Solution: Create a Student Health Examination and get it approved
"""
        )
        raise UserError(error_message)
