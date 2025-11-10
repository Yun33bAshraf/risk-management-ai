// Global variables
let allRisks = [];
let editModal;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    editModal = new bootstrap.Modal(document.getElementById('editModal'));
    
    // Load risks
    loadRisks();
    
    // Setup form handlers
    setupFormHandlers();
    
    // Setup range sliders
    setupRangeSliders();
    
    // Update risk score preview
    updateRiskScorePreview();
});

// Setup form event handlers
function setupFormHandlers() {
    // Add risk form
    document.getElementById('riskForm').addEventListener('submit', async function(e) {
        e.preventDefault();
        await addRisk();
    });
    
    // AI Classify button
    document.getElementById('aiClassifyBtn').addEventListener('click', async function() {
        await aiClassify();
    });
}

// Setup range sliders with live updates
function setupRangeSliders() {
    const likelihood = document.getElementById('likelihood');
    const impact = document.getElementById('impact');
    
    likelihood.addEventListener('input', function() {
        updateRiskScorePreview();
    });
    
    impact.addEventListener('input', function() {
        updateRiskScorePreview();
    });
}

// Update risk score preview
function updateRiskScorePreview() {
    const likelihood = parseInt(document.getElementById('likelihood').value);
    const impact = parseInt(document.getElementById('impact').value);
    const score = likelihood * impact;
    
    // Update labels
    const likelihoodLabels = ['Rare', 'Unlikely', 'Possible', 'Likely', 'Almost Certain'];
    const impactLabels = ['Insignificant', 'Minor', 'Moderate', 'Major', 'Catastrophic'];
    
    document.getElementById('likelihoodLabel').textContent = likelihoodLabels[likelihood - 1];
    document.getElementById('impactLabel').textContent = impactLabels[impact - 1];
    
    // Update score
    document.getElementById('riskScorePreview').textContent = score;
    
    // Update risk level badge
    const levelBadge = document.getElementById('riskLevelPreview');
    if (score >= 15) {
        levelBadge.textContent = 'High';
        levelBadge.className = 'badge bg-danger ms-2';
    } else if (score >= 6) {
        levelBadge.textContent = 'Medium';
        levelBadge.className = 'badge bg-warning ms-2';
    } else {
        levelBadge.textContent = 'Low';
        levelBadge.className = 'badge bg-success ms-2';
    }
}

// AI Classification
async function aiClassify() {
    const title = document.getElementById('title').value;
    const cause = document.getElementById('cause').value;
    const consequence = document.getElementById('consequence').value;
    
    if (!title && !cause && !consequence) {
        showToast('Please enter some text first', 'warning');
        return;
    }
    
    try {
        const response = await fetch('/api/classify', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ title, cause, consequence })
        });
        
        const data = await response.json();
        document.getElementById('riskType').value = data.risk_type;
        showToast(`AI classified as: ${data.risk_type}`, 'success');
    } catch (error) {
        console.error('Error:', error);
        showToast('AI classification failed', 'error');
    }
}

// Add new risk
async function addRisk() {
    const riskData = {
        title: document.getElementById('title').value,
        cause: document.getElementById('cause').value,
        consequence: document.getElementById('consequence').value,
        likelihood: parseInt(document.getElementById('likelihood').value),
        impact: parseInt(document.getElementById('impact').value),
        risk_type: document.getElementById('riskType').value || null
    };
    
    try {
        const response = await fetch('/api/risks', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(riskData)
        });
        
        if (response.ok) {
            showToast('Risk added successfully!', 'success');
            document.getElementById('riskForm').reset();
            updateRiskScorePreview();
            await loadRisks();
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('Failed to add risk', 'error');
    }
}

// Load all risks
async function loadRisks() {
    try {
        const response = await fetch('/api/risks');
        allRisks = await response.json();
        
        // Update table
        updateRisksTable();
        
        // Update statistics
        updateStatistics();
        
        // Update visualizations
        await loadVisualizations();
    } catch (error) {
        console.error('Error loading risks:', error);
    }
}

