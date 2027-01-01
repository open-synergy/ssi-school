# Copyright 2025 OpenSynergy Indonesia
# Copyright 2025 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, models

from .school_enrollment_operating_unit_mixin import (
    derive_operating_unit_from_school_vals,
    get_operating_unit_id_from_school,
)


class SchoolHomeroom(models.Model):
    # Adds single operating unit support to School Homeroom. The operating
    # unit follows the school when the school has exactly one, and it is
    # propagated to every enrollment generated from the Homeroom batch.

    _name = "school_homeroom"
    _inherit = [
        "school_homeroom",
        "mixin.single_operating_unit",
    ]

    @api.model
    def create(self, vals):
        """Derive ``operating_unit_id`` from ``school_id`` on create.

        An ``operating_unit_id`` passed explicitly in ``vals`` wins over
        the school's own operating unit, which in turn wins over the
        creating user's default operating unit.

        :param vals: values for the new record
        :return: the created ``school_homeroom`` record
        """
        derive_operating_unit_from_school_vals(self.env, vals)
        return super().create(vals)

    def write(self, vals):
        """Re-derive ``operating_unit_id`` when ``school_id`` changes.

        Only triggers when ``school_id`` is part of ``vals`` and
        ``operating_unit_id`` is not.

        :param vals: values to write
        :return: True
        """
        derive_operating_unit_from_school_vals(self.env, vals)
        return super().write(vals)

    @api.onchange("school_id")
    def onchange_operating_unit_id(self):
        """Set ``operating_unit_id`` from the selected school.

        The value is only set when the school has exactly one operating
        unit; otherwise the current value is left untouched.
        """
        if self.school_id and len(self.school_id.operating_unit_ids) == 1:
            self.operating_unit_id = self.school_id.operating_unit_ids

    def _prepare_enrollment_vals(self, student_id):
        """Add the operating unit to the values of a generated enrollment.

        The school's own operating unit is used when the school has
        exactly one; otherwise the Homeroom's operating unit is used.

        :param student_id: database id of the ``school_student``
        :return: dict of ``school_enrollment`` create values
        """
        res = super()._prepare_enrollment_vals(student_id)
        operating_unit_id = get_operating_unit_id_from_school(
            self.env, self.school_id.id
        )
        res["operating_unit_id"] = operating_unit_id or self.operating_unit_id.id
        return res
