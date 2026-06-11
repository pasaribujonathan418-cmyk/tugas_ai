let currentData = [];
let filteredData = [];
let currentPage = 1;
const rowsPerPage = 10;
let currentSort = { column: null, ascending: true };
let distributionChart = null;
let villageChart = null;

document.addEventListener('DOMContentLoaded', function() {
    const uploadZone = document.getElementById('uploadZone');
    const fileInput = document.getElementById('fileInput');
    const fileInfo = document.getElementById('fileInfo');
    const fileName = document.getElementById('fileName');
    const uploadBtn = document.getElementById('uploadBtn');
    const loadingSpinner = document.getElementById('loadingSpinner');
    const resultsSection = document.getElementById('resultsSection');
    const errorSection = document.getElementById('errorSection');
    const riskFilter = document.getElementById('riskFilter');
    const exportBtn = document.getElementById('exportBtn');

    if (!uploadZone) {
        console.error('Upload zone element not found');
        return;
    }

    uploadZone.addEventListener('click', () => fileInput.click());

    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.classList.add('dragover');
    });

    uploadZone.addEventListener('dragleave', () => {
        uploadZone.classList.remove('dragover');
    });

    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            handleFileSelect();
        }
    });

    fileInput.addEventListener('change', handleFileSelect);

    function handleFileSelect() {
        const file = fileInput.files[0];
        if (file) {
            fileName.textContent = file.name;
            fileInfo.style.display = 'block';
            uploadBtn.style.display = 'block';
        }
    }

    uploadBtn.addEventListener('click', async () => {
        const file = fileInput.files[0];
        if (!file) {
            showError('Please select a file');
            return;
        }

        loadingSpinner.style.display = 'block';
        uploadBtn.style.display = 'none';
        resultsSection.style.display = 'none';
        errorSection.style.display = 'none';

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('/predict', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Prediction failed');
            }

            const data = await response.json();
            displayResults(data);
        } catch (error) {
            showError(error.message);
        } finally {
            loadingSpinner.style.display = 'none';
        }
    });

    function displayResults(data) {
        currentData = data.predictions;
        filteredData = currentData;
        currentPage = 1;

        const totalChildrenElements = document.querySelectorAll('#totalChildren');
        const atRiskCountElements = document.querySelectorAll('#atRiskCount');
        const riskPercentageElements = document.querySelectorAll('#riskPercentage');
        const areaStatusElements = document.querySelectorAll('#areaStatus');

        totalChildrenElements.forEach(el => el.textContent = data.total);
        atRiskCountElements.forEach(el => el.textContent = data.at_risk);
        riskPercentageElements.forEach(el => el.textContent = data.percentage.toFixed(1) + '%');
        areaStatusElements.forEach(el => el.textContent = data.area_status);

        renderDistributionChart(data.distribution);
        renderVillageChart(data.per_village);
        renderFeatureImportance(data.feature_importances);
        renderTable();

        resultsSection.style.display = 'block';
        errorSection.style.display = 'none';
    }

    function renderDistributionChart(distribution) {
        const ctx = document.getElementById('distributionChart');
        if (!ctx) {
            console.error('Distribution chart canvas not found');
            return;
        }

        if (distributionChart) {
            distributionChart.destroy();
        }

        const colors = {
            'Low': '#10B981',
            'Medium': '#F59E0B',
            'High': '#EF4444'
        };

        distributionChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: Object.keys(distribution),
                datasets: [{
                    data: Object.values(distribution),
                    backgroundColor: Object.keys(distribution).map(k => colors[k]),
                    borderColor: '#FFFFFF',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            color: '#1F2937',
                            padding: 15,
                            font: { size: 12 }
                        }
                    }
                }
            }
        });
    }

    function renderVillageChart(villageData) {
        const ctx = document.getElementById('villageChart');
        if (!ctx) {
            console.error('Village chart canvas not found');
            return;
        }

        if (!villageData || villageData.length === 0) {
            ctx.parentElement.style.display = 'none';
            return;
        }

        ctx.parentElement.style.display = 'block';

        if (villageChart) {
            villageChart.destroy();
        }

        const villages = villageData.map(v => v.village);
        const lowData = villageData.map(v => v.Low);
        const mediumData = villageData.map(v => v.Medium);
        const highData = villageData.map(v => v.High);

        villageChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: villages,
                datasets: [
                    {
                        label: 'Low Risk',
                        data: lowData,
                        backgroundColor: '#10B981'
                    },
                    {
                        label: 'Medium Risk',
                        data: mediumData,
                        backgroundColor: '#F59E0B'
                    },
                    {
                        label: 'High Risk',
                        data: highData,
                        backgroundColor: '#EF4444'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                indexAxis: 'y',
                plugins: {
                    legend: {
                        labels: {
                            color: '#1F2937',
                            padding: 15,
                            font: { size: 12 }
                        }
                    }
                },
                scales: {
                    x: {
                        stacked: true,
                        ticks: { color: '#6B7280' },
                        grid: { color: '#E5E7EB' }
                    },
                    y: {
                        stacked: true,
                        ticks: { color: '#6B7280' },
                        grid: { color: '#E5E7EB' }
                    }
                }
            }
        });
    }

    function renderFeatureImportance(importances) {
        const container = document.getElementById('featureBars');
        if (!container) {
            console.error('Feature bars container not found');
            return;
        }

        container.innerHTML = '';

        const maxImportance = Math.max(...importances.map(f => f.importance));

        importances.forEach(feature => {
            const percentage = (feature.importance / maxImportance) * 100;
            const bar = document.createElement('div');
            bar.className = 'feature-bar';
            bar.innerHTML = `
                <div class="feature-name">${feature.feature}</div>
                <div class="feature-bar-container">
                    <div class="feature-bar-fill" style="width: ${percentage}%"></div>
                </div>
                <div class="feature-value">${(feature.importance * 100).toFixed(2)}%</div>
            `;
            container.appendChild(bar);
        });
    }

    function renderTable() {
        const tableBody = document.getElementById('tableBody');
        if (!tableBody) {
            console.error('Table body not found');
            return;
        }

        tableBody.innerHTML = '';

        const start = (currentPage - 1) * rowsPerPage;
        const end = start + rowsPerPage;
        const pageData = filteredData.slice(start, end);

        pageData.forEach(row => {
            const tr = document.createElement('tr');
            const riskClass = `risk-${row.risk.toLowerCase()}`;

            tr.innerHTML = `
                <td>${row.name}</td>
                <td>${row.age_months}</td>
                <td>${row.gender}</td>
                <td>${row.height_cm}</td>
                <td>${row.weight_kg}</td>
                <td>${row.bmi}</td>
                <td><span class="${riskClass}">${row.risk}</span></td>
                <td>${(row.confidence * 100).toFixed(1)}%</td>
            `;
            tableBody.appendChild(tr);
        });

        updatePagination();
    }

    function updatePagination() {
        const totalPages = Math.ceil(filteredData.length / rowsPerPage);
        const pageInfo = document.getElementById('pageInfo');
        const prevBtn = document.getElementById('prevBtn');
        const nextBtn = document.getElementById('nextBtn');

        if (pageInfo) pageInfo.textContent = `Page ${currentPage} of ${totalPages}`;
        if (prevBtn) prevBtn.disabled = currentPage === 1;
        if (nextBtn) nextBtn.disabled = currentPage === totalPages;
    }

    window.previousPage = function() {
        if (currentPage > 1) {
            currentPage--;
            renderTable();
        }
    };

    window.nextPage = function() {
        const totalPages = Math.ceil(filteredData.length / rowsPerPage);
        if (currentPage < totalPages) {
            currentPage++;
            renderTable();
        }
    };

    window.sortTable = function(columnIndex) {
        const columnNames = ['name', 'age_months', 'gender', 'height_cm', 'weight_kg', 'bmi', 'risk', 'confidence'];
        const columnName = columnNames[columnIndex];

        if (currentSort.column === columnIndex) {
            currentSort.ascending = !currentSort.ascending;
        } else {
            currentSort.column = columnIndex;
            currentSort.ascending = true;
        }

        filteredData.sort((a, b) => {
            let aVal = a[columnName];
            let bVal = b[columnName];

            if (typeof aVal === 'string') {
                aVal = aVal.toLowerCase();
                bVal = bVal.toLowerCase();
            }

            if (aVal < bVal) return currentSort.ascending ? -1 : 1;
            if (aVal > bVal) return currentSort.ascending ? 1 : -1;
            return 0;
        });

        currentPage = 1;
        renderTable();
    };

    if (riskFilter) {
        riskFilter.addEventListener('change', (e) => {
            const selectedRisk = e.target.value;

            if (selectedRisk === 'all') {
                filteredData = currentData;
            } else {
                filteredData = currentData.filter(row => row.risk === selectedRisk);
            }

            currentPage = 1;
            renderTable();
        });
    }

    if (exportBtn) {
        exportBtn.addEventListener('click', () => {
            if (currentData.length === 0) {
                alert('No data to export');
                return;
            }

            const headers = ['Name', 'Age (months)', 'Gender', 'Height (cm)', 'Weight (kg)', 'BMI', 'Risk', 'Confidence', 'District', 'Village'];
            const rows = currentData.map(row => [
                row.name,
                row.age_months,
                row.gender,
                row.height_cm,
                row.weight_kg,
                row.bmi,
                row.risk,
                (row.confidence * 100).toFixed(1) + '%',
                row.district,
                row.village
            ]);

            let csv = headers.join(',') + '\n';
            rows.forEach(row => {
                csv += row.map(cell => `"${cell}"`).join(',') + '\n';
            });

            const blob = new Blob([csv], { type: 'text/csv' });
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'stuntguard_predictions.csv';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
        });
    }

    function showError(message) {
        const errorMessage = document.getElementById('error');
        const errorSection = document.getElementById('errorSection');
        const resultsSection = document.getElementById('resultsSection');

        if (errorMessage) errorMessage.textContent = message;
        if (errorSection) errorSection.style.display = 'block';
        if (resultsSection) resultsSection.style.display = 'none';
    }

    window.resetUpload = function() {
        fileInput.value = '';
        fileInfo.style.display = 'none';
        uploadBtn.style.display = 'none';
        errorSection.style.display = 'none';
        resultsSection.style.display = 'none';
        currentData = [];
        filteredData = [];
        currentPage = 1;
    };

    window.showError = showError;
});
