import React, { useState } from "react";
import {
  FileText,
  Download,
  Save,
  ChevronDown,
  ChevronUp,
  Clock,
  Database,
  ExternalLink,
} from "lucide-react";

const ScrapedDocPreview = ({ document, onSave }) => {
  const [expanded, setExpanded] = useState(false);
  const [selectedSections, setSelectedSections] = useState([]);

  const handleSave = () => {
    onSave?.(document);
  };

  const toggleSection = (index) => {
    setSelectedSections((prev) =>
      prev.includes(index) ? prev.filter((i) => i !== index) : [...prev, index]
    );
  };

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md border border-gray-200 dark:border-gray-700 overflow-hidden">
      {/* Header */}
      <div className="p-4 border-b border-gray-200 dark:border-gray-700">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <div className="flex items-center space-x-2 mb-2">
              <FileText className="h-5 w-5 text-blue-600 dark:text-blue-400" />
              <h3 className="font-semibold text-gray-900 dark:text-white">
                {document.filename}
              </h3>
              {document.from_cache && (
                <span className="px-2 py-1 text-xs bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400 rounded-full flex items-center">
                  <Database className="h-3 w-3 mr-1" />
                  Cached
                </span>
              )}
            </div>

            <a
              href={document.url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-sm text-blue-600 dark:text-blue-400 hover:underline flex items-center"
            >
              <ExternalLink className="h-3 w-3 mr-1" />
              {document.url}
            </a>
          </div>

          <button
            onClick={() => setExpanded(!expanded)}
            className="ml-4 p-2 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors"
          >
            {expanded ? (
              <ChevronUp className="h-5 w-5 text-gray-600 dark:text-gray-400" />
            ) : (
              <ChevronDown className="h-5 w-5 text-gray-600 dark:text-gray-400" />
            )}
          </button>
        </div>

        {/* Metadata */}
        <div className="mt-3 flex flex-wrap gap-4 text-sm text-gray-600 dark:text-gray-400">
          <div className="flex items-center">
            <FileText className="h-4 w-4 mr-1" />
            {document.metadata.page_count} pages
          </div>
          <div className="flex items-center">
            <FileText className="h-4 w-4 mr-1" />
            {document.sections.length} sections
          </div>
          <div className="flex items-center">
            <FileText className="h-4 w-4 mr-1" />
            {(document.metadata.file_size_kb / 1024).toFixed(2)} MB
          </div>
          {document.processing_time > 0 && (
            <div className="flex items-center">
              <Clock className="h-4 w-4 mr-1" />
              {document.processing_time.toFixed(2)}s
            </div>
          )}
        </div>
      </div>

      {/* Expanded Content */}
      {expanded && (
        <div className="p-4 space-y-4">
          {/* Sections */}
          <div>
            <h4 className="font-medium text-gray-900 dark:text-white mb-3">
              Document Sections ({document.sections.length})
            </h4>
            <div className="space-y-2 max-h-96 overflow-y-auto">
              {document.sections.map((section, index) => (
                <div
                  key={index}
                  className="border border-gray-200 dark:border-gray-700 rounded-lg overflow-hidden"
                >
                  <button
                    onClick={() => toggleSection(index)}
                    className="w-full px-4 py-3 bg-gray-50 dark:bg-gray-700/50 hover:bg-gray-100 dark:hover:bg-gray-700 text-left flex items-center justify-between transition-colors"
                  >
                    <span className="font-medium text-gray-900 dark:text-white">
                      {section.title}
                    </span>
                    {selectedSections.includes(index) ? (
                      <ChevronUp className="h-4 w-4 text-gray-600 dark:text-gray-400" />
                    ) : (
                      <ChevronDown className="h-4 w-4 text-gray-600 dark:text-gray-400" />
                    )}
                  </button>

                  {selectedSections.includes(index) && (
                    <div className="p-4 bg-white dark:bg-gray-800">
                      <p className="text-sm text-gray-700 dark:text-gray-300 whitespace-pre-wrap">
                        {section.content.substring(0, 500)}
                        {section.content.length > 500 && "..."}
                      </p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Actions */}
          <div className="flex space-x-3 pt-4 border-t border-gray-200 dark:border-gray-700">
            <a
              href={document.url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex-1 bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600 text-gray-900 dark:text-white font-medium py-2 px-4 rounded-lg transition-colors flex items-center justify-center"
            >
              <Download className="h-4 w-4 mr-2" />
              Download PDF
            </a>

            <button
              onClick={handleSave}
              className="flex-1 bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-lg transition-colors flex items-center justify-center"
            >
              <Save className="h-4 w-4 mr-2" />
              Save to Knowledge Base
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default ScrapedDocPreview;
