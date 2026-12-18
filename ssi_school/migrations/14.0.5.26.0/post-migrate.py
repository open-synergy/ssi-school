# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.5.25.2 -> 14.0.5.26.0
#
# Changes: ``school_homeroom`` now keeps a teacher history
#          (``school_homeroom_teacher_history``). Homerooms that are
#          already open and have a teacher get their first history row,
#          starting on the first day of their academic term, so that old
#          data is consistent with the Homeroom Teacher Change document.

from openupgradelib import openupgrade


@openupgrade.migrate()
def migrate(env, version):
    """Create the first teacher history row of open Homerooms.

    Only Homerooms in state ``open`` that have a teacher and no history
    row yet are filled; Homerooms in state ``done`` or ``cancel`` are
    left alone.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; rows are inserted with SQL
    """
    openupgrade.logged_query(
        env.cr,
        """
        INSERT INTO school_homeroom_teacher_history (
            homeroom_id, teacher_id, date_start,
            create_uid, create_date, write_uid, write_date
        )
        SELECT
            h.id, h.teacher_id, t.date_start,
            1, NOW() AT TIME ZONE 'UTC', 1, NOW() AT TIME ZONE 'UTC'
        FROM school_homeroom h
        JOIN school_academic_term t ON t.id = h.academic_term_id
        WHERE h.state = 'open'
            AND h.teacher_id IS NOT NULL
            AND NOT EXISTS (
                SELECT 1
                FROM school_homeroom_teacher_history x
                WHERE x.homeroom_id = h.id
            )
        """,
    )
