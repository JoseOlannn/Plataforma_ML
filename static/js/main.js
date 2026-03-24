function getModels() {
    return {
        'classification': [
            {value: 'random_forest', text: translations[currentLang]['rf_class']},
            {value: 'gradient_boosting', text: translations[currentLang]['gb_class']},
            {value: 'logistic_regression', text: translations[currentLang]['lr_class']},
            {value: 'svm', text: translations[currentLang]['svm_class']},
            {value: 'knn', text: translations[currentLang]['knn_class']},
            {value: 'neural_network', text: translations[currentLang]['nn_class']},
            {value: 'naive_bayes', text: translations[currentLang]['nb_class']}
        ],
        'regression': [
            {value: 'random_forest_regressor', text: translations[currentLang]['rf_reg']},
            {value: 'gradient_boosting_regressor', text: translations[currentLang]['gb_reg']},
            {value: 'linear_regression', text: translations[currentLang]['lr_reg']},
            {value: 'svm_regressor', text: translations[currentLang]['svr_reg']},
            {value: 'knn_regressor', text: translations[currentLang]['knn_reg']},
            {value: 'neural_network_regressor', text: translations[currentLang]['nn_reg']},
            {value: 'decision_tree', text: translations[currentLang]['dt_reg']}
        ]
    };
}

function updateModels() {
    const type = document.getElementById('problemType').value;
    const select = document.getElementById('modelSelect');
    if (!select) return;
    
    select.innerHTML = '';
    select.disabled = false;
    const allModels = getModels();
    if(allModels[type]) {
        allModels[type].forEach(model => {
            const option = document.createElement('option');
            option.value = model.value;
            option.textContent = model.text;
            select.appendChild(option);
        });
    }
    
    const helpDiv = document.getElementById('modelHelp');
    if (helpDiv) {
        helpDiv.style.display = 'none';
    }
}

document.addEventListener('DOMContentLoaded', () => {
    const csvFile = document.getElementById('csvFile');
    if (csvFile) {
        csvFile.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (!file) return;
            const reader = new FileReader();
            reader.onload = function(event) {
                const text = event.target.result;
                const firstLine = text.split('\n')[0];
                const columns = firstLine.split(',').map(c => c.trim().replace(/^"|"$/g, ''));
                const targetSelect = document.getElementById('targetColumn');
                targetSelect.innerHTML = `<option value="">${translations[currentLang]['target_col_default']}</option>`;
                columns.forEach(col => {
                    if(col) {
                        const option = document.createElement('option');
                        option.value = col;
                        option.textContent = col;
                        targetSelect.appendChild(option);
                    }
                });
            };
            reader.readAsText(file.slice(0, 4096)); 
        });
    }

    const modelSelect = document.getElementById('modelSelect');
    if (modelSelect) {
        modelSelect.addEventListener('change', function() {
            const helpDiv = document.getElementById('modelHelp');
            if (this.value && helpDiv) {
                const descKey = 'desc_' + this.value;
                const text = translations[currentLang][descKey];
                if (text) {
                    helpDiv.textContent = text;
                    helpDiv.setAttribute('data-i18n', descKey);
                    helpDiv.style.display = 'block';
                } else {
                    helpDiv.style.display = 'none';
                }
            }
        });
    }
});
