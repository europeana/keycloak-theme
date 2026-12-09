document.addEventListener("DOMContentLoaded", () => {
    const page = document.body.dataset.pageId;

    if (!["login-login", "login-register"].includes(page)) {
        return;
    }

    const header = document.querySelector("#kc-header");

    if (!header || document.querySelector("#europeana-auth-tabs")) {
        return;
    }

    // Resolve the effective locale selected by Keycloak.
    const locale = document.documentElement.lang.toLowerCase();
    const translations = window.europeanaAuthLabels;

    const labels =
        translations?.[locale] ??
        translations?.[locale.split("-")[0]] ??
        translations?.en;

    if (!labels) {
        console.warn("Europeana auth tabs: translations not found");
        return;
    }

    const loginActive = page === "login-login";

    // Reuse Keycloak's existing, session-specific navigation URL.
    const selector = loginActive
        ? "#kc-registration a[href]"
        : "#kc-form-options a[href]";

    const existingLink = document.querySelector(selector);

    if (!existingLink) {
        console.warn("Europeana auth tabs: navigation link not found");
        return;
    }

    const tabs = document.createElement("nav");
    tabs.id = "europeana-auth-tabs";

    function createTab(label, active) {
        const tab = document.createElement("a");
        tab.textContent = label;
        tab.className = "europeana-auth-tab";

        if (active) {
            tab.classList.add("active");
            tab.setAttribute("aria-current", "page");
        } else {
            tab.href = existingLink.href;
        }

        return tab;
    }

    tabs.append(
        createTab(labels.login, loginActive),
        createTab(labels.join, !loginActive)
    );

    header.appendChild(tabs);
});