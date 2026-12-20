# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

{
    "name": "School Health Examination Batch",
    "version": "14.0.1.0.2",
    "website": "https://simetri-sinergi.id",
    "author": "OpenSynergy Indonesia, PT. Simetri Sinergi Indonesia",
    "license": "AGPL-3",
    "installable": True,
    "application": False,
    "auto_install": False,
    "depends": [
        "ssi_school_health_examination",
        "web_tour",
    ],
    "data": [
        "security/ir_module_category/school_health_examination_batch.xml",
        "security/res_group/school_health_examination_batch.xml",
        "security/ir_model_access/school_health_examination_batch.xml",
        "security/ir_rule/school_health_examination_batch.xml",
        "security/ir_rule/school_homeroom.xml",
        "ir_sequence/school_health_examination_batch.xml",
        "sequence_template/school_health_examination_batch.xml",
        "approval_template/school_health_examination_batch.xml",
        "policy_template/school_health_examination_batch.xml",
        "views/school_health_examination_batch.xml",
        "views/school_health_examination.xml",
        "views/assets.xml",
    ],
    "demo": [],
    "contributors": [
        "Andhitia Rama <andhitia.r@gmail.com>",
    ],
}
