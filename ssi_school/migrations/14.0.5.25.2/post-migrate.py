# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.5.25.1 -> 14.0.5.25.2
#
# Changes: ``school_student.next_grade_id`` now ignores cancelled
#          enrollments. Students that have a cancelled enrollment may
#          hold a stale empty value, so the field is recomputed here.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)


@openupgrade.migrate()
def migrate(env, version):
    """Recompute ``next_grade_id`` for students with a cancelled enrollment.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; recomputes and flushes the stored field
    """
    students = (
        env["school_student"]
        .with_context(active_test=False)
        .search([("enrollment_ids.state", "=", "cancel")])
    )
    env.add_to_compute(students._fields["next_grade_id"], students)
    students.flush(["next_grade_id"])
    _logger.info("Recomputed next_grade_id for %s student(s).", len(students))
