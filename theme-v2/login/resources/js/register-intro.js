document.addEventListener("DOMContentLoaded", () => {
    if (document.body.dataset.pageId !== "login-register") {
        return;
    }

    const form = document.querySelector("#kc-register-form");

    if (!form || document.querySelector("#europeana-register-intro")) {
        return;
    }

    const locale = document.documentElement.lang.toLowerCase();
    const translations = window.europeanaAuthLabels;

    const labels =
        translations?.[locale] ??
        translations?.[locale.split("-")[0]] ??
        translations?.en;

    if (!labels?.signup || !labels?.signupHelp) {
        console.warn("Europeana registration: translations not found");
        return;
    }

    const intro = document.createElement("div");
    intro.id = "europeana-register-intro";

    const signup = document.createElement("p");
    signup.textContent = labels.signup;

    const help = document.createElement("p");
    const link = document.createElement("a");

    link.href = "https://www.europeana.eu/create-and-use-a-europeana-account";
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = labels.signupHelp.link;

    help.append(
        labels.signupHelp.before,
        link,
        labels.signupHelp.after
    );

    intro.append(signup, help);
    form.before(intro);

    // Replace native required-field markers with localised helper text.
    if (!labels.required) {
        return;
    }

    const markers = form.querySelectorAll(
        ".pf-v5-c-form__label-required"
    );

    for (const marker of markers) {
        const group = marker.closest(".pf-v5-c-form__group");
        const input = group?.querySelector(
            'input:not([type="hidden"])'
        );

        if (!input || !input.id) {
            continue;
        }

        input.setAttribute("aria-required", "true");

        // Consent checkboxes have their own presentation.
        if (input.type === "checkbox") {
            continue;
        }

        if (input.id === "password") {
            const label = group.querySelector(
                ".pf-v5-c-form__label-text"
            );

            if (label && labels.passwordLabel) {
                label.textContent = labels.passwordLabel;
            }
        }

        if (input.id === "password-confirm") {
            marker.hidden = true;
            continue;
        }

        const helper = document.createElement("div");
        helper.id = `europeana-required-${input.id}`;
        helper.className = "europeana-field-help";
        helper.textContent =
            input.id === "password"
                ? (labels.passwordHelp || labels.required)
                : labels.required;

        const existingHelp = group.querySelector(
            `#form-help-text-after-${input.id}`
        );

        if (existingHelp) {
            existingHelp.prepend(`${labels.required} - `);
        }

        const errorContainer = group.querySelector(
            `[id="input-error-container-${input.id}"]`
        );

        if (!existingHelp) {
            if (errorContainer) {
                errorContainer.before(helper);
            } else {
                group.appendChild(helper);
            }
        }

        const descriptions = (
            input.getAttribute("aria-describedby") || ""
        ).split(/\s+/).filter(Boolean);

        const descriptionId = existingHelp?.id || helper.id;

        if (!descriptions.includes(descriptionId)) {
            descriptions.push(descriptionId);
        }

        input.setAttribute(
            "aria-describedby",
            descriptions.join(" ")
        );
        marker.hidden = true;
    }

    // Hide the native required-fields legend after customisation.
    const allRequiredHandled = [...markers].every(marker => {
        const input = marker.closest(".pf-v5-c-form__group")
            ?.querySelector('input:not([type="hidden"])');

        return input?.getAttribute("aria-required") === "true";
    });

    if (markers.length > 0 && allRequiredHandled) {
        const legend = document.querySelector(
            ".subtitle .pf-v5-c-form__label-required"
        );

        const wrapper = legend?.closest(".pf-v5-u-mb-md-on-md");

        if (wrapper && !wrapper.contains(form)) {
            wrapper.hidden = true;
        }
    }

    // Move password fields after the personal details.
    const passwordGroup = form.querySelector("#password")
        ?.closest(".pf-v5-c-form__group");

    const confirmGroup = form.querySelector("#password-confirm")
        ?.closest(".pf-v5-c-form__group");

    const lastNameGroup = form.querySelector("#lastName")
        ?.closest(".pf-v5-c-form__group");

    if (
        passwordGroup?.parentElement === form &&
        confirmGroup?.parentElement === form &&
        lastNameGroup?.parentElement === form
    ) {
        lastNameGroup.after(passwordGroup, confirmGroup);
    }
});