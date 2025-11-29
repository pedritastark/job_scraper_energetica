let allJobs = [];
let selectedJobId = null;

document.addEventListener('DOMContentLoaded', () => {
    fetchJobs();
});

async function fetchJobs() {
    try {
        const response = await fetch('/api/jobs');
        const data = await response.json();
        // Add IDs to jobs for easier selection
        allJobs = data.map((job, index) => ({ ...job, id: index }));

        // Initial render
        filterJobs();

        // Select first job if available
        if (allJobs.length > 0) {
            selectJob(allJobs[0].id);
        }
    } catch (error) {
        console.error('Error fetching jobs:', error);
    }
}

function renderJobList(jobs) {
    const listContainer = document.getElementById('job-list');
    document.getElementById('results-count').textContent = `${jobs.length} Job Posting${jobs.length !== 1 ? 's' : ''} Available`;

    listContainer.innerHTML = '';

    if (jobs.length === 0) {
        listContainer.innerHTML = '<div class="no-results">No jobs found.</div>';
        return;
    }

    jobs.forEach(job => {
        const card = document.createElement('div');
        card.className = `job-card ${selectedJobId === job.id ? 'selected' : ''}`;
        card.onclick = () => selectJob(job.id);

        card.innerHTML = `
            <div class="card-header">
                <div class="card-title">${job.title}</div>
            </div>
            <div class="card-company">${job.company}</div>
            <div class="card-badges">
                <span class="badge badge-relevance">${job.relevance_score}% Match</span>
                <span class="badge badge-source">${job.source}</span>
                ${job.salary && job.salary !== 'Not specified' ? `<span class="badge badge-salary">${job.salary}</span>` : ''}
            </div>
        `;

        listContainer.appendChild(card);
    });
}

function selectJob(id) {
    selectedJobId = id;

    // Update list selection state
    document.querySelectorAll('.job-card').forEach(card => card.classList.remove('selected'));
    // Re-render list to show selection (or just toggle class if performance matters, but re-render is safe here)
    // Actually, let's just find the element index in the current filtered list? 
    // Easier to just re-render or toggle class manually.
    // Let's toggle manually for now to avoid scroll jump.
    // Need to find the card element. Since we regenerate, let's just re-run filterJobs which calls renderJobList
    filterJobs(false); // false = don't reset selection

    const job = allJobs.find(j => j.id === id);
    if (!job) return;

    renderJobDetails(job);
    renderJobDetails(job);

    // Mobile: Show details panel
    if (window.innerWidth <= 768) {
        document.getElementById('job-details').classList.add('active');
        document.querySelector('.job-list-sidebar').classList.add('hidden');
    }
}

function closeDetails() {
    document.getElementById('job-details').classList.remove('active');
    document.querySelector('.job-list-sidebar').classList.remove('hidden');
    // Deselect visually if needed, but keeping selection state is fine
}

function renderJobDetails(job) {
    const container = document.getElementById('job-details');

    // Simulate AI Summary (taking first paragraph or just using description)
    // In a real app, this would be pre-calculated.
    const summary = job.description ? job.description.substring(0, 300) + "..." : "No description available.";

    container.innerHTML = `
        <div class="mobile-back-btn" onclick="closeDetails()">
            <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"></path></svg>
            Back to Jobs
        </div>

        <div class="detail-header">
            <div class="detail-title">
                <h1>${job.title}</h1>
                <div class="detail-company">
                    <span>${job.company}</span> • <span>${job.location}</span> • <span>Posted ${job.date_posted || 'Recently'}</span>
                </div>
                ${job.salary && job.salary !== 'Not specified' ? `<div class="detail-salary">💰 ${job.salary}</div>` : ''}
            </div>
            <a href="${job.url}" target="_blank" class="apply-btn-large">Apply Now</a>
        </div>

        <div class="ai-summary-box">
            <h3>✨ AI Job Overview</h3>
            <p>${summary}</p>
        </div>

        <div class="detail-section">
            <h3>
                <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path></svg>
                Full Description
            </h3>
            <div class="detail-content">
                ${job.description || 'No detailed description available.'}
            </div>
        </div>
        
        <div class="detail-section">
             <h3>
                <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1"></path></svg>
                Source
            </h3>
            <a href="${job.url}" target="_blank" style="color: var(--accent); text-decoration: none;">View original posting on ${job.source}</a>
        </div>
    `;
}

