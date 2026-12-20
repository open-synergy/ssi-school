// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_school_health_examination_batch.school_health_examination_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        function assertion() {
            // Assertion only.
        }

        // Flow 1 -- Open the School > Student Activities > Student Health
        // Examinations menu. Level-3 grouping menus are dropdown headers without
        // data-menu-xmlid, so they have no step.
        function openExaminationList() {
            return [
                tour.stepUtils.showAppsMenuItem(),
                {
                    content: "Open the School app",
                    trigger: '.o_app[data-menu-xmlid="ssi_school.menu_school_root"]',
                },
                {
                    content: "Open the Student Activities menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_school.menu_school_student_activity"]',
                },
                {
                    content: "Open the Student Health Examinations menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_school_health_examination.school_health_examination_menu"]',
                },
                {
                    content: "Student Health Examinations list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Student Health Examinations)",
                    extra_trigger: ".o_list_view",
                    run: assertion,
                },
            ];
        }

        function openExamination(marker) {
            return [
                {
                    content: "Open the examination of the batch",
                    trigger: ".o_data_row:contains(" + marker + ") .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: assertion,
                },
            ];
        }

        function buttonAbsent(name, label) {
            return [
                {
                    content: "The " + label + " button is not shown on the examination",
                    trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        var found = $(
                            ".o_form_view button[name='" +
                                name +
                                "']:not(.o_invisible_modifier)"
                        ).length;
                        if (found) {
                            console.error(
                                label + " button is shown on a batch examination"
                            );
                        }
                    },
                },
            ];
        }

        // IK: docs/school_health_examination/04-confirm.md
        tour.register(
            "ssi_school_health_examination_batch_school_health_examination_confirm",
            {
                test: true,
                url: "/web",
            },
            [].concat(
                // Flow 1 -- Open the Student Health Examinations menu.
                openExaminationList(),
                openExamination("TOUR HEB DX Confirm Student 1"),
                buttonAbsent("action_confirm", "Confirm")
            )
        );

        // IK: docs/school_health_examination/05-approve.md
        tour.register(
            "ssi_school_health_examination_batch_school_health_examination_approve",
            {
                test: true,
                url: "/web",
            },
            [].concat(
                // Flow 1 -- Open the Student Health Examinations menu.
                openExaminationList(),
                openExamination("TOUR HEB DX Approve Student 1"),
                buttonAbsent("action_approve_approval", "Approve")
            )
        );

        // IK: docs/school_health_examination/06-reject.md
        tour.register(
            "ssi_school_health_examination_batch_school_health_examination_reject",
            {
                test: true,
                url: "/web",
            },
            [].concat(
                // Flow 1 -- Open the Student Health Examinations menu.
                openExaminationList(),
                openExamination("TOUR HEB DX Reject Student 1"),
                buttonAbsent("action_reject_approval", "Reject")
            )
        );

        // IK: docs/school_health_examination/12-restart.md
        tour.register(
            "ssi_school_health_examination_batch_school_health_examination_restart",
            {
                test: true,
                url: "/web",
            },
            [].concat(
                // Flow 1 -- Open the Student Health Examinations menu.
                openExaminationList(),
                openExamination("TOUR HEB DX Restart Student 1"),
                buttonAbsent("action_restart", "Restart")
            )
        );

        // IK: docs/school_health_examination/13-reset-number.md
        tour.register(
            "ssi_school_health_examination_batch_school_health_examination_reset_number",
            {
                test: true,
                url: "/web",
            },
            [].concat(
                // Flow 1 -- Open the Student Health Examinations menu.
                openExaminationList(),
                openExamination("TOUR HEB DX Reset Number Student 1"),
                buttonAbsent("action_reset_document_number", "Reset Document Number")
            )
        );

        // IK: docs/school_health_examination/14-restart-approval.md
        tour.register(
            "ssi_school_health_examination_batch_school_health_examination_restart_approval",
            {
                test: true,
                url: "/web",
            },
            [].concat(
                // Flow 1 -- Open the Student Health Examinations menu.
                openExaminationList(),
                openExamination("TOUR HEB DX Restart Approval Student 1"),
                buttonAbsent(
                    "action_reload_approval_template",
                    "Restart Approval Process"
                )
            )
        );

        // IK: docs/school_health_examination/03-delete.md
        tour.register(
            "ssi_school_health_examination_batch_school_health_examination_delete",
            {
                test: true,
                url: "/web",
            },
            [].concat(
                // Flow 1 -- Open the Student Health Examinations menu.
                openExaminationList(),
                [
                    {
                        content: "Check the examination's selector checkbox",
                        trigger:
                            ".o_data_row:contains(TOUR HEB DX Delete Student 1) .o_list_record_selector input",
                        extra_trigger: ".o_list_view",
                    },
                    {
                        content: "Open the Action menu",
                        trigger: ".o_cp_action_menus button:contains(Action)",
                    },
                    {
                        content: "Click Delete",
                        trigger: ".o_cp_action_menus .o_menu_item a",
                        run: function () {
                            var $item = $(".o_cp_action_menus .o_menu_item a").filter(
                                function () {
                                    return $(this).text().trim() === "Delete";
                                }
                            );
                            $item[0].click();
                        },
                    },
                    {
                        content: "Confirm the deletion dialog",
                        trigger: ".modal-footer button.btn-primary",
                        in_modal: true,
                    },
                    {
                        content: "The deletion is refused with an error dialog",
                        trigger: ".modal-body:contains(can only be deleted)",
                        run: assertion,
                    },
                ]
            )
        );
    }
);
