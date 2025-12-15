/**
 * arXiv CS Daily - Citation Utilities
 * Provides functions to generate citations in different formats
 */

/**
 * Generate BibTeX citation for a paper
 * @param {Object} paper - Paper object from arXiv API
 * @returns {string} BibTeX formatted citation
 */
function generateBibtexCitation(paper) {
    // Extract arXiv ID from the paper link
    const arxivId = paper.id.split('/').pop();
    
    // Format authors list
    const authors = paper.authors.map(author => {
        const names = author.name.split(' ');
        const lastName = names.pop();
        const firstName = names.join(' ');
        return `${lastName}, ${firstName}`;
    }).join(' and ');
    
    // Create BibTeX entry
    return `@article{arxiv:${arxivId},
  author = {${authors}},
  title = {${paper.title}},
  journal = {arXiv preprint},
  year = {${new Date(paper.published).getFullYear()}},
  eprint = {${arxivId}},
  url = {${paper.id}},
  abstract = {${paper.summary}}
}`;
}

/**
 * Generate standard APA citation for a paper
 * @param {Object} paper - Paper object from arXiv API
 * @returns {string} APA formatted citation
 */
function generateApaCitation(paper) {
    // Format authors list
    const authors = paper.authors.map((author, index) => {
        const names = author.name.split(' ');
        const lastName = names.pop();
        const initials = names.map(n => n[0] + '.').join(' ');
        
        // Last author gets '&' instead of comma
        if (index === paper.authors.length - 1 && paper.authors.length > 1) {
            return ` & ${lastName}, ${initials}`;
        }
        return `${lastName}, ${initials}`;
    }).join(', ');
    
    // Format date
    const date = new Date(paper.published);
    const year = date.getFullYear();
    const month = date.toLocaleString('default', { month: 'long' });
    const day = date.getDate();
    
    // Extract arXiv ID
    const arxivId = paper.id.split('/').pop();
    
    return `${authors} (${year}, ${month} ${day}). ${paper.title}. ` +
           `arXiv preprint arXiv:${arxivId}. Retrieved from ${paper.id}`;
}

/**
 * Generate IEEE citation for a paper
 * @param {Object} paper - Paper object from arXiv API
 * @returns {string} IEEE formatted citation
 */
function generateIeeeCitation(paper) {
    // Format authors list (max 6 authors, then "et al.")
    const maxAuthors = 6;
    let authors;
    
    if (paper.authors.length > maxAuthors) {
        authors = paper.authors.slice(0, maxAuthors).map(a => a.name.split(' ').pop()).join(', ') + ' et al.';
    } else {
        authors = paper.authors.map(a => a.name.split(' ').pop()).join(', ');
    }
    
    // Format date
    const date = new Date(paper.published);
    const year = date.getFullYear();
    
    // Extract arXiv ID
    const arxivId = paper.id.split('/').pop();
    
    return `${authors}, "${paper.title}," arXiv preprint arXiv:${arxivId}, ${year}.`;
}

/**
 * Copy citation to clipboard
 * @param {string} citation - The citation text to copy
 * @param {string} type - Citation type ('bibtex', 'apa', 'ieee')
 */
function copyCitationToClipboard(citation, type) {
    navigator.clipboard.writeText(citation).then(() => {
        alert(`${type.toUpperCase()} citation copied to clipboard!`);
    }).catch(err => {
        console.error('Failed to copy citation: ', err);
        alert('Failed to copy citation to clipboard');
    });
}

// Export all utility functions
export {
    generateBibtexCitation,
    generateApaCitation,
    generateIeeeCitation,
    copyCitationToClipboard
};