function parseSalary(salaryString) {
    if (!salaryString || salaryString === 'Not specified') {
        return 0;
    }
    // Remove currency symbols and whitespace
    let cleaned = salaryString.toLowerCase().replace(/[$\s]/g, '');

    // Handle ranges, take the lower bound
    const parts = cleaned.split(/[-–a]/); // Split by hyphen, en-dash, or 'a' (e.g. "3 a 4 millones")
    let numStr = parts[0].trim();

    // Handle "millones" text if present (e.g. "3 millones")
    let multiplier = 1;
    if (numStr.includes('millones') || salaryString.includes('millones')) {
        multiplier = 1000000;
        numStr = numStr.replace('millones', '').trim();
    } else if (numStr.includes('m') && !numStr.includes('mil')) {
        multiplier = 1000000;
        numStr = numStr.replace('m', '').trim();
    }

    // Remove dots (thousand separators in COP) and commas
    // Assumption: Job posts in Colombia use dots for thousands (3.000.000)
    // If it's a small number (<100) and multiplier is 1, it might be "3.5 millones"

    // First, check if it is a small decimal number meant to be millions
    if (multiplier === 1000000 && (numStr.includes('.') || numStr.includes(','))) {
        numStr = numStr.replace(',', '.');
        return parseFloat(numStr) * multiplier;
    }

    // Standard case: 3.000.000 or 3,000,000 -> 3000000
    numStr = numStr.replace(/[.,]/g, '');

    let value = parseInt(numStr);

    // Heuristic: If value is small (< 20) and no multiplier found, assume millions (common in casual posts)
    // But be careful. Let's stick to explicit parsing.

    if (multiplier > 1) {
        value = parseFloat(parts[0].replace('millones', '').replace('m', '').replace(',', '.').trim()) * multiplier;
    }

    return isNaN(value) ? 0 : value;
}

function filterJobs(resetSelection = true) {
    const searchTerm = document.getElementById('search-input').value.toLowerCase();
    const sourceFilter = document.getElementById('source-filter').value;
    const relevanceFilter = parseInt(document.getElementById('relevance-filter').value);
    const salaryFilter = parseInt(document.getElementById('salary-filter').value);
    const remoteFilter = document.getElementById('remote-filter').value;

    const filtered = allJobs.filter(job => {
        if (sourceFilter && !job.source.includes(sourceFilter)) return false;
        if (job.relevance_score < relevanceFilter) return false;

        // Salary Filter Logic
        if (salaryFilter > 0) {
            const salaryNum = parseSalary(job.salary);
            if (salaryNum < salaryFilter) return false;
        }

        const textMatch = job.title.toLowerCase().includes(searchTerm) ||
            job.company.toLowerCase().includes(searchTerm);
        if (!textMatch) return false;

        // Remote Filter Logic
        const isRemote = job.title.toLowerCase().includes('remote') ||
            job.title.toLowerCase().includes('remoto') ||
            job.location.toLowerCase().includes('remote');

        if (remoteFilter === 'yes' && !isRemote) return false;
        if (remoteFilter === 'no' && isRemote) return false;

        return true;
    });

    renderJobList(filtered);

    // If the currently selected job is not in the filtered list, select the first one
    if (resetSelection && filtered.length > 0) {
        if (!selectedJobId || !filtered.find(j => j.id === selectedJobId)) {
            selectJob(filtered[0].id);
        }
    }
}
