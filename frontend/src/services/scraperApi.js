/**
 * Real-Time Scraper API Service
 * Handles all scraper-related API calls
 */

import api from "./api";

const scraperApi = {
  /**
   * Scrape documents from government sources
   * @param {Object} params - Scraping parameters
   * @param {string} params.query - Search query
   * @param {string} params.source - Source to scrape (default: 'moe')
   * @param {number} params.max_pdfs - Max PDFs to scrape (default: 5)
   * @param {boolean} params.force_refresh - Bypass cache (default: false)
   * @returns {Promise<Object>} Scraping results
   */
  scrapeDocuments: async (params) => {
    const response = await api.post("/scraper/scrape", {
      query: params.query,
      source: params.source || "moe",
      max_pdfs: params.max_pdfs || 5,
      force_refresh: params.force_refresh || false,
    });
    return response.data;
  },

  /**
   * Save scraped document to knowledge base (Admin only)
   * @param {Object} params - Save parameters
   * @param {string} params.url - Document URL
   * @param {string} params.title - Document title (optional)
   * @param {string} params.description - Document description (optional)
   * @param {string} params.visibility - Visibility level (default: 'public')
   * @param {string} params.category - Document category (optional)
   * @returns {Promise<Object>} Save result
   */
  saveToKnowledgeBase: async (params) => {
    const response = await api.post("/scraper/save-to-knowledge-base", params);
    return response.data;
  },

  /**
   * Get cache statistics (Admin only)
   * @returns {Promise<Object>} Cache stats and cached documents
   */
  getCacheStats: async () => {
    const response = await api.get("/scraper/cache/stats");
    return response.data;
  },

  /**
   * Clear all cached documents (Admin only)
   * @returns {Promise<Object>} Clear result
   */
  clearCache: async () => {
    const response = await api.post("/scraper/cache/clear");
    return response.data;
  },

  /**
   * Get current user's rate limit statistics
   * @returns {Promise<Object>} Rate limit stats
   */
  getRateLimitStats: async () => {
    const response = await api.get("/scraper/rate-limit/stats");
    return response.data;
  },

  /**
   * Preview a cached document's sections
   * @param {string} url - Document URL
   * @returns {Promise<Object>} Document preview
   */
  previewDocument: async (url) => {
    const encodedUrl = encodeURIComponent(url);
    const response = await api.get(`/scraper/preview/${encodedUrl}`);
    return response.data;
  },
};

export default scraperApi;
