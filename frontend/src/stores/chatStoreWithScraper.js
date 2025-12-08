/**
 * Enhanced Chat Store with Real-Time Scraper Integration
 * 
 * This extends the chat functionality to automatically trigger
 * the scraper when queries need real-time/recent information
 */

import { create } from "zustand";
import { chatAPI } from "../services/api";
import scraperApi from "../services/scraperApi";
import { toast } from "sonner";

// Keywords that indicate need for real-time scraping
const SCRAPING_KEYWORDS = [
  'latest', 'recent', 'new', 'current', 'updated', 'today',
  '2024', '2025', 'this year', 'now', 'present'
];

/**
 * Check if query needs real-time scraping
 */
const needsScraping = (query) => {
  const lowerQuery = query.toLowerCase();
  return SCRAPING_KEYWORDS.some(keyword => lowerQuery.includes(keyword));
};

/**
 * Extract search terms from query for scraping
 */
const extractSearchTerms = (query) => {
  // Remove common words and extract key terms
  const stopWords = ['what', 'is', 'are', 'the', 'a', 'an', 'in', 'on', 'at', 'for', 'to', 'of'];
  const words = query.toLowerCase().split(/\s+/);
  const keywords = words.filter(word => 
    word.length > 3 && !stopWords.includes(word) && !SCRAPING_KEYWORDS.includes(word)
  );
  return keywords.slice(0, 3).join(' '); // Top 3 keywords
};

export const useChatStoreWithScraper = create((set, get) => ({
  // ... (keep all existing chat store state and methods)
  
  // State
  sessions: [],
  currentSessionId: null,
  messages: [],
  loading: false,
  error: null,
  searchQuery: "",
  
  // NEW: Scraper state
  isScrap ing: false,
  scrapedDocs: [],

  /**
   * Enhanced sendMessage with automatic scraping
   */
  sendMessageWithScraping: async (question) => {
    const { currentSessionId } = get();

    // Add user message to UI immediately
    const userMessage = {
      id: Date.now(),
      text: question,
      isUser: true,
      timestamp: new Date().toISOString(),
    };

    set((state) => ({
      messages: [...state.messages, userMessage],
      loading: true,
    }));

    try {
      let scrapedContext = null;

      // Check if query needs real-time scraping
      if (needsScraping(question)) {
        // Show scraping indicator
        const scrapingMessage = {
          id: Date.now() + 1,
          text: "🔍 Searching for latest information...",
          isUser: false,
          isSystem: true,
          timestamp: new Date().toISOString(),
        };

        set((state) => ({
          messages: [...state.messages, scrapingMessage],
          isScraping: true,
        }));

        try {
          // Extract search terms
          const searchTerms = extractSearchTerms(question);
          
          // Trigger scraper
          const scrapeResult = await scraperApi.scrapeDocuments({
            query: searchTerms,
            source: 'moe',
            max_pdfs: 3, // Limit to 3 for speed
            force_refresh: false
          });

          if (scrapeResult.success && scrapeResult.documents.length > 0) {
            // Store scraped docs
            set({ scrapedDocs: scrapeResult.documents });

            // Build context from scraped documents
            scrapedContext = scrapeResult.documents.map(doc => ({
              title: doc.filename,
              content: doc.extracted_text.substring(0, 2000), // First 2000 chars
              url: doc.url,
              from_scraper: true
            }));

            // Update scraping message
            set((state) => ({
              messages: state.messages.map(m =>
                m.id === scrapingMessage.id
                  ? {
                      ...m,
                      text: `✅ Found ${scrapeResult.documents.length} recent documents`,
                      isSystem: true
                    }
                  : m
              ),
              isScraping: false,
            }));
          } else {
            // No documents found
            set((state) => ({
              messages: state.messages.filter(m => m.id !== scrapingMessage.id),
              isScraping: false,
            }));
          }
        } catch (scrapeError) {
          console.error("Scraping error:", scrapeError);
          // Remove scraping message on error
          set((state) => ({
            messages: state.messages.filter(m => m.id !== scrapingMessage.id),
            isScraping: false,
          }));
        }
      }

      // Call backend with optional scraped context
      const response = await chatAPI.query(
        question,
        currentSessionId,
        scrapedContext // Pass scraped context if available
      );

      // Add AI response to UI
      const aiMessage = {
        id: response.data.message_id,
        text: response.data.answer,
        isUser: false,
        citations: response.data.citations || [],
        confidence: response.data.confidence,
        timestamp: new Date().toISOString(),
        usedScraper: scrapedContext !== null, // Flag if scraper was used
      };

      set((state) => ({
        messages: [...state.messages, aiMessage],
        currentSessionId: response.data.session_id,
        loading: false,
      }));

      return aiMessage;
    } catch (error) {
      console.error("Error sending message:", error);
      toast.error("Failed to send message");

      // Remove user message on error
      set((state) => ({
        messages: state.messages.filter((m) => m.id !== userMessage.id),
        loading: false,
        isScraping: false,
      }));

      return null;
    }
  },

  // ... (keep all other existing methods from original chat store)
}));
