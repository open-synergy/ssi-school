// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_school_health_examination_batch.school_health_examination_batch_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        function assertion() {
            // Assertion only.
        }

        // Flow 1 -- Open the Student Health Examination Batches menu. Level-3 grouping menus are dropdown
        // headers without data-menu-xmlid, so they have no step.
        function openList() {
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
                    content: "Open the Student Health Examination Batches menu",
                    trigger:
                        '.o_menu_sections [data-menu-xmlid="ssi_school_health_examination_batch.school_health_examination_batch_menu"]',
                },
                {
                    content: "Student Health Examination Batches list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Student Health Examination Batches)",
                    extra_trigger: ".o_list_view",
                    run: assertion,
                },
            ];
        }

        function openRow(marker) {
            return [
                {
                    content: "Open the record",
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

        function statusButton(name, label) {
            return [
                {
                    content: "Click the " + label + " button",
                    trigger: ".o_statusbar_buttons button[name='" + name + "']",
                    extra_trigger: ".o_form_view",
                },
            ];
        }

        function confirmDialog() {
            return [
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
            ];
        }

        function statusIs(value, label) {
            return [
                {
                    content: "Status is " + label,
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='" +
                        value +
                        "'].btn-primary",
                    run: assertion,
                },
            ];
        }

        function register(name, steps) {
            tour.register(name, {test: true, url: "/web"}, steps);
        }

        // IK: docs/school_health_examination_batch/01-create.md
        register(
            "ssi_school_health_examination_batch_school_health_examination_batch_create",
            [].concat(
                // Flow 1 -- Open the Student Health Examination Batches menu.
                openList(),
                [
                    {
                        content: "Click New",
                        trigger: ".o_list_button_add",
                        extra_trigger: ".o_list_view",
                    },
                    {
                        content: "Form is open in edit mode",
                        trigger: ".o_form_view.o_form_editable",
                        run: assertion,
                    },
                    {
                        content: "Fill the homeroom_id field",
                        trigger: ".o_field_many2one[name='homeroom_id'] input",
                        run: "text TOURHEB-CR",
                    },
                    {
                        content: "Pick TOURHEB-CR from the dropdown",
                        trigger:
                            ".ui-autocomplete .ui-menu-item a:contains(TOURHEB-CR)",
                    },
                    {
                        content: "Wait for the homeroom fields to settle",
                        trigger:
                            ".o_field_widget[name='academic_term_id']:contains(TOUR HEB Term CR)",
                        run: assertion,
                    },
                    {
                        content: "Save the record",
                        trigger: ".o_form_button_save",
                    },
                    {
                        content: "Record is saved",
                        trigger: ".o_form_view.o_form_readonly",
                        run: assertion,
                    },
                    {
                        content: "Status is Draft",
                        trigger:
                            ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                        run: assertion,
                    },
                ]
            )
        );

        // IK: docs/school_health_examination_batch/02-edit.md
        register(
            "ssi_school_health_examination_batch_school_health_examination_batch_edit",
            [].concat(
                // Flow 1 -- Open the Student Health Examination Batches menu.
                openList(),
                [],
                openRow("TOURHEB-ED"),
                [
                    {
                        content: "Click the Edit button",
                        trigger: ".o_form_button_edit",
                    },
                    {
                        content: "Form is now editable",
                        trigger: ".o_form_view.o_form_editable",
                        run: assertion,
                    },
                    {
                        content: "Click the Generate Examinations button",
                        trigger:
                            ".o_form_view button[name='action_generate_examinations']:enabled",
                    },
                    {
                        content: "The examination of the first student is listed",
                        trigger:
                            ".o_field_widget[name='examination_ids'] .o_data_row:contains(TOUR HEB Edit Student 1)",
                        run: assertion,
                    },
                    {
                        content: "Open the examination of the first student",
                        trigger:
                            ".o_field_widget[name='examination_ids'] .o_data_row:contains(TOUR HEB Edit Student 1) .o_data_cell:first",
                    },
                    {
                        content: "Click the Load Aspects button",
                        trigger:
                            ".o_form_view button[name='action_load_aspects']:enabled",
                    },
                    {
                        content: "Click the Number cell of the Height score",
                        trigger: ".o_data_row:contains(Height) .o_data_cell:eq(2)",
                    },
                    {
                        content: "Type the height",
                        trigger:
                            ".o_selected_row .o_field_widget[name='value_numeric']",
                        run: "text 150",
                    },
                    {
                        content: "Open the Note tab",
                        trigger: ".o_notebook .nav-link:contains(Note)",
                    },
                    {
                        content: "Type the note",
                        trigger: ".o_field_widget[name='note']",
                        run: "text TOUR HEB Edited Note",
                    },
                    {
                        content: "Save the examination of the student",
                        trigger: ".modal-footer .btn-primary:first",
                    },
                    {
                        content: "Save the record",
                        trigger: ".o_form_button_save",
                    },
                    {
                        content: "Record is saved",
                        trigger: ".o_form_view.o_form_readonly",
                        run: assertion,
                    },
                ]
            )
        );

        // IK: docs/school_health_examination_batch/03-delete.md
        register(
            "ssi_school_health_examination_batch_school_health_examination_batch_delete",
            [].concat(
                // Flow 1 -- Open the Student Health Examination Batches menu.
                openList(),
                [
                    {
                        content: "Check the record's selector checkbox",
                        trigger:
                            ".o_data_row:contains(TOURHEB-DL) .o_list_record_selector input",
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
                        content: "Confirm deletion",
                        trigger: ".modal-footer button.btn-primary",
                        in_modal: true,
                    },
                    {
                        content: "Record no longer in the list",
                        trigger:
                            ".o_list_view:not(:has(.o_data_row:contains(TOURHEB-DL)))",
                        run: assertion,
                    },
                ]
            )
        );

        // IK: docs/school_health_examination_batch/04-confirm.md
        register(
            "ssi_school_health_examination_batch_school_health_examination_batch_confirm",
            [].concat(
                // Flow 1 -- Open the Student Health Examination Batches menu.
                openList(),
                openRow("TOURHEB-CO"),
                statusButton("action_confirm", "Confirm"),
                confirmDialog(),
                statusIs("confirm", "Waiting for Approval")
            )
        );

        // IK: docs/school_health_examination_batch/05-approve.md
        register(
            "ssi_school_health_examination_batch_school_health_examination_batch_approve",
            [].concat(
                // Flow 1 -- Open the Student Health Examination Batches menu.
                openList(),
                openRow("TOURHEB-AP"),
                statusButton("action_approve_approval", "Approve"),
                confirmDialog(),
                statusIs("done", "Done")
            )
        );

        // IK: docs/school_health_examination_batch/06-reject.md
        register(
            "ssi_school_health_examination_batch_school_health_examination_batch_reject",
            [].concat(
                // Flow 1 -- Open the Student Health Examination Batches menu.
                openList(),
                openRow("TOURHEB-RJ"),
                statusButton("action_reject_approval", "Reject"),
                confirmDialog(),
                statusIs("reject", "Rejected")
            )
        );

        // IK: docs/school_health_examination_batch/12-restart.md
        register(
            "ssi_school_health_examination_batch_school_health_examination_batch_restart",
            [].concat(
                // Flow 1 -- Open the Student Health Examination Batches menu.
                openList(),
                openRow("TOURHEB-RS"),
                statusButton("action_restart", "Restart"),
                confirmDialog(),
                statusIs("draft", "Draft")
            )
        );

        // IK: docs/school_health_examination_batch/14-restart-approval.md
        register(
            "ssi_school_health_examination_batch_school_health_examination_batch_restart_approval",
            [].concat(
                // Flow 1 -- Open the Student Health Examination Batches menu.
                openList(),
                openRow("TOURHEB-RA"),
                statusButton(
                    "action_reload_approval_template",
                    "Restart Approval Process"
                ),
                confirmDialog(),
                statusIs("confirm", "still Waiting for Approval")
            )
        );

        // IK: docs/school_health_examination_batch/10-cancel.md
        register(
            "ssi_school_health_examination_batch_school_health_examination_batch_cancel",
            [].concat(
                // Flow 1 -- Open the Student Health Examination Batches menu.
                openList(),
                openRow("TOURHEB-CN"),
                [
                    {
                        content: "Click the Cancel button",
                        trigger:
                            ".o_statusbar_buttons button:enabled:contains('Cancel')",
                        extra_trigger: ".o_form_view",
                    },
                    {
                        content: "Wizard is open",
                        trigger: ".o_form_view",
                        run: assertion,
                    },
                    {
                        content: "Select the cancellation reason",
                        trigger:
                            ".o_field_widget[name='cancel_reason_id'] .o_radio_item:contains(TOUR HEB Cancel Reason) input",
                        run: "click",
                    },
                    {
                        content: "Confirm the wizard",
                        trigger: ".modal-footer button[name='action_confirm']",
                    },
                    {
                        content: "Confirm the Are you sure? dialog",
                        trigger: ".modal-footer button.btn-primary",
                        in_modal: true,
                    },
                ],
                statusIs("cancel", "Cancelled")
            )
        );

        // IK: docs/school_health_examination_batch/13-reset-number.md
        register(
            "ssi_school_health_examination_batch_school_health_examination_batch_reset_number",
            [].concat(
                // Flow 1 -- Open the Student Health Examination Batches menu.
                openList(),
                openRow("TOURHEB-RN"),
                statusButton("action_reset_document_number", "Reset Document Number"),
                confirmDialog(),
                [
                    {
                        content: "Document number is reset (display name shows *)",
                        trigger:
                            ".oe_title .o_field_widget[name='display_name']:contains(*)",
                        run: assertion,
                    },
                ]
            )
        );

        // IK: docs/school_health_examination_batch/15-print.md
        register(
            "ssi_school_health_examination_batch_school_health_examination_batch_print",
            [].concat(
                // Flow 1 -- Open the Student Health Examination Batches menu.
                openList(),
                openRow("TOURHEB-PR"),
                [
                    {
                        content: "Click the Print button",
                        trigger:
                            ".o_statusbar_buttons button:enabled:contains('Print')",
                        extra_trigger: ".o_form_view",
                    },
                    {
                        content: "The Select Report To Print wizard is displayed",
                        trigger: ".modal-title:contains('Select Report To Print')",
                        run: assertion,
                    },
                    {
                        content: "Close the wizard",
                        trigger: ".modal-footer button[special='cancel']",
                        in_modal: true,
                    },
                    {
                        content: "Wizard is closed and the form is displayed again",
                        trigger: ".o_form_view",
                        extra_trigger: "body:not(:has(.modal))",
                        run: assertion,
                    },
                ]
            )
        );

        // IK: docs/school_health_examination_batch/16-reload-template-policy.md
        register(
            "ssi_school_health_examination_batch_school_health_examination_batch_reload_template_policy",
            [].concat(
                // Flow 1 -- Open the Student Health Examination Batches menu.
                openList(),
                openRow("TOURHEB-RT"),
                [
                    {
                        content: "Open the Policies tab",
                        trigger: ".o_notebook .nav-link:contains(Policies)",
                    },
                    {
                        content: "Click the Reload Template Policy button",
                        trigger:
                            ".o_form_view button[name='action_reload_policy_template']:enabled",
                    },
                    {
                        content: "Form is intact after the reload",
                        trigger: "body:not(.o_ui_blocked)",
                        extra_trigger:
                            ".o_form_view button[name='action_reload_policy_template']:enabled",
                        run: assertion,
                    },
                ]
            )
        );

        // IK: docs/school_health_examination_batch/17-generate-examinations.md
        register(
            "ssi_school_health_examination_batch_school_health_examination_batch_generate_examinations",
            [].concat(
                // Flow 1 -- Open the Student Health Examination Batches menu.
                openList(),
                openRow("TOURHEB-GN"),
                [
                    {
                        content: "Click the Generate Examinations button",
                        trigger:
                            ".o_form_view button[name='action_generate_examinations']:enabled",
                        extra_trigger: ".o_form_view",
                    },
                    {
                        content: "The examination of the first student is listed",
                        trigger:
                            ".o_field_widget[name='examination_ids'] .o_data_row:contains(TOUR HEB Generate Student 1)",
                        run: assertion,
                    },
                    {
                        content: "The examination of the second student is listed",
                        trigger:
                            ".o_field_widget[name='examination_ids'] .o_data_row:contains(TOUR HEB Generate Student 2)",
                        run: assertion,
                    },
                ]
            )
        );
    }
);
