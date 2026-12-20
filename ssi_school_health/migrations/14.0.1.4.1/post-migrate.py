# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.4.0 -> 14.0.1.4.1
#
# Changes: the stored copies of ``height``, ``weight`` and
#          ``head_circumference`` on ``school_student`` may hold values
#          that were computed wrongly on the contact before the fix in
#          ``ssi_partner_health`` 14.0.1.3.2. Updating a module does not
#          recompute stored related fields whose columns already exist,
#          so the copies are synchronised with the contact here.
#
# Prerequisite: ``ssi_partner_health`` with the fix (14.0.1.3.2 or
#          later) must be installed before, or together with, this
#          update. Otherwise the values copied here are the old ones.

from openupgradelib import openupgrade

PARTNER_FIELDS = ["height", "weight", "head_circumference"]


@openupgrade.migrate()
def migrate(env, version):
    """Copy height, weight and head circumference from the contact.

    Pending contact values are flushed first, so results produced by the
    ``ssi_partner_health`` migration in the same update are in the
    table. Only students with at least one differing value are
    written, every student is covered (archived ones too), and
    ``write_date`` is left untouched. Running it again changes nothing.

    Prerequisite: ``ssi_partner_health`` 14.0.1.3.2 or later must be
    installed before, or together with, this update. Otherwise the
    values copied here are the old ones.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; rows are updated with SQL
    """
    env["res.partner"].flush(PARTNER_FIELDS)
    openupgrade.logged_query(
        env.cr,
        """
        UPDATE school_student s
        SET height = p.height,
            weight = p.weight,
            head_circumference = p.head_circumference
        FROM res_partner p
        WHERE p.id = s.contact_id
            AND (
                s.height IS DISTINCT FROM p.height
                OR s.weight IS DISTINCT FROM p.weight
                OR s.head_circumference IS DISTINCT FROM p.head_circumference
            )
        """,
    )
    env["school_student"].invalidate_cache(PARTNER_FIELDS)
