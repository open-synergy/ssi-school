// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define("ssi_school.res_config_settings_tour", function (require) {
    "use strict";

    var tour = require("web_tour.tour");

    // IK: docs/res_config_settings/01-configure-teacher-job-families.md
    //
    // The tour picks one teacher job family and saves. Save rebuilds the
    // Settings page and returns to the General Settings tab, so the tour
    // reopens the School tab before asserting the saved job family.
    tour.register(
        "ssi_school_res_config_settings_configure_teacher_job_families",
        {
            test: true,
            url: "/web",
        },
        [
            // -- Flow 1 -- Open the School > Configuration > Settings menu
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
                content: "Open the Settings menu",
                trigger:
                    '.o_menu_sections [data-menu-xmlid="ssi_school.res_config_settings_menu"]',
            },

            // -- Flow 2 -- The General Settings screen opens on the School
            //              section
            {
                content: "School settings section is displayed",
                trigger: ".app_settings_block[data-key='ssi_school']",
                extra_trigger: ".o_form_view",
                run: function () {
                    // Assertion only.
                },
            },

            // -- Flow 3 -- Select a teacher job family
            {
                content: "Type the teacher job family",
                trigger: ".o_field_many2manytags[name='teacher_job_family_ids'] input",
                run: "text TOUR Teacher Family",
            },
            {
                content: "Pick the teacher job family from the dropdown",
                trigger:
                    ".ui-autocomplete:visible .ui-menu-item a:contains(TOUR Teacher Family)",
            },
            {
                content: "The teacher job family tag is shown",
                trigger:
                    ".o_field_many2manytags[name='teacher_job_family_ids'] .badge:contains(TOUR Teacher Family)",
                run: function () {
                    // Assertion only.
                },
            },

            // -- Flow 4 -- Click Save
            {
                content: "Click Save",
                trigger: "button[name='execute']",
                extra_trigger: ".o_form_view.o_form_editable",
                run: function (actions) {
                    // Mark the Settings renderer node that Save rebuilds, in
                    // the same run as the click (atomic). A rebuilt node has
                    // no marker, whether Save re-renders in place or reloads
                    // the whole page.
                    $(".o_base_settings .settings_tab").addClass("oe_tour_stale");
                    actions.click(this.$anchor);
                },
            },
            {
                content: "Wait for the Settings page to be rebuilt",
                trigger:
                    ".o_base_settings .settings_tab:not(.oe_tour_stale) " +
                    ".tab[data-key='ssi_school']",
                run: function () {
                    // Waiting only; do not trigger the default click action.
                },
            },

            // -- Flow 5 -- Open the School section again (Save returns to
            //              the General Settings tab)
            {
                content: "Click the School tab again",
                trigger: ".settings_tab .tab[data-key='ssi_school']",
                extra_trigger: ".o_base_settings",
            },

            // -- Post-Condition -- The saved job family is shown
            {
                content: "The saved teacher job family is shown",
                trigger:
                    ".o_field_many2manytags[name='teacher_job_family_ids'] .badge:contains(TOUR Teacher Family)",
                extra_trigger: ".app_settings_block[data-key='ssi_school']",
                run: function () {
                    // Assertion only.
                },
            },
        ]
    );
});
