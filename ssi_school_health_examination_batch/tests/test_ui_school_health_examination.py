# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import HttpSavepointCase, tagged

from .test_ui_school_health_examination_batch import UiBatchFixtureMixin


@tagged("post_install", "-at_install")
class TestUiSchoolHealthExamination(UiBatchFixtureMixin, HttpSavepointCase):
    """Tour tests for the delta work instructions of an examination.

    Every examination below belongs to a batch, so each tour proves that
    the button of the original work instruction is not shown on it.
    """

    @classmethod
    def setUpClass(cls):
        """Create every Pre-Condition fixture required by the tours.

        Each tour gets its own batch, whose single student is named
        ``TOUR HEB DX <label> Student 1``.
        """
        super().setUpClass()
        cls._setup_common()

        # 04-confirm.md, 13-reset-number.md -- Draft batch.
        for suffix, label in (
            ("XCO", "Confirm"),
            ("XRN", "Reset Number"),
        ):
            cls._build_batch(
                suffix, ["TOUR HEB DX %s Student 1" % label], generate=True
            )

        # 03-delete.md, 05-approve.md, 06-reject.md,
        # 14-restart-approval.md -- the batch is waiting for approval,
        # so the deletion of an examination is refused.
        for suffix, label in (
            ("XDL", "Delete"),
            ("XAP", "Approve"),
            ("XRJ", "Reject"),
            ("XRA", "Restart Approval"),
        ):
            batch = cls._build_batch(
                suffix, ["TOUR HEB DX %s Student 1" % label], valued=True
            )
            batch.with_user(cls.admin).action_confirm()

        # 12-restart.md -- the batch, and so its examination, is cancelled.
        batch = cls._build_batch("XRS", ["TOUR HEB DX Restart Student 1"], valued=True)
        batch.with_user(cls.admin).action_confirm()
        batch.invalidate_cache()
        batch.with_user(cls.admin).action_cancel(cls.cancel_reason)

    def test_delete(self):
        """Run the delete tour; the deletion is refused.

        IK: docs/school_health_examination/03-delete.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_school_health_examination_delete",
            login="admin",
        )

    def test_confirm(self):
        """Run the confirm tour; the button is not shown.

        IK: docs/school_health_examination/04-confirm.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_school_health_examination_confirm",
            login="admin",
        )

    def test_approve(self):
        """Run the approve tour; the button is not shown.

        IK: docs/school_health_examination/05-approve.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_school_health_examination_approve",
            login="admin",
        )

    def test_reject(self):
        """Run the reject tour; the button is not shown.

        IK: docs/school_health_examination/06-reject.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_school_health_examination_reject",
            login="admin",
        )

    def test_restart(self):
        """Run the restart tour; the button is not shown.

        IK: docs/school_health_examination/12-restart.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_school_health_examination_restart",
            login="admin",
        )

    def test_reset_number(self):
        """Run the reset document number tour; the button is not shown.

        IK: docs/school_health_examination/13-reset-number.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_"
            "school_health_examination_reset_number",
            login="admin",
        )

    def test_restart_approval(self):
        """Run the restart approval tour; the button is not shown.

        IK: docs/school_health_examination/14-restart-approval.md
        """
        self.start_tour(
            "/web",
            "ssi_school_health_examination_batch_"
            "school_health_examination_restart_approval",
            login="admin",
        )
