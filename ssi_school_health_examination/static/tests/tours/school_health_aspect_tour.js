// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school_health_examination.school_health_aspect_tour", function (
    require
) {
    "use strict";

    var tour = require("web_tour.tour");

    // Flow 1 -- Open the School > Configuration > Health > Health Aspects menu. Level-3 grouping menus are dropdown
    // headers without data-menu-xmlid, so they have no step.
    function openAspectList() {
        return [
            tour.stepUtils.showAppsMenuItem(),
            {
                content: "Open the School app",
                trigger: '.o_app[data-menu-xmlid="ssi_school.menu_school_root"]',
            },
            {
                content: "Open the Configuration menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school.menu_school_configuration"]',
            },
            {
                content: "Open the Health Aspects menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school_health_examination.school_health_aspect_menu"]',
            },
            {
                content: "School Health Aspects list is displayed",
                trigger:
                    ".o_control_panel .breadcrumb-item.active:contains(School Health Aspects)",
                extra_trigger: ".o_list_view",
                run: function () {
                    // Assertion only.
                },
            },
        ];
    }

    // IK: docs/school_health_aspect/01-create.md
    tour.register(
        "ssi_school_health_examination_school_health_aspect_create",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Health Aspects menu.
            openAspectList(),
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
                    content: "Fill the Name",
                    trigger: ".o_field_widget[name='name']",
                    run: "text TOUR HA Create",
                },
                {
                    content: "Fill the Code",
                    trigger: ".o_field_widget[name='code']",
                    run: "text TOURHACR",
                },
                {
                    content: "Add a value line",
                    trigger:
                        ".o_field_widget[name='value_ids'] .o_field_x2many_list_row_add a",
                },
                {
                    content: "Fill the value name",
                    trigger:
                        ".o_field_widget[name='value_ids'] .o_selected_row .o_field_widget[name='name']",
                    run: "text Normal",
                },
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },
                {
                    content: "Record is saved",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(TOUR HA Create)",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "The value line is kept",
                    trigger:
                        ".o_field_widget[name='value_ids'] .o_data_row:contains(Normal)",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_aspect/02-edit.md
    tour.register(
        "ssi_school_health_examination_school_health_aspect_edit",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Health Aspects menu.
            openAspectList(),
            [
                {
                    content: "Open the record",
                    trigger: ".o_data_row:contains(TOUR HA Edit) .o_data_cell:first",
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
                    content: "Change the Name",
                    trigger: ".o_field_widget[name='name']",
                    run: "text TOUR HA Edit Changed",
                },
                {
                    content: "Save the record",
                    trigger: ".o_form_button_save",
                },
                {
                    content: "Record is saved",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(TOUR HA Edit Changed)",
                    extra_trigger: ".o_form_view.o_form_readonly",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_aspect/03-delete.md
    tour.register(
        "ssi_school_health_examination_school_health_aspect_delete",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Health Aspects menu.
            openAspectList(),
            [
                {
                    content: "Check the record's selector checkbox",
                    trigger:
                        ".o_data_row:contains(TOUR HA Delete) .o_list_record_selector input",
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
                        ".o_list_view:not(:has(.o_data_row:contains(TOUR HA Delete)))",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_aspect/04-deactivate.md
    tour.register(
        "ssi_school_health_examination_school_health_aspect_deactivate",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Health Aspects menu.
            openAspectList(),
            [
                {
                    content: "Select the record's checkbox",
                    trigger:
                        ".o_data_row:contains(TOUR HA Deactivate) .o_list_record_selector input",
                    run: "click",
                },
                {
                    content: "Open the Action menu",
                    trigger: ".o_cp_action_menus button:contains(Action)",
                },
                {
                    content: "Click Archive",
                    trigger: ".o_cp_action_menus .o_menu_item a",
                    run: function () {
                        var $item = $(".o_cp_action_menus .o_menu_item a").filter(
                            function () {
                                return $(this).text().trim() === "Archive";
                            }
                        );
                        $item[0].click();
                    },
                },
                {
                    content: "Confirm archive",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                {
                    content: "Record no longer in the default list",
                    trigger:
                        ".o_list_view:not(:has(.o_data_row:contains(TOUR HA Deactivate)))",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_aspect/05-activate.md
    tour.register(
        "ssi_school_health_examination_school_health_aspect_activate",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Health Aspects menu.
            openAspectList(),
            [
                {
                    content: "Wait for the list data to finish loading",
                    trigger: ".o_list_view .o_data_row",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "Open the Filters menu",
                    trigger: ".o_filter_menu .o_dropdown_toggler_btn",
                    run: function () {
                        this.$anchor[0].click();
                    },
                },
                {
                    content: "Enable the Archived filter",
                    trigger: ".o_filter_menu .o_menu_item:contains(Archived) a",
                    run: function () {
                        this.$anchor[0].click();
                    },
                },
                {
                    content: "Select the archived record's checkbox",
                    trigger:
                        ".o_data_row:contains(TOUR HA Activate) .o_list_record_selector input",
                    run: "click",
                },
                {
                    content: "Open the Action menu",
                    trigger: ".o_cp_action_menus button:contains(Action)",
                },
                {
                    content: "Click Unarchive",
                    trigger: ".o_cp_action_menus .o_menu_item a",
                    run: function () {
                        var $item = $(".o_cp_action_menus .o_menu_item a").filter(
                            function () {
                                return $(this).text().trim() === "Unarchive";
                            }
                        );
                        $item[0].click();
                    },
                },
                {
                    content: "Confirm unarchive",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                {
                    content: "Record no longer in the archived list",
                    trigger:
                        ".o_list_view:not(:has(.o_data_row:contains(TOUR HA Activate)))",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        )
    );

    // IK: docs/school_health_aspect/06-print.md
    tour.register(
        "ssi_school_health_examination_school_health_aspect_print",
        {
            test: true,
            url: "/web",
        },
        [].concat(
            // Flow 1 -- Open the Health Aspects menu.
            openAspectList(),
            [
                {
                    content: "Open the record",
                    trigger: ".o_data_row:contains(TOUR HA Print) .o_data_cell:first",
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
});
