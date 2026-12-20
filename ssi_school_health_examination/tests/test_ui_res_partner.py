# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiResPartnerHealthExamination(HttpSavepointCase):
    """Tour test for the read-only measurement lists of ``res.partner``."""

    def test_create(self):
        """Run the delta tour for the Contacts create form.

        IK: docs/res_partner/01-create.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_res_partner_create",
            login="admin",
        )
