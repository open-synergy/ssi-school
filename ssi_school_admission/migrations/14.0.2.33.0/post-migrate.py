# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.2.32.0 -> 14.0.2.33.0
#
# Changes: the billing breakdown moves to
#          ``school_admission_payment_term`` and the admission header
#          becomes the sum of its terms. The stored values of existing
#          records are rebuilt here.
#
# Note: ``env.add_to_compute`` + ``flush`` writes at the field level,
#       so it does not call ``write()`` and does not trip the addendum
#       lock of an already locked term.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)

TERM_FIELDS = [
    "amount_paid",
    "amount_residual",
    "amount_deduction",
    "amount_net",
    "amount_deducted",
    "amount_deduction_pending",
    "amount_payment",
    "amount_other_credit",
    "amount_outstanding",
]

HEADER_FIELDS = ["amount_total"] + TERM_FIELDS + ["payment_status"]


def _recompute(records, field_names):
    """Rebuild stored computed fields on the given records.

    :param records: recordset to recompute
    :param field_names: names of the stored computed fields
    :return: None
    """
    for name in field_names:
        records.env.add_to_compute(records._fields[name], records)
    records.flush(field_names)


@openupgrade.migrate()
def migrate(env, version):
    """Recompute the billing fields of terms and admissions.

    Terms are rebuilt first because the admission sums them.

    :param env: the migration environment
    :param version: the version being migrated from (unused)
    :return: None
    """
    terms = env["school_admission_payment_term"].search([])
    _recompute(terms, TERM_FIELDS)
    _logger.info(
        "Recomputed billing fields on %s school_admission_payment_term " "record(s).",
        len(terms),
    )
    admissions = env["school_admission"].search([])
    _recompute(admissions, HEADER_FIELDS)
    _logger.info(
        "Recomputed billing fields on %s school_admission record(s).",
        len(admissions),
    )
