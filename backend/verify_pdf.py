import io
import sys
import os

# Mock pypdf if it's not actually installed yet (though it should be)
try:
    import pypdf
    print("✅ pypdf is installed")
except ImportError:
    print("❌ pypdf is NOT installed")

# Add backend to path
sys.path.append(os.getcwd())

from quiz_ai import extract_text_from_pdf

# Test with empty bytes
print("Testing with empty bytes...")
text = extract_text_from_pdf(b"")
print(f"Result: '{text}'")

print("Verification script finished.")
