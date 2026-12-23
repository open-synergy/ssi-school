# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

{
    "name": "School Health Examination",
    "version": "14.0.1.0.3",
    "website": "https://simetri-sinergi.id",
    "author": "OpenSynergy Indonesia, PT. Simetri Sinergi Indonesia",
    "license": "AGPL-3",
    "installable": True,
    "application": False,
    "auto_install": False,
    "depends": [
        "ssi_school_health",
        "ssi_partner_health",
        "ssi_master_data_mixin",
        "ssi_transaction_confirm_mixin",
        "ssi_transaction_done_mixin",
        "ssi_transaction_cancel_mixin",
        "web_tour",
    ],
    "data": [
        "security/ir_module_category/school_health_examination.xml",
        "security/res_group/school_health_aspect.xml",
        "security/res_group/school_health_examination.xml",
        "security/ir_model_access/school_health_aspect.xml",
        "security/ir_model_access/school_health_aspect_value.xml",
        "security/ir_model_access/school_health_examination.xml",
        "security/ir_model_access/school_health_examination_score.xml",
        "security/ir_rule/school_health_examination.xml",
        "security/ir_rule/school_health_examination_score.xml",
        "ir_sequence/school_health_examination.xml",
        "sequence_template/school_health_examination.xml",
        "approval_template/school_health_examination.xml",
        "policy_template/school_health_examination.xml",
        "data/school_health_aspect_data.xml",
        "menu.xml",
        "views/school_health_aspect.xml",
        "views/school_health_examination.xml",
        "views/school_student.xml",
        "views/res_partner.xml",
        "views/assets.xml",
    ],
    "demo": [],
    "contributors": [
        "Andhitia Rama <andhitia.r@gmail.com>",
    ],
}
