/* ============================================================================
   Main page interactions: model catalog, CSV preview, drag/drop, flash toasts
   ============================================================================ */

const modelDescriptions = {
    es: {
        auto: "Evalúa automáticamente varios algoritmos mediante validación cruzada K-Fold y selecciona el de mejor rendimiento.",
        logistic_regression: "Clasificador lineal rápido e interpretable para separar grupos bien definidos.",
        random_forest: "Ensamble de árboles de decisión que reduce el sobreajuste y funciona bien sin mucho ajuste.",
        gradient_boosting: "Construye árboles secuencialmente corrigiendo errores previos para máxima precisión tabular.",
        svm: "Encuentra fronteras óptimas de separación; útil en datasets medianos con múltiples dimensiones.",
        knn: "Clasifica según la similitud con los vecinos más cercanos tras escalar las variables.",
        neural_network: "Red multicapa (MLP) capaz de capturar patrones no lineales complejos.",
        naive_bayes: "Modelo probabilístico ultraligero útil como línea base rápida.",
        linear_regression: "Ajusta una relación lineal directa entre atributos numéricos y el objetivo.",
        decision_tree: "Árbol único fácil de interpretar; conviene vigilar el sobreajuste en datasets pequeños.",
        random_forest_regressor: "Promedia múltiples árboles para predecir valores continuos con alta estabilidad.",
        gradient_boosting_regressor: "Optimiza errores numéricos paso a paso para alta precisión en regresión.",
        svm_regressor: "Support Vector Regressor (SVR) eficaz en relaciones continuas no lineales.",
        knn_regressor: "Promedia los valores de los ejemplos más cercanos en el espacio escalado.",
        neural_network_regressor: "Red neuronal regresiva para relaciones continuas complejas."
    },
    en: {
        auto: "Automatically benchmarks multiple algorithms with K-Fold cross-validation and selects the best performer.",
        logistic_regression: "Fast, interpretable linear classifier for well-separated classes.",
        random_forest: "Ensemble of decision trees that resists overfitting and works well out of the box.",
        gradient_boosting: "Builds trees sequentially to correct prior residuals for strong tabular accuracy.",
        svm: "Finds maximum-margin decision boundaries; effective in medium-sized multi-dimensional data.",
        knn: "Classifies samples based on nearest neighbors in standardized feature space.",
        neural_network: "Multi-layer perceptron (MLP) capable of modeling complex non-linear patterns.",
        naive_bayes: "Lightweight probabilistic classifier ideal as a fast baseline.",
        linear_regression: "Fits a direct linear relationship between predictors and a continuous target.",
        decision_tree: "Single interpretable rule tree; monitor train/test gap for overfitting.",
        random_forest_regressor: "Averages an ensemble of regression trees for stable continuous predictions.",
        gradient_boosting_regressor: "Sequentially minimizes prediction residuals for strong regression accuracy.",
        svm_regressor: "Support Vector Regressor suited for smooth non-linear continuous targets.",
        knn_regressor: "Predicts continuous targets by averaging the closest standardized neighbors.",
        neural_network_regressor: "Multi-layer perceptron regressor for complex continuous patterns."
    }
};

function getModels() {
    const lang = window.currentLang || "es";
    const t = translations[lang];
    return {
        classification: [
            { value: "auto", text: t.auto_class },
            { value: "random_forest", text: t.rf_class },
            { value: "gradient_boosting", text: t.gb_class },
            { value: "logistic_regression", text: t.lr_class },
            { value: "svm", text: t.svm_class },
            { value: "knn", text: t.knn_class },
            { value: "neural_network", text: t.nn_class },
            { value: "naive_bayes", text: t.nb_class }
        ],
        regression: [
            { value: "auto", text: t.auto_reg },
            { value: "random_forest_regressor", text: t.rf_reg },
            { value: "gradient_boosting_regressor", text: t.gb_reg },
            { value: "linear_regression", text: t.lr_reg },
            { value: "svm_regressor", text: t.svr_reg },
            { value: "knn_regressor", text: t.knn_reg },
            { value: "neural_network_regressor", text: t.nn_reg },
            { value: "decision_tree", text: t.dt_reg }
        ]
    };
}

function updateModelDescription(modelValue) {
    const helpDiv = document.getElementById("modelHelp");
    if (!helpDiv) return;
    const lang = window.currentLang || "es";
    const desc = modelDescriptions[lang]?.[modelValue];
    if (desc) {
        helpDiv.textContent = desc;
        helpDiv.classList.remove("d-none");
    } else {
        helpDiv.textContent = "";
        helpDiv.classList.add("d-none");
    }
}

window.updateModels = function () {
    const typeSelect = document.getElementById("problemType");
    const select = document.getElementById("modelSelect");
    if (!typeSelect || !select) return;

    const type = typeSelect.value;
    const prevValue = select.value;
    const models = getModels();

    select.innerHTML = "";
    if (!models[type]) {
        select.disabled = true;
        const placeholder = document.createElement("option");
        placeholder.value = "";
        placeholder.disabled = true;
        placeholder.selected = true;
        placeholder.textContent = translations[window.currentLang || "es"].step4_default;
        select.appendChild(placeholder);
        updateModelDescription("");
        return;
    }

    select.disabled = false;
    models[type].forEach((m) => {
        const opt = document.createElement("option");
        opt.value = m.value;
        opt.textContent = m.text;
        select.appendChild(opt);
    });

    if (prevValue && models[type].some((m) => m.value === prevValue)) {
        select.value = prevValue;
    } else {
        select.value = "auto";
    }
    updateModelDescription(select.value);
};

