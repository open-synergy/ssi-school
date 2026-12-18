// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school.school_homeroom_teacher_change_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // Flow 1 of every school_homeroom_teacher_change IK: "Open the School >
    // Student Activities > Homeroom Teacher Changes menu." "Student
    // Activities" is a level-2 menuitem rendered as a dropdown toggle in the
    // app navbar, so it is its own step.
    function openChangeList() {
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
                content: "Open the Homeroom Teacher Changes menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school.school_homeroom_teacher_change_menu"]',
            },
            {
                // Gate: wait for the TARGET action, not just any list.
                content: "Homeroom Teacher Changes list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(Homeroom Teacher Changes)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only; do not trigger the default click action.
                },
            },
        ];
    }

    // Selects an option from a many2one autocomplete dropdown.
    function pickMany2one(fieldName, label) {
        return [
            {
                content: "Select the " + fieldName + " field value",
                trigger: ".o_field_many2one[name='" + fieldName + "'] input",
                run: "text " + label,
            },
            {
                content: "Pick " + label + " from the dropdown",
                trigger: ".ui-autocomplete .ui-menu-item a:contains(" + label + ")",
            },
        ];
    }

    // Opens the record identified by the unique Homeroom number shown on the
    // list row.
    function openRecordByHomeroom(homeroomName) {
        return [
            {
                content: "Open the record",
                trigger:
                    ".o_data_row:contains(" + homeroomName + ") .o_data_cell:first",
                extra_trigger: ".o_list_view",
            },
            {
                content: "Form is open",
                trigger: ".o_form_view",
                run: function () {
                    // Assertion only.
                },
            },
        ];
    }

    // IK: docs/school_homeroom_teacher_change/01-create.md
    tour.register(
        "ssi_school_school_homeroom_teacher_change_create",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Homeroom Teacher Changes menu.
            openChangeList(),
            [
                // Flow 2 -- Click the New button. (14.0: "Create")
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
            ],
            // Flow 3 -- Homeroom.
            pickMany2one("homeroom_id", "TOURHTC-CR-HR"),
            [
                // Old Teacher is filled by onchange; wait for the chain to
                // settle on a readonly field that is empty until then.
                {
                    content: "Wait for the Old Teacher auto-fill to settle",
                    trigger:
                        ".o_field_widget[name='old_teacher_id']:contains(TOUR HTC Create Old Teacher)",
                    run: function () {
                        // Assertion only.
                    },
                },
            ],
            // Flow 3 -- New Teacher.
            pickMany2one("new_teacher_id", "TOUR HTC Create New Teacher"),
            [
                // Flow 3 -- Effective Date.
                {
                    content: "Fill the Effective Date",
                    trigger: ".o_field_widget[name='date_effective'] input",
                    run: "text 07/15/2024",
                },
            ],
            // Flow 3 -- Reason.
            pickMany2one("reason_id", "TOUR HTC Reason"),
            [
                // Flow 4 -- Click Save.
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },

                // Post-Condition -- a new record is created in Draft.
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

    // IK: docs/school_homeroom_teacher_change/04-confirm.md
    tour.register(
        "ssi_school_school_homeroom_teacher_change_confirm",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Homeroom Teacher Changes menu.
            openChangeList(),
            // Flow 2 -- Open the record to confirm.
            openRecordByHomeroom("TOURHTC-CO-HR"),
            [
                // Flow 3 -- Click the Confirm button.
                {
                    content: "Click the Confirm button",
                    trigger: ".o_statusbar_buttons button[name='action_confirm']",
                    extra_trigger: ".o_form_view",
                },

                // Flow 4 -- Click OK on the confirmation dialog.
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },

                // Post-Condition -- status changes to Waiting for Approval.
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

    // IK: docs/school_homeroom_teacher_change/05-approve.md
    tour.register(
        "ssi_school_school_homeroom_teacher_change_approve",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Homeroom Teacher Changes menu.
            openChangeList(),
            // Flow 2 -- Open the record to approve.
            openRecordByHomeroom("TOURHTC-AP-HR"),
            [
                // Flow 3 -- Click the Approve button.
                {
                    content: "Click the Approve button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_approve_approval']",
                    extra_trigger: ".o_form_view",
                },

                // Flow 4 -- Click OK on the confirmation dialog.
                {
                    content: "Confirm the dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },

                // Post-Condition -- the single approval level is fulfilled,
                // so status changes automatically to Done.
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

    // IK: docs/school_homeroom_teacher_change/10-cancel.md
    tour.register(
        "ssi_school_school_homeroom_teacher_change_cancel",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Homeroom Teacher Changes menu.
            openChangeList(),
            // Flow 2 -- Open the record to cancel.
            openRecordByHomeroom("TOURHTC-CN-HR"),
            [
                // Flow 3 -- Click the Cancel button (opens the reason
                // wizard; the button is type="action", so match by label).
                {
                    content: "Click the Cancel button",
                    trigger: ".o_statusbar_buttons button:enabled:contains('Cancel')",
                    extra_trigger: ".o_form_view",
                },
                {
                    // 14.0: no `.modal` prefix -- the trigger is searched
                    // INSIDE the modal already.
                    content: "Wizard is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },

                // Flow 4 -- Select the Cancellation Reason (radio widget).
                {
                    content: "Select the cancellation reason",
                    trigger:
                        ".o_field_widget[name='cancel_reason_id'] " +
                        ".o_radio_item:contains(TOUR HTC Cancel Reason) input",
                    run: "click",
                },

                // Flow 5 -- Click Confirm.
                {
                    content: "Confirm the wizard",
                    trigger: ".modal-footer button[name='action_confirm']",
                },

                // Flow 6 -- Click OK on the "Are you sure?" dialog.
                {
                    content: "Confirm the Are you sure? dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },

                // Post-Condition -- status changes to Cancelled.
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
});
