const button = document.getElementById("accessibility-button");
const panel = document.getElementById("accessibility-panel");
const closeButton = document.getElementById("accessibility-close");
const resetButton = document.getElementById("accessibility-reset");

const root = document.documentElement;
const storageKey = "accessibilitySettings";

const defaults = {
    fontSize: 100,
    contrast: false,
    grayscale: false,
    invert: false,
    links: false,
};

let settings = { ...defaults };

try {
    const saved = JSON.parse(localStorage.getItem(storageKey));

    if (saved && typeof saved === "object" && !Array.isArray(saved)) {
        settings = {
            ...defaults,
            ...saved,
        };
    }
} catch {
    // Use default settings if stored data is invalid.
}

function saveSettings() {
    try {
        localStorage.setItem(storageKey, JSON.stringify(settings));
    } catch {
        // Accessibility controls still work without storage.
    }
}

function applySettings() {
    root.style.fontSize = `${settings.fontSize}%`;

    root.classList.toggle("a11y-contrast", settings.contrast);
    root.classList.toggle("a11y-grayscale", settings.grayscale);
    root.classList.toggle("a11y-invert", settings.invert);
    root.classList.toggle("a11y-links", settings.links);

    document.querySelectorAll("[data-font-size]").forEach((control) => {
        control.setAttribute(
            "aria-pressed",
            String(Number(control.dataset.fontSize) === settings.fontSize),
        );
    });

    document.querySelectorAll("[data-accessibility]").forEach((control) => {
        control.checked = settings[control.dataset.accessibility];
    });
}

function openPanel() {
    panel.hidden = false;
    panel.setAttribute("aria-hidden", "false");
    button.setAttribute("aria-expanded", "true");
    button.setAttribute("aria-label", "Close accessibility settings");
    closeButton.focus();
}

function closePanel() {
    panel.hidden = true;
    panel.setAttribute("aria-hidden", "true");
    button.setAttribute("aria-expanded", "false");
    button.setAttribute("aria-label", "Open accessibility settings");
    button.focus();
}

button.addEventListener("click", () => {
    if (panel.hidden) {
        openPanel();
    } else {
        closePanel();
    }
});

closeButton.addEventListener("click", closePanel);

document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !panel.hidden) {
        closePanel();
    }
});

document.querySelectorAll("[data-font-size]").forEach((control) => {
    control.addEventListener("click", () => {
        settings.fontSize = Number(control.dataset.fontSize);
        applySettings();
        saveSettings();
    });
});

document.querySelectorAll("[data-accessibility]").forEach((control) => {
    control.addEventListener("change", () => {
        settings[control.dataset.accessibility] = control.checked;
        applySettings();
        saveSettings();
    });
});

resetButton.addEventListener("click", () => {
    settings = { ...defaults };
    applySettings();
    saveSettings();
});

applySettings();
