"""
Test script for Real-Time Scraper functionality
Run: python tests/test_scraper.py
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from Agent.scraping.moe_scraper import moe_scraper
from Agent.scraping.pdf_processor import pdf_processor
from Agent.scraping.scraper_cache import scraper_cache
from Agent.scraping.rate_limiter import rate_limiter


def test_moe_scraper():
    """Test MoE scraper"""
    print("\n" + "="*60)
    print("Testing MoE Scraper")
    print("="*60)
    
    query = "scholarship"
    print(f"\nQuery: {query}")
    
    result = moe_scraper.scrape(query, max_pdfs=3, use_google_fallback=False)
    
    print(f"\nSuccess: {result['success']}")
    print(f"Total found: {result['total_found']}")
    print(f"Method: {result['method']}")
    print(f"Processing time: {result['processing_time']:.2f}s")
    
    if result['pdf_urls']:
        print(f"\nFound PDFs:")
        for i, url in enumerate(result['pdf_urls'][:3], 1):
            print(f"  {i}. {url}")
    
    return result['success']


def test_pdf_processor():
    """Test PDF processor with a sample URL"""
    print("\n" + "="*60)
    print("Testing PDF Processor")
    print("="*60)
    
    # Use a known MoE PDF URL (replace with actual URL)
    test_url = "https://www.education.gov.in/sites/upload_files/mhrd/files/NEP_Final_English_0.pdf"
    
    print(f"\nProcessing: {test_url}")
    
    result = pdf_processor.process_pdf(test_url)
    
    print(f"\nSuccess: {result.get('success', False)}")
    
    if result.get('success'):
        print(f"Pages: {result['metadata']['page_count']}")
        print(f"Sections: {result['metadata']['sections_count']}")
        print(f"Text length: {result['metadata']['text_length']} chars")
        print(f"File size: {result['metadata']['file_size_kb']:.2f} KB")
        print(f"Processing time: {result['processing_time']:.2f}s")
        print(f"OCR used: {result['metadata']['ocr_used']}")
        
        if result['sections']:
            print(f"\nFirst section:")
            print(f"  Title: {result['sections'][0]['title']}")
            print(f"  Content preview: {result['sections'][0]['content'][:200]}...")
    else:
        print(f"Error: {result.get('error', 'Unknown error')}")
    
    return result.get('success', False)


def test_cache():
    """Test cache functionality"""
    print("\n" + "="*60)
    print("Testing Cache")
    print("="*60)
    
    # Test data
    test_url = "https://example.com/test.pdf"
    test_text = "This is test content"
    test_sections = [{"title": "Test", "content": "Test content"}]
    test_metadata = {"page_count": 1}
    
    # Put in cache
    print("\nAdding to cache...")
    cache_key = scraper_cache.put(
        url=test_url,
        raw_bytes=b"test",
        extracted_text=test_text,
        sections=test_sections,
        metadata=test_metadata
    )
    print(f"Cache key: {cache_key}")
    
    # Get from cache
    print("\nRetrieving from cache...")
    cached = scraper_cache.get(test_url)
    
    if cached:
        print(f"✓ Found in cache")
        print(f"  URL: {cached.url}")
        print(f"  Text: {cached.extracted_text}")
        print(f"  Sections: {len(cached.sections)}")
    else:
        print("✗ Not found in cache")
    
    # Get stats
    stats = scraper_cache.get_stats()
    print(f"\nCache stats:")
    print(f"  Total entries: {stats['total_entries']}")
    print(f"  Total size: {stats['total_size_mb']} MB")
    print(f"  Hits: {stats['hits']}")
    print(f"  Misses: {stats['misses']}")
    print(f"  Hit rate: {stats['hit_rate']}%")
    
    # Clear cache
    print("\nClearing cache...")
    scraper_cache.clear()
    print("✓ Cache cleared")
    
    return True


def test_rate_limiter():
    """Test rate limiter"""
    print("\n" + "="*60)
    print("Testing Rate Limiter")
    print("="*60)
    
    test_user_id = 999
    
    # Check initial limit
    allowed, reason = rate_limiter.check_rate_limit(test_user_id)
    print(f"\nInitial check: {'Allowed' if allowed else 'Denied'}")
    if reason:
        print(f"Reason: {reason}")
    
    # Record some requests
    print("\nRecording 5 requests...")
    for i in range(5):
        rate_limiter.record_request(test_user_id)
    
    # Get stats
    stats = rate_limiter.get_user_stats(test_user_id)
    print(f"\nUser stats:")
    print(f"  Requests last hour: {stats['requests_last_hour']}")
    print(f"  Requests last day: {stats['requests_last_day']}")
    print(f"  Hourly remaining: {stats['hourly_remaining']}")
    print(f"  Daily remaining: {stats['daily_remaining']}")
    
    return True


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("REAL-TIME SCRAPER TEST SUITE")
    print("="*60)
    
    tests = [
        ("Cache", test_cache),
        ("Rate Limiter", test_rate_limiter),
        ("MoE Scraper", test_moe_scraper),
        # ("PDF Processor", test_pdf_processor),  # Uncomment to test with real PDF
    ]
    
    results = {}
    
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            print(f"\n✗ {name} test failed: {str(e)}")
            results[name] = False
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for name, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{name}: {status}")
    
    total = len(results)
    passed = sum(results.values())
    print(f"\nTotal: {passed}/{total} tests passed")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
