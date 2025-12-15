// arXiv CS Daily - Main Application Script

// DOM Elements
const categoryNav = document.getElementById('category-nav');
const paperList = document.getElementById('paper-list');
const searchInput = document.getElementById('search-input');
const searchButton = document.getElementById('search-button');
const clearFilters = document.getElementById('clear-filters');
const loadingIndicator = document.getElementById('loading-indicator');

// arXiv CS Subcategories
const csSubcategories = [
    'cs.AI', 'cs.CL', 'cs.CC', 'cs.CE', 'cs.CG', 'cs.GT', 'cs.CV', 'cs.CY',
    'cs.CR', 'cs.DS', 'cs.DB', 'cs.DL', 'cs.DM', 'cs.DC', 'cs.ET', 'cs.FL',
    'cs.GL', 'cs.GR', 'cs.AR', 'cs.HC', 'cs.IR', 'cs.IT', 'cs.LG', 'cs.LO',
    'cs.MS', 'cs.MA', 'cs.MM', 'cs.NI', 'cs.NE', 'cs.NA', 'cs.OS', 'cs.OH',
    'cs.PF', 'cs.PL', 'cs.RO', 'cs.SI', 'cs.SE', 'cs.SD', 'cs.SC', 'cs.SY'
];

// Current state
let currentPapers = [];
let currentCategory = null;
let currentSearchTerm = '';

// Initialize the application
function init() {
    renderCategoryNav();
    fetchLatestPapers();
    setupEventListeners();
}

// Render category navigation
function renderCategoryNav() {
    categoryNav.innerHTML = '';
    
    // Add 'All' option
    const allButton = document.createElement('button');
    allButton.textContent = 'All';
    allButton.classList.add('category-btn');
    allButton.addEventListener('click', () => {
        setActiveCategory(null);
        filterPapers();
    });
    categoryNav.appendChild(allButton);
    
    // Add CS subcategories
    csSubcategories.forEach(category => {
        const btn = document.createElement('button');
        btn.textContent = category;
        btn.classList.add('category-btn');
        btn.dataset.category = category;
        btn.addEventListener('click', () => {
            setActiveCategory(category);
            filterPapers();
        });
        categoryNav.appendChild(btn);
    });
}

// Set active category
function setActiveCategory(category) {
    const buttons = document.querySelectorAll('.category-btn');
    buttons.forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.category === category || 
            (!category && btn.textContent === 'All')) {
            btn.classList.add('active');
        }
    });
    
    currentCategory = category;
}

// Fetch latest papers from arXiv API
async function fetchLatestPapers() {
    try {
        loadingIndicator.style.display = 'block';
        paperList.innerHTML = '';
        
        // Query arXiv API for recent CS papers
        const query = 'search_query=cat:cs*&sortBy=submittedDate&sortOrder=descending&max_results=100';
        const response = await fetch(`https://export.arxiv.org/api/query?${query}`);
        const xmlData = await response.text();
        
        // Parse XML response
        const parser = new DOMParser();
        const xmlDoc = parser.parseFromString(xmlData, 'text/xml');
        
        // Extract paper entries
        const entries = xmlDoc.getElementsByTagName('entry');
        currentPapers = Array.from(entries).map(entry => {
            return {
                id: entry.getElementsByTagName('id')[0].textContent,
                title: entry.getElementsByTagName('title')[0].textContent.trim(),
                summary: entry.getElementsByTagName('summary')[0].textContent.trim(),
                authors: Array.from(entry.getElementsByTagName('author')).map(
                    author => author.getElementsByTagName('name')[0].textContent
                ),
                categories: Array.from(entry.getElementsByTagName('category')).map(
                    cat => cat.getAttribute('term')
                ),
                published: new Date(entry.getElementsByTagName('published')[0].textContent),
                pdfLink: entry.getElementsByTagName('link').find(
                    link => link.getAttribute('title') === 'pdf'
                )?.getAttribute('href')
            };
        });
        
        filterPapers();
    } catch (error) {
        console.error('Error fetching papers:', error);
        paperList.innerHTML = '<p class="error">Failed to load papers. Please try again later.</p>';
    } finally {
        loadingIndicator.style.display = 'none';
    }
}

// Filter papers based on current category and search term
function filterPapers() {
    let filteredPapers = [...currentPapers];
    
    // Filter by category
    if (currentCategory) {
        filteredPapers = filteredPapers.filter(paper => 
            paper.categories.includes(currentCategory)
        );
    }
    
    // Filter by search term
    if (currentSearchTerm) {
        const searchTerm = currentSearchTerm.toLowerCase();
        filteredPapers = filteredPapers.filter(paper => 
            paper.title.toLowerCase().includes(searchTerm) ||
            paper.summary.toLowerCase().includes(searchTerm) ||
            paper.authors.some(author => author.toLowerCase().includes(searchTerm))
        );
    }
    
    renderPaperList(filteredPapers);
}

// Render paper list
function renderPaperList(papers) {
    paperList.innerHTML = '';
    
    if (papers.length === 0) {
        paperList.innerHTML = '<p class="no-results">No papers found matching your criteria.</p>';
        return;
    }
    
    papers.forEach(paper => {
        const paperElement = document.createElement('div');
        paperElement.className = 'paper-card';
        paperElement.innerHTML = `
            <h3><a href="#paper/${paper.id.split('/').pop()}">${paper.title}</a></h3>
            <div class="paper-meta">
                <span class="authors">${paper.authors.join(', ')}</span>
                <span class="date">${paper.published.toLocaleDateString()}</span>
            </div>
            <div class="categories">
                ${paper.categories.map(cat => `<span class="category-tag">${cat}</span>`).join('')}
            </div>
            <p class="abstract">${paper.summary.substring(0, 200)}...</p>
        `;
        paperList.appendChild(paperElement);
    });
}

// Setup event listeners
function setupEventListeners() {
    // Search functionality
    searchButton.addEventListener('click', () => {
        currentSearchTerm = searchInput.value.trim();
        filterPapers();
    });
    
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            currentSearchTerm = searchInput.value.trim();
            filterPapers();
        }
    });
    
    // Clear filters
    clearFilters.addEventListener('click', () => {
        searchInput.value = '';
        currentSearchTerm = '';
        setActiveCategory(null);
        filterPapers();
    });
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', init);