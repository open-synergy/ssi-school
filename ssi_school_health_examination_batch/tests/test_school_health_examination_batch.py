# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestSchoolHealthExaminationBatchWorkflow(YamlTransactionCase):
    """Cover the workflow of ``school_health_examination_batch``.

    Scenarios cover the generation of the examinations, one scenario
    per row of the transition matrix (confirm, approve, reject, cancel,
    restart), the two level approval, the cancel of a done batch, and
    the ban on finishing a batch or an examination directly.
    """

    def test_school_health_examination_batch(self):
        """Run the batch workflow scenarios."""
        self.run_yaml_scenario("test_data_school_health_examination_batch.yaml")


@tagged("post_install", "-at_install")
class TestSchoolHealthExaminationBatchStudent(YamlTransactionCase):
    """Cover the students of a batch and the examinations alone.

    Scenarios cover a student cancelled alone, a restart that does not
    revive it, an examination without batch, the confirm checks, and
    the homeroom, date, and deletion rules.
    """

    def test_school_health_examination_batch_student(self):
        """Run the student level scenarios."""
        self.run_yaml_scenario("test_data_school_health_examination_batch_student.yaml")


@tagged("post_install", "-at_install")
class TestSchoolHealthExaminationBatchAccess(YamlTransactionCase):
    """Cover the lock and the access rights around the batch.

    Scenarios cover the direct actions refused on an examination of a
    batch, the batch user without master rights, and the homeroom
    teacher that reads the examinations but not the batch.
    """

    def test_school_health_examination_batch_access(self):
        """Run the lock and access scenarios."""
        self.run_yaml_scenario("test_data_school_health_examination_batch_access.yaml")
