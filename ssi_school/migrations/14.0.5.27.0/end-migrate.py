# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.5.26.x -> 14.0.5.27.0
#
# Changes: the billing breakdown moves to
#          ``school_enrollment_payment_term`` (new stored computed
#          fields) and the ``school_enrollment`` totals become sums
#          of those fields. Settled and Payments Received are now
#          computed differently for draft, cancelled, and manual
#          terms. Odoo never recomputes an existing stored compute
#          field on module update, so the stored values must be
#          replayed here. See open-synergy/ssi-school#530.
#
# This is an ``end-`` script on purpose: extension modules add their
# deductions by overriding the term hooks, and those overrides are
# not loaded yet while the ``post-`` scripts of this module run.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)

TERM_FIELDS = (
    "amount_paid",
    "amount_residual",
    "amount_deduction",
    "amount_net",
    "amount_deducted",
    "amount_deduction_pending",
    "amount_payment",
    "amount_other_credit",
    "amount_outstanding",
)

ENROLLMENT_FIELDS = (
    "amount_total",
    "amount_paid",
    "amount_residual",
    "amount_deduction",
    "amount_net",
    "amount_deducted",
    "amount_deduction_pending",
    "amount_payment",
    "amount_other_credit",
    "amount_outstanding",
    "payment_status",
)


def _recompute(env, model_name, field_names):
    """Replay the stored computes of ``field_names`` on every record.

    Uses ``env.add_to_compute`` and ``flush`` so that the values are
    written at the field level and the model's ``write()`` override,
    which refuses changes on locked terms, is not called.

    :param env: the migration environment
    :param model_name: technical name of the model
    :param field_names: names of the stored computed fields
    :return: the recomputed recordset
    """
    records = env[model_name].search([])
    for field_name in field_names:
        env.add_to_compute(records._fields[field_name], records)
    records.flush(list(field_names))
    return records


@openupgrade.migrate()
def migrate(env, version):
    """Recompute the billing fields of every term and enrollment.

    Terms are recomputed first because the enrollment totals are sums
    of the term fields.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; rewrites the stored billing columns
    """
    terms = _recompute(env, "school_enrollment_payment_term", TERM_FIELDS)
    enrollments = _recompute(env, "school_enrollment", ENROLLMENT_FIELDS)
    _logger.info(
        "Recomputed billing fields on %s payment term(s) and %s " "enrollment(s).",
        len(terms),
        len(enrollments),
    )
