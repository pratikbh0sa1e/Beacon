import React, { useState, useEffect } from "react";
import {
  Search,
  Database,
  TrendingUp,
  Clock,
  AlertCircle,
  CheckCircle,
  XCircle,
} from "lucide-react";
import { toast } from "sonner";
import ScraperQueryPanel from "../../components/scraper/ScraperQueryPanel";
import ScrapedDocPreview from "../../components/scraper/ScrapedDocPreview";
import scraperApi from "../../services/scraperApi";

const ScraperDashboard = () => {
  const [results, setResults] = useState(null);
  const [cacheStats, setCacheStats] = useState(null);
  const [loading, setLoading] = useState(false);

  const loadCacheStats = async () => {
    try {
      const stats = await scraperApi.getCacheStats();
      setCacheStats(stats);
    } catch (error) {
      console.error("Failed to load cache stats:", error);
    }
  };

  useEffect(() => {
    loadCacheStats();
  }, []);

  const handleResults = (data) => {
    setResults(data);
    toast.success(
      `Found ${data.total_found} documents in ${data.processing_time.toFixed(
        2
      )}s`
    );
    loadCacheStats(); // Refresh cache stats
  };

  const handleError = (error) => {
    toast.error(error);
  };

  const handleSaveDocument = async (document) => {
    try {
      setLoading(true);
      await scraperApi.saveToKnowledgeBase({
        url: document.url,
        title: document.filename,
        visibility: "public",
      });
      toast.success("Document saved to knowledge base");
    } catch (error) {
      toast.error(error.response?.data?.detail || "Failed to save document");
    } finally {
      setLoading(false);
    }
  };

  const handleClearCache = async () => {
    if (!confirm("Are you sure you want to clear all cached documents?")) {
      return;
    }

    try {
      await scraperApi.clearCache();
      setCacheStats(null);
      setResults(null);
      toast.success("Cache cleared successfully");
      loadCacheStats();
    } catch (error) {
      toast.error("Failed to clear cache");
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900 p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
                Real-Time Document Scraper
              </h1>
              <p className="text-gray-600 dark:text-gray-400">
                Scrape government documents on-demand with intelligent caching
              </p>
            </div>
            <Search className="h-12 w-12 text-blue-600 dark:text-blue-400" />
          </div>
        </div>

        {/* Stats Cards */}
        {cacheStats && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    Cached Documents
                  </p>
                  <p className="text-2xl font-bold text-gray-900 dark:text-white">
                    {cacheStats.cache_stats.total_entries}
                  </p>
                </div>
                <Database className="h-8 w-8 text-blue-600 dark:text-blue-400" />
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    Cache Size
                  </p>
                  <p className="text-2xl font-bold text-gray-900 dark:text-white">
                    {cacheStats.cache_stats.total_size_mb} MB
                  </p>
                </div>
                <TrendingUp className="h-8 w-8 text-green-600 dark:text-green-400" />
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    Hit Rate
                  </p>
                  <p className="text-2xl font-bold text-gray-900 dark:text-white">
                    {cacheStats.cache_stats.hit_rate}%
                  </p>
                </div>
                <CheckCircle className="h-8 w-8 text-purple-600 dark:text-purple-400" />
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    TTL
                  </p>
                  <p className="text-2xl font-bold text-gray-900 dark:text-white">
                    {cacheStats.cache_stats.ttl_minutes} min
                  </p>
                </div>
                <Clock className="h-8 w-8 text-orange-600 dark:text-orange-400" />
              </div>
            </div>
          </div>
        )}

        {/* Query Panel */}
        <ScraperQueryPanel onResults={handleResults} onError={handleError} />

        {/* Results */}
        {results && (
          <div className="space-y-4">
            {/* Results Header */}
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-4">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-xl font-semibold text-gray-900 dark:text-white">
                    Search Results
                  </h2>
                  <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                    Found {results.total_found} documents for "{results.query}"
                    {results.from_cache && (
                      <span className="ml-2 text-green-600 dark:text-green-400">
                        (from cache)
                      </span>
                    )}
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    Processing time
                  </p>
                  <p className="text-lg font-semibold text-gray-900 dark:text-white">
                    {results.processing_time.toFixed(2)}s
                  </p>
                </div>
              </div>
            </div>

            {/* Documents */}
            <div className="space-y-4">
              {results.documents.map((doc, index) => (
                <ScrapedDocPreview
                  key={index}
                  document={doc}
                  onSave={handleSaveDocument}
                />
              ))}
            </div>
          </div>
        )}

        {/* Cache Management */}
        {cacheStats && cacheStats.cached_documents.length > 0 && (
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white">
                Cached Documents
              </h2>
              <button
                onClick={handleClearCache}
                className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-lg transition-colors"
              >
                Clear Cache
              </button>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50 dark:bg-gray-700">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase">
                      URL
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase">
                      Size
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase">
                      Sections
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase">
                      Expires In
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase">
                      Embeddings
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
                  {cacheStats.cached_documents.map((doc, index) => (
                    <tr
                      key={index}
                      className="hover:bg-gray-50 dark:hover:bg-gray-700/50"
                    >
                      <td className="px-4 py-3 text-sm text-gray-900 dark:text-white truncate max-w-xs">
                        {doc.url}
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-600 dark:text-gray-400">
                        {doc.size_kb.toFixed(2)} KB
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-600 dark:text-gray-400">
                        {doc.sections_count}
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-600 dark:text-gray-400">
                        {doc.expires_in_minutes} min
                      </td>
                      <td className="px-4 py-3">
                        {doc.has_embeddings ? (
                          <CheckCircle className="h-5 w-5 text-green-600 dark:text-green-400" />
                        ) : (
                          <XCircle className="h-5 w-5 text-gray-400" />
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* Info Box */}
        <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg p-4">
          <div className="flex items-start">
            <AlertCircle className="h-5 w-5 text-blue-600 dark:text-blue-400 mr-3 flex-shrink-0 mt-0.5" />
            <div className="text-sm text-blue-800 dark:text-blue-200">
              <p className="font-medium mb-1">How it works:</p>
              <ul className="list-disc list-inside space-y-1">
                <li>
                  Enter a search query to scrape MoE documents in real-time
                </li>
                <li>
                  Results are cached for 30 minutes to improve performance
                </li>
                <li>
                  Click "Save to Knowledge Base" to permanently store documents
                </li>
                <li>
                  Rate limits: 30 requests/hour, 100 requests/day per user
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ScraperDashboard;
