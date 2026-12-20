// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_health_examination.school_health_examination_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // Flow 1 -- Open the School > Student Activities > Student Health Examinations menu. Level-3 grouping menus are dropdown
    // headers without data-menu-xmlid, so they have no step.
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
                run: function () {
                    // Assertion only.
                },
            },
        ];
    }

    // IK: docs/school_health_examination/01-create.md
    tour.register(
        "ssi_school_health_examination_school_health_examination_create",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Student Health Examinations menu.
            openExaminationList(),
            [
                {
                    content: "Click New",
                    trigger: ".o_list_button_add",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open in edit mode",
                    trigger: ".o_form_view.o_form_editable",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Fill the student_id field",
                    trigger: ".o_field_many2one[name='student_id'] input",
                    run: "text TOUR HE Create Student",
                },
                {
                    content: "Pick TOUR HE Create Student from the dropdown",
                    trigger:
                        ".ui-autocomplete .ui-menu-item a:contains(TOUR HE Create Student)",
                },
                {
                    content: "Wait for the Enrollment auto-fill chain to settle",
                    trigger:
                        ".o_field_widget[name='academic_term_id']:contains(TOUR HE Term Create)",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },
                {
                    content: "Record is saved",
                    trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Status is Draft",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_examination/02-edit.md
    tour.register(
        "ssi_school_health_examination_school_health_examination_edit",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Student Health Examinations menu.
            openExaminationList(),
            [
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR HE Edit Student) .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Click the Edit button",
                    trigger: ".o_form_button_edit",
                },
                {
                    content: "Form is now editable",
                    trigger: ".o_form_view.o_form_editable",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Open the Note tab",
                    trigger: ".o_notebook .nav-link",
                    run: function () {
                        var $tab = $(".o_notebook .nav-link").filter(function () {
                            return $(this).text().trim() === "Note";
                        });
                        $tab[0].click();
                    },
                },
                {
                    content: "Change the Note",
                    trigger: ".o_field_widget[name='note']",
                    run: "text TOUR HE Edited Note",
                },
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },
                {
                    content: "Record is saved",
                    trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_examination/03-delete.md
    tour.register(
        "ssi_school_health_examination_school_health_examination_delete",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Student Health Examinations menu.
            openExaminationList(),
            [
                {
                    content: "Check the record's selector checkbox",
                    trigger:
                        ".o_data_row:contains(TOUR HE Delete Student) .o_list_record_selector input",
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
                        ".o_list_view:not(:has(.o_data_row:contains(TOUR HE Delete Student)))",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_examination/04-confirm.md
    tour.register(
        "ssi_school_health_examination_school_health_examination_confirm",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Student Health Examinations menu.
            openExaminationList(),
            [
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR HE Confirm Student) .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Click the Confirm button",
                    trigger: ".o_statusbar_buttons button[name='action_confirm']",
                    extra_trigger: ".o_form_view",
                },
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                {
                    content: "Status is Waiting for Approval",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='confirm'].btn-primary",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_examination/05-approve.md
    tour.register(
        "ssi_school_health_examination_school_health_examination_approve",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Student Health Examinations menu.
            openExaminationList(),
            [
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR HE Approve Student) .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Click the Approve button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_approve_approval']",
                    extra_trigger: ".o_form_view",
                },
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                {
                    content: "Status is Done",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='done'].btn-primary",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_examination/06-reject.md
    tour.register(
        "ssi_school_health_examination_school_health_examination_reject",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Student Health Examinations menu.
            openExaminationList(),
            [
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR HE Reject Student) .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Click the Reject button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_reject_approval']",
                    extra_trigger: ".o_form_view",
                },
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                {
                    content: "Status is Rejected",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='reject'].btn-primary",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_examination/10-cancel.md
    tour.register(
        "ssi_school_health_examination_school_health_examination_cancel",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Student Health Examinations menu.
            openExaminationList(),
            [
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR HE Cancel Student) .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Click the Cancel button",
                    trigger: ".o_statusbar_buttons button:enabled:contains('Cancel')",
                    extra_trigger: ".o_form_view",
                },
                {
                    content: "Wizard is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Select the cancellation reason",
                    trigger:
                        ".o_field_widget[name='cancel_reason_id'] .o_radio_item:contains(TOUR HE Cancel Reason) input",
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
                {
                    content: "Status is Cancelled",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='cancel'].btn-primary",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_examination/12-restart.md
    tour.register(
        "ssi_school_health_examination_school_health_examination_restart",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Student Health Examinations menu.
            openExaminationList(),
            [
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR HE Restart Student) .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Click the Restart button",
                    trigger: ".o_statusbar_buttons button[name='action_restart']",
                    extra_trigger: ".o_form_view",
                },
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                {
                    content: "Status is Draft",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='draft'].btn-primary",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_examination/13-reset-number.md
    tour.register(
        "ssi_school_health_examination_school_health_examination_reset_number",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Student Health Examinations menu.
            openExaminationList(),
            [
                // Flow 2 -- Open the record whose document number will be
                // reset.
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR HE Reset Number Student) .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },
                // Flow 3 -- Click the Reset Document Number button.
                {
                    content: "Click the Reset Document Number button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_reset_document_number']",
                    extra_trigger: ".o_form_view",
                },
                // Flow 4 -- Click OK on the confirmation dialog.
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                // Post-Condition -- after the reset the form re-renders
                // read-only; name_get() renders "/" as "*<id>", which is the
                // observable marker that the number was reset.
                {
                    content: "Document number is reset (display name shows *)",
                    trigger:
                        ".oe_title .o_field_widget[name='display_name']:contains(*)",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_examination/14-restart-approval.md
    tour.register(
        "ssi_school_health_examination_school_health_examination_restart_approval",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Student Health Examinations menu.
            openExaminationList(),
            [
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR HE Restart Approval Student) .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Click the Restart Approval Process button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_reload_approval_template']",
                    extra_trigger: ".o_form_view",
                },
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                {
                    content: "Status is still Waiting for Approval",
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='confirm'].btn-primary",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_examination/15-print.md
    tour.register(
        "ssi_school_health_examination_school_health_examination_print",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Student Health Examinations menu.
            openExaminationList(),
            [
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR HE Print Student) .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Click the Print button",
                    trigger: ".o_statusbar_buttons button:enabled:contains('Print')",
                    extra_trigger: ".o_form_view",
                },
                {
                    content: "The Select Report To Print wizard is displayed",
                    trigger: ".modal-title:contains('Select Report To Print')",
                    run: function () {
                        // Assertion only.
                    },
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
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_examination/16-reload-template-policy.md
    tour.register(
        "ssi_school_health_examination_school_health_examination_reload_template_policy",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Student Health Examinations menu.
            openExaminationList(),
            [
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR HE Reload Policy Student) .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },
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
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_examination/17-load-aspects.md
    tour.register(
        "ssi_school_health_examination_school_health_examination_load_aspects",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Student Health Examinations menu.
            openExaminationList(),
            [
                {
                    content: "Open the record",
                    trigger:
                        ".o_data_row:contains(TOUR HE Load Aspects Student) .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Click the Load Aspects button",
                    trigger: ".o_form_view button[name='action_load_aspects']:enabled",
                    extra_trigger: ".o_form_view",
                },
                {
                    content: "The Teeth score is listed",
                    trigger:
                        ".o_field_widget[name='score_ids'] .o_data_row:contains(Teeth)",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "The Height score is listed",
                    trigger:
                        ".o_field_widget[name='score_ids'] .o_data_row:contains(Height)",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );
});