function parseCsvLine(line) {
    const cells = [];
    let current = "";
    let inQuotes = false;

    for (let i = 0; i < line.length; i += 1) {
        const ch = line[i];
        if (ch === '"') {
            if (inQuotes && line[i + 1] === '"') {
                current += '"';
                i += 1;
            } else {
                inQuotes = !inQuotes;
            }
        } else if (ch === "," && !inQuotes) {
            cells.push(current.trim());
            current = "";
        } else {
            current += ch;
        }
    }
    cells.push(current.trim());
    return cells;
}

function renderCsvPreview(file) {
    const previewWrap = document.getElementById("csvPreview");
    const metaEl = document.getElementById("csvPreviewMeta");
    const tableEl = document.getElementById("csvPreviewTable");
    const targetSelect = document.getElementById("targetColumn");
    if (!file || !previewWrap || !metaEl || !tableEl || !targetSelect) return;

    const reader = new FileReader();
    reader.onload = function (event) {
        const rawText = String(event.target.result || "");
        const lines = rawText
            .split(/\r?\n/)
            .map((l) => l.trim())
            .filter((l) => l.length > 0)
            .slice(0, 6);

        if (lines.length === 0) {
            previewWrap.classList.add("d-none");
            return;
        }

        const headers = parseCsvLine(lines[0]);
        targetSelect.innerHTML = "";
        const defaultOpt = document.createElement("option");
        defaultOpt.value = "";
        defaultOpt.textContent = translations[window.currentLang || "es"].step3_default;
        targetSelect.appendChild(defaultOpt);

        headers.forEach((col) => {
            if (col) {
                const opt = document.createElement("option");
                opt.value = col;
                opt.textContent = col;
                targetSelect.appendChild(opt);
            }
        });

        const sizeKb = (file.size / 1024).toFixed(1);
        metaEl.textContent = `${file.name} · ${sizeKb} KB · ${headers.length} cols`;

        tableEl.innerHTML = "";
        const thead = document.createElement("thead");
        const headerRow = document.createElement("tr");
        headers.slice(0, 10).forEach((h) => {
            const th = document.createElement("th");
            th.scope = "col";
            th.textContent = h;
            headerRow.appendChild(th);
        });
        thead.appendChild(headerRow);
        tableEl.appendChild(thead);

        const tbody = document.createElement("tbody");
        lines.slice(1, 6).forEach((line) => {
            const rowVals = parseCsvLine(line);
            const tr = document.createElement("tr");
            headers.slice(0, 10).forEach((_h, idx) => {
                const td = document.createElement("td");
                td.textContent = rowVals[idx] ?? "";
                tr.appendChild(td);
            });
            tbody.appendChild(tr);
        });
        tableEl.appendChild(tbody);
        previewWrap.classList.remove("d-none");
    };
    reader.readAsText(file.slice(0, 32768));
}

function showFlashToasts() {
    const island = document.getElementById("flash-messages");
    if (!island || typeof Swal === "undefined") return;
    try {
        const messages = JSON.parse(island.textContent || "[]");
        if (!Array.isArray(messages)) return;
        messages.forEach((msg) => {
            if (typeof msg === "string" && msg.trim()) {
                Swal.fire({
                    toast: true,
                    position: "bottom-end",
                    showConfirmButton: false,
                    timer: 5500,
                    icon: "error",
                    title: msg
                });
            }
        });
    } catch (_err) {
        // Ignore malformed flash payload
    }
}

document.addEventListener("DOMContentLoaded", () => {
    showFlashToasts();

    const problemType = document.getElementById("problemType");
    if (problemType) {
        problemType.addEventListener("change", window.updateModels);
    }

    const modelSelect = document.getElementById("modelSelect");
    if (modelSelect) {
        modelSelect.addEventListener("change", function () {
            updateModelDescription(this.value);
        });
    }

    const csvFile = document.getElementById("csvFile");
    if (csvFile) {
        csvFile.addEventListener("change", (e) => {
            const file = e.target.files?.[0];
            if (file) renderCsvPreview(file);
        });
    }

    const dropzone = document.getElementById("csvDropzone");
    if (dropzone && csvFile) {
        ["dragenter", "dragover"].forEach((evt) => {
            dropzone.addEventListener(evt, (e) => {
                e.preventDefault();
                dropzone.classList.add("is-dragover");
            });
        });
        ["dragleave", "drop"].forEach((evt) => {
            dropzone.addEventListener(evt, (e) => {
                e.preventDefault();
                dropzone.classList.remove("is-dragover");
            });
        });
        dropzone.addEventListener("drop", (e) => {
            const files = e.dataTransfer?.files;
            if (files && files.length > 0) {
                csvFile.files = files;
                renderCsvPreview(files[0]);
            }
        });
    }

    document.querySelectorAll(".js-loader-form").forEach((form) => {
        form.addEventListener("submit", () => {
            const loader = document.getElementById("nexus-loader");
            if (loader) loader.classList.add("is-visible");
        });
    });
});
