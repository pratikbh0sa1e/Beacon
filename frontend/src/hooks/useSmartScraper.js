/**
 * Smart Scraper Hook
 * Automatically detects if a query needs real-time scraping
 * and fetches latest documents before sending to RAG
 */

import { useState } from "react";
import scraperApi from "../services/scraperApi";

// Keywords that indicate need for real-time information
const REALTIME_KEYWORDS = [
  "latest",
  "recent",
  "new",
  "current",
  "updated",
  "today",
  "2024",
  "2025",
  "this year",
  "now",
  "present",
  "upcoming",
];

/**
 * Check if query needs real-time scraping
 */
const needsRealTimeData = (query) => {
  const lowerQuery = query.toLowerCase();
  return REALTIME_KEYWORDS.some((keyword) => lowerQuery.includes(keyword));
};

/**
 * Extract search terms from query
 */
const extractSearchTerms = (query) => {
  // Remove common words
  const stopWords = [
    "what",
    "is",
    "are",
    "the",
    "a",
    "an",
    "in",
    "on",
    "at",
    "for",
    "to",
    "of",
    "me",
    "about",
  ];
  const words = query.toLowerCase().split(/\s+/);
  const keywords = words.filter(
    (word) =>
      word.length > 3 &&
      !stopWords.includes(word) &&
      !REALTIME_KEYWORDS.includes(word)
  );
  return keywords.slice(0, 3).join(" "); // Top 3 keywords
};

export const useSmartScraper = () => {
  const [isScraping, setIsScraping] = useState(false);
  const [scrapedDocs, setScrapedDocs] = useState([]);

  /**
   * Check query and scrape if needed
   * Returns: { needsScraping, scrapedContent, error }
   */
  const checkAndScrape = async (query) => {
    // Check if scraping is needed
    if (!needsRealTimeData(query)) {
      return {
        needsScraping: false,
        scrapedContent: null,
        error: null,
      };
    }

    setIsScraping(true);

    try {
      // Extract search terms
      const searchTerms = extractSearchTerms(query);

      if (!searchTerms || searchTerms.length < 3) {
        // Not enough keywords, skip scraping
        setIsScraping(false);
        return {
          needsScraping: false,
          scrapedContent: null,
          error: null,
        };
      }

      // Scrape documents
      const result = await scraperApi.scrapeDocuments({
        query: searchTerms,
        source: "moe",
        max_pdfs: 3, // Limit for speed
        force_refresh: false,
      });

      setIsScraping(false);

      if (result.success && result.documents.length > 0) {
        setScrapedDocs(result.documents);

        // Format scraped content for context
        const scrapedContent = result.documents.map((doc) => ({
          title: doc.filename,
          excerpt: doc.extracted_text.substring(0, 1500), // First 1500 chars
          url: doc.url,
          sections: doc.sections.length,
          from_scraper: true,
        }));

        return {
          needsScraping: true,
          scrapedContent,
          error: null,
          count: result.documents.length,
        };
      }

      return {
        needsScraping: true,
        scrapedContent: null,
        error: "No recent documents found",
      };
    } catch (error) {
      console.error("Scraping error:", error);
      setIsScraping(false);

      return {
        needsScraping: true,
        scrapedContent: null,
        error: error.message || "Scraping failed",
      };
    }
  };

  return {
    isScraping,
    scrapedDocs,
    checkAndScrape,
    needsRealTimeData,
  };
};