// Update risks table
function updateRisksTable() {
    const tbody = document.getElementById('risksTableBody');
    
    if (allRisks.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="9" class="text-center text-muted">
                    <i class="bi bi-inbox"></i> No risks added yet. Add your first risk above!
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = allRisks.map(risk => {
        const scoreClass = risk.risk_score >= 15 ? 'danger' : risk.risk_score >= 6 ? 'warning' : 'success';
        const scoreIcon = risk.risk_score >= 15 ? 'exclamation-triangle' : risk.risk_score >= 6 ? 'exclamation-circle' : 'check-circle';
        
        return `
            <tr>
                <td><strong>${risk.title}</strong></td>
                <td>${risk.cause || '-'}</td>
                <td>${risk.consequence || '-'}</td>
                <td><span class="badge bg-secondary">${risk.risk_type}</span></td>
                <td>${risk.likelihood}</td>
                <td>${risk.impact}</td>
                <td>
                    <span class="badge bg-${scoreClass}">
                        <i class="bi bi-${scoreIcon}"></i> ${risk.risk_score}
                    </span>
                </td>
                <td><span class="badge bg-info">C${risk.cluster || 0}</span></td>
                <td>
                    <button class="btn btn-sm btn-outline-primary" onclick="editRisk(${risk.id})" title="Edit">
                        <i class="bi bi-pencil"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteRisk(${risk.id})" title="Delete">
                        <i class="bi bi-trash"></i>
                    </button>
                </td>
            </tr>
        `;
    }).join('');
}

// Update statistics cards
function updateStatistics() {
    const highRisk = allRisks.filter(r => r.risk_score >= 15).length;
    const mediumRisk = allRisks.filter(r => r.risk_score >= 6 && r.risk_score < 15).length;
    const lowRisk = allRisks.filter(r => r.risk_score < 6).length;
    
    document.getElementById('highRiskCount').textContent = highRisk;
    document.getElementById('mediumRiskCount').textContent = mediumRisk;
    document.getElementById('lowRiskCount').textContent = lowRisk;
    document.getElementById('totalRiskCount').textContent = allRisks.length;
}

// Load visualizations
async function loadVisualizations() {
    try {
        const response = await fetch('/api/visualizations');
        const data = await response.json();
        
        // Render charts
        Plotly.newPlot('heatmapChart', JSON.parse(data.heatmap).data, JSON.parse(data.heatmap).layout);
        Plotly.newPlot('barChart', JSON.parse(data.bar_chart).data, JSON.parse(data.bar_chart).layout);
        Plotly.newPlot('scatterChart', JSON.parse(data.scatter_plot).data, JSON.parse(data.scatter_plot).layout);
    } catch (error) {
        console.error('Error loading visualizations:', error);
    }
}

// Edit risk
function editRisk(id) {
    const risk = allRisks.find(r => r.id === id);
    if (!risk) return;
    
    document.getElementById('editRiskId').value = risk.id;
    document.getElementById('editTitle').value = risk.title;
    document.getElementById('editCause').value = risk.cause || '';
    document.getElementById('editConsequence').value = risk.consequence || '';
    document.getElementById('editLikelihood').value = risk.likelihood;
    document.getElementById('editImpact').value = risk.impact;
    document.getElementById('editRiskType').value = risk.risk_type;
    
    editModal.show();
}

// Update risk
async function updateRisk() {
    const id = document.getElementById('editRiskId').value;
    const riskData = {
        title: document.getElementById('editTitle').value,
        cause: document.getElementById('editCause').value,
        consequence: document.getElementById('editConsequence').value,
        likelihood: parseInt(document.getElementById('editLikelihood').value),
        impact: parseInt(document.getElementById('editImpact').value),
        risk_type: document.getElementById('editRiskType').value
    };
    
    try {
        const response = await fetch(`/api/risks/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(riskData)
        });
        
        if (response.ok) {
            showToast('Risk updated successfully!', 'success');
            editModal.hide();
            await loadRisks();
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('Failed to update risk', 'error');
    }
}

// Delete risk
async function deleteRisk(id) {
    if (!confirm('Are you sure you want to delete this risk?')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/risks/${id}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            showToast('Risk deleted successfully!', 'success');
            await loadRisks();
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('Failed to delete risk', 'error');
    }
}

// Import file
async function importFile() {
    const fileInput = document.getElementById('fileInput');
    const file = fileInput.files[0];
    
    if (!file) {
        showToast('Please select a file', 'warning');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const response = await fetch('/api/import', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showToast(data.message, 'success');
            bootstrap.Modal.getInstance(document.getElementById('importModal')).hide();
            fileInput.value = '';
            await loadRisks();
        } else {
            showToast(data.message, 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('Failed to import file', 'error');
    }
}

// Show toast notification
function showToast(message, type) {
    const toastContainer = document.getElementById('toastContainer') || createToastContainer();
    
    const bgClass = type === 'success' ? 'bg-success' : type === 'error' ? 'bg-danger' : 'bg-warning';
    const icon = type === 'success' ? 'check-circle' : type === 'error' ? 'x-circle' : 'exclamation-circle';
    
    const toastHTML = `
        <div class="toast align-items-center text-white ${bgClass} border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">
                    <i class="bi bi-${icon}"></i> ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHTML);
    const toastElement = toastContainer.lastElementChild;
    const toast = new bootstrap.Toast(toastElement, { delay: 3000 });
    toast.show();
    
    toastElement.addEventListener('hidden.bs.toast', function() {
        toastElement.remove();
    });
}

// Create toast container
function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toastContainer';
    container.className = 'toast-container position-fixed top-0 end-0 p-3';
    container.style.zIndex = '9999';
    document.body.appendChild(container);
    return container;
}