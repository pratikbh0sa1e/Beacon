import React, { useState } from "react";
import { Search, Loader2, AlertCircle, RefreshCw } from "lucide-react";
import scraperApi from "../../services/scraperApi";

const ScraperQueryPanel = ({ onResults, onError }) => {
  const [query, setQuery] = useState("");
  const [source, setSource] = useState("moe");
  const [maxPdfs, setMaxPdfs] = useState(5);
  const [forceRefresh, setForceRefresh] = useState(false);
  const [loading, setLoading] = useState(false);
  const [rateLimitInfo, setRateLimitInfo] = useState(null);

  const handleScrape = async (e) => {
    e.preventDefault();

    if (!query.trim()) {
      onError?.("Please enter a search query");
      return;
    }

    setLoading(true);

    try {
      const result = await scraperApi.scrapeDocuments({
        query: query.trim(),
        source,
        max_pdfs: maxPdfs,
        force_refresh: forceRefresh,
      });

      setRateLimitInfo(result.rate_limit_info);
      onResults?.(result);
    } catch (error) {
      const errorMsg =
        error.response?.data?.detail || error.message || "Scraping failed";
      onError?.(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  const loadRateLimitInfo = async () => {
    try {
      const stats = await scraperApi.getRateLimitStats();
      setRateLimitInfo(stats);
    } catch (error) {
      console.error("Failed to load rate limit info:", error);
    }
  };

  React.useEffect(() => {
    loadRateLimitInfo();
  }, []);

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-semibold text-gray-900 dark:text-white">
          Real-Time Document Scraper
        </h2>
        {rateLimitInfo && (
          <div className="text-sm text-gray-600 dark:text-gray-400">
            <span className="font-medium">
              {rateLimitInfo.hourly_remaining}
            </span>{" "}
            / {rateLimitInfo.hourly_limit} requests remaining
          </div>
        )}
      </div>

      <form onSubmit={handleScrape} className="space-y-4">
        {/* Query Input */}
        <div>
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Search Query
          </label>
          <div className="relative">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="e.g., scholarship guidelines 2023"
              className="w-full px-4 py-2 pl-10 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:text-white"
              disabled={loading}
            />
            <Search className="absolute left-3 top-2.5 h-5 w-5 text-gray-400" />
          </div>
        </div>

        {/* Source Selection */}
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Source
            </label>
            <select
              value={source}
              onChange={(e) => setSource(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:text-white"
              disabled={loading}
            >
              <option value="moe">Ministry of Education</option>
              {/* Add more sources later */}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Max PDFs
            </label>
            <input
              type="number"
              value={maxPdfs}
              onChange={(e) =>
                setMaxPdfs(
                  Math.min(10, Math.max(1, parseInt(e.target.value) || 5))
                )
              }
              min="1"
              max="10"
              className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:text-white"
              disabled={loading}
            />
          </div>
        </div>

        {/* Options */}
        <div className="flex items-center space-x-2">
          <input
            type="checkbox"
            id="forceRefresh"
            checked={forceRefresh}
            onChange={(e) => setForceRefresh(e.target.checked)}
            className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
            disabled={loading}
          />
          <label
            htmlFor="forceRefresh"
            className="text-sm text-gray-700 dark:text-gray-300 flex items-center"
          >
            <RefreshCw className="h-4 w-4 mr-1" />
            Force refresh (bypass cache)
          </label>
        </div>

        {/* Submit Button */}
        <button
          type="submit"
          disabled={loading || !query.trim()}
          className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-medium py-2 px-4 rounded-lg transition-colors flex items-center justify-center"
        >
          {loading ? (
            <>
              <Loader2 className="animate-spin h-5 w-5 mr-2" />
              Scraping...
            </>
          ) : (
            <>
              <Search className="h-5 w-5 mr-2" />
              Scrape Documents
            </>
          )}
        </button>
      </form>

      {/* Rate Limit Warning */}
      {rateLimitInfo && rateLimitInfo.hourly_remaining < 5 && (
        <div className="mt-4 p-3 bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-800 rounded-lg flex items-start">
          <AlertCircle className="h-5 w-5 text-yellow-600 dark:text-yellow-500 mr-2 flex-shrink-0 mt-0.5" />
          <div className="text-sm text-yellow-800 dark:text-yellow-200">
            <p className="font-medium">Rate limit warning</p>
            <p>
              You have {rateLimitInfo.hourly_remaining} requests remaining this
              hour.
            </p>
          </div>
        </div>
      )}
    </div>
  );
};

export default ScraperQueryPanel;
