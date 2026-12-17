/* ============================================================================
   Results page interactions: safe JSON context & live prediction with confidence
   ============================================================================ */

document.addEventListener("DOMContentLoaded", () => {
    const contextNode = document.getElementById("context-data");
    if (contextNode) {
        try {
            window.contextData = JSON.parse(contextNode.textContent || "{}");
        } catch (_err) {
            window.contextData = {};
        }
    }

    const liveForm = document.getElementById("livePredictForm");
    if (!liveForm) return;

    liveForm.addEventListener("submit", async (e) => {
        e.preventDefault();

        const btn = document.getElementById("livePredictBtn");
        const resultDiv = document.getElementById("liveResult");
        const csrfMeta = document.querySelector('meta[name="csrf-token"]');
        const csrfToken = csrfMeta ? csrfMeta.getAttribute("content") : "";

        const formData = new FormData(liveForm);
        const payload = {};
        formData.forEach((value, key) => {
            payload[key] = value;
        });

        const originalLabel = btn ? btn.textContent : "";
        if (btn) {
            btn.disabled = true;
            btn.textContent = window.currentLang === "en" ? "Predicting..." : "Calculando...";
        }

        if (resultDiv) {
            resultDiv.classList.add("d-none");
            resultDiv.innerHTML = "";
        }

        try {
            const res = await fetch("/predict_live", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRF-Token": csrfToken || ""
                },
                body: JSON.stringify(payload)
            });
            const data = await res.json();

            if (!resultDiv) return;
            resultDiv.classList.remove("d-none", "status-healthy", "status-underfitting");

            if (!res.ok || data.error) {
                resultDiv.classList.add("status-underfitting");
                const errStrong = document.createElement("strong");
                errStrong.textContent = `Error: ${data.error || "No se pudo realizar la predicción."}`;
                resultDiv.appendChild(errStrong);
            } else {
                resultDiv.classList.add("status-healthy");
                const title = document.createElement("div");
                title.className = "fs-5 fw-bold";
                const prefix = window.currentLang === "en" ? "Prediction: " : "Predicción: ";
                title.appendChild(document.createTextNode(prefix));
                const predSpan = document.createElement("span");
                predSpan.className = "mono";
                predSpan.textContent = String(data.prediction);
                title.appendChild(predSpan);
                resultDiv.appendChild(title);

                if (Array.isArray(data.probabilities) && data.probabilities.length > 0) {
                    const list = document.createElement("div");
                    list.className = "prob-list";

                    data.probabilities.forEach((item) => {
                        const row = document.createElement("div");
                        row.className = "prob-row";

                        const label = document.createElement("span");
                        label.className = "mono text-truncate";
                        label.textContent = String(item.label);

                        const track = document.createElement("div");
                        track.className = "prob-track";
                        const fill = document.createElement("div");
                        fill.className = "prob-fill";
                        const pct = Math.max(0, Math.min(100, Number(item.prob || 0) * 100));
                        fill.style.width = `${pct.toFixed(1)}%`;
                        track.appendChild(fill);

                        const pctText = document.createElement("span");
                        pctText.className = "mono fw-semibold";
                        pctText.textContent = `${pct.toFixed(1)}%`;

                        row.appendChild(label);
                        row.appendChild(track);
                        row.appendChild(pctText);
                        list.appendChild(row);
                    });

                    resultDiv.appendChild(list);
                }
            }
        } catch (_err) {
            if (resultDiv) {
                resultDiv.classList.remove("d-none", "status-healthy");
                resultDiv.classList.add("status-underfitting");
                resultDiv.textContent =
                    window.currentLang === "en"
                        ? "Network error while predicting."
                        : "Error de conexión al calcular la predicción.";
            }
        } finally {
            if (btn) {
                btn.disabled = false;
                btn.textContent = originalLabel;
            }
        }
    });
});